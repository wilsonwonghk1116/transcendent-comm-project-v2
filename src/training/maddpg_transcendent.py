"""
MADDPG Training Framework for Transcendent Communication Evolution
Multi-Agent Deep Deterministic Policy Gradient with quantum-inspired protocols.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.cuda.amp import autocast, GradScaler
import numpy as np
import ray
import logging
from typing import Dict, List, Tuple, Any, Optional, Union
from dataclasses import dataclass
import random
import time
from collections import deque
import threading
from concurrent.futures import ThreadPoolExecutor

from ..environment.transcendent_debate_env import TranscendentDebateEnvironment, DebateResult
from ..environment.agent_base import TranscendentAgent, AgentRole, AgentState
from ..environment.topic_manager import TopicManager, PhilosophicalTopic

logger = logging.getLogger(__name__)

@dataclass
class TrainingConfig:
    """Configuration for MADDPG training."""
    # Training parameters
    learning_rate: float = 1e-3
    gamma: float = 0.99
    tau: float = 0.01
    batch_size: int = 256
    buffer_size: int = 100000
    num_epochs: int = 1000
    update_frequency: int = 100
    target_update_frequency: int = 1000
    
    # Network parameters
    hidden_dim: int = 256
    num_layers: int = 3
    dropout: float = 0.1
    
    # Agent parameters
    num_agents: int = 10
    protocol_dimensions: int = 32
    max_debate_rounds: int = 20
    
    # Hardware optimization
    device: str = "cuda:0"
    num_workers: int = 40
    mixed_precision: bool = True
    
    # Reward parameters
    efficiency_weight: float = 0.3
    depth_weight: float = 0.3
    novelty_weight: float = 0.2
    transcendence_weight: float = 0.2

class Actor(nn.Module):
    """Actor network for MADDPG agents."""
    
    def __init__(
        self,
        state_dim: int,
        action_dim: int,
        hidden_dim: int = 256,
        num_layers: int = 3,
        dropout: float = 0.1
    ):
        super().__init__()
        
        layers = []
        input_dim = state_dim
        
        for i in range(num_layers):
            layers.extend([
                nn.Linear(input_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout)
            ])
            input_dim = hidden_dim
        
        layers.append(nn.Linear(hidden_dim, action_dim))
        layers.append(nn.Tanh())  # Bounded actions
        
        self.network = nn.Sequential(*layers)
        
    def forward(self, state: torch.Tensor) -> torch.Tensor:
        """Forward pass through actor network."""
        return self.network(state)

class Critic(nn.Module):
    """Critic network for MADDPG agents."""
    
    def __init__(
        self,
        state_dim: int,
        action_dim: int,
        hidden_dim: int = 256,
        num_layers: int = 3,
        dropout: float = 0.1
    ):
        super().__init__()
        
        # Input layer combines state and action
        self.input_layer = nn.Linear(state_dim + action_dim, hidden_dim)
        
        layers = []
        for i in range(num_layers - 1):
            layers.extend([
                nn.Linear(hidden_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout)
            ])
        
        layers.append(nn.Linear(hidden_dim, 1))
        
        self.network = nn.Sequential(*layers)
        
    def forward(self, state: torch.Tensor, action: torch.Tensor) -> torch.Tensor:
        """Forward pass through critic network."""
        x = torch.cat([state, action], dim=-1)
        x = self.input_layer(x)
        return self.network(x)

class MADDPGAgent:
    """Individual MADDPG agent for transcendent communication."""
    
    def __init__(
        self,
        agent_id: str,
        role: AgentRole,
        state_dim: int,
        action_dim: int,
        config: TrainingConfig,
        device: str = "cuda:0"
    ):
        self.agent_id = agent_id
        self.role = role
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.device = torch.device(device)
        self.config = config
        
        # Actor networks
        self.actor = Actor(state_dim, action_dim, config.hidden_dim, config.num_layers, config.dropout).to(self.device)
        self.target_actor = Actor(state_dim, action_dim, config.hidden_dim, config.num_layers, config.dropout).to(self.device)
        
        # Critic networks
        self.critic = Critic(state_dim, action_dim, config.hidden_dim, config.num_layers, config.dropout).to(self.device)
        self.target_critic = Critic(state_dim, action_dim, config.hidden_dim, config.num_layers, config.dropout).to(self.device)
        
        # Copy target networks
        self.target_actor.load_state_dict(self.actor.state_dict())
        self.target_critic.load_state_dict(self.critic.state_dict())
        
        # Optimizers
        self.actor_optimizer = optim.AdamW(self.actor.parameters(), lr=config.learning_rate)
        self.critic_optimizer = optim.AdamW(self.critic.parameters(), lr=config.learning_rate)
        
        # Learning rate schedulers
        self.actor_scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(
            self.actor_optimizer, T_0=1000, T_mult=2
        )
        self.critic_scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(
            self.critic_optimizer, T_0=1000, T_mult=2
        )
        
        # Mixed precision scaler
        self.scaler = GradScaler()
        
        # Experience tracking
        self.experience_buffer = deque(maxlen=config.buffer_size)
        self.training_step = 0
        
        logger.info(f"Initialized MADDPG agent {agent_id} with role {role.value}")
    
    def select_action(self, state: torch.Tensor, add_noise: bool = True) -> torch.Tensor:
        """Select action using actor network."""
        with torch.no_grad():
            action = self.actor(state)
            
            if add_noise:
                # Add exploration noise
                noise = torch.randn_like(action) * 0.1
                action = torch.clamp(action + noise, -1.0, 1.0)
            
            return action
    
    def store_experience(
        self,
        state: torch.Tensor,
        action: torch.Tensor,
        reward: float,
        next_state: torch.Tensor,
        done: bool
    ) -> None:
        """Store experience in replay buffer."""
        experience = {
            'state': state.cpu(),
            'action': action.cpu(),
            'reward': reward,
            'next_state': next_state.cpu(),
            'done': done
        }
        self.experience_buffer.append(experience)
    
    def train_step(
        self,
        other_agents_states: List[torch.Tensor],
        other_agents_actions: List[torch.Tensor],
        other_agents_next_states: List[torch.Tensor],
        other_agents_next_actions: List[torch.Tensor]
    ) -> Dict[str, float]:
        """Train the agent for one step."""
        if len(self.experience_buffer) < self.config.batch_size:
            return {"loss": 0.0, "actor_loss": 0.0, "critic_loss": 0.0}
        
        # Sample batch from experience buffer
        batch = random.sample(self.experience_buffer, self.config.batch_size)
        
        states = torch.stack([exp['state'] for exp in batch]).to(self.device)
        actions = torch.stack([exp['action'] for exp in batch]).to(self.device)
        rewards = torch.tensor([exp['reward'] for exp in batch], dtype=torch.float32).to(self.device)
        next_states = torch.stack([exp['next_state'] for exp in batch]).to(self.device)
        dones = torch.tensor([exp['done'] for exp in batch], dtype=torch.float32).to(self.device)
        
        # Prepare other agents' data
        other_states = torch.stack(other_agents_states, dim=1).to(self.device)
        other_actions = torch.stack(other_agents_actions, dim=1).to(self.device)
        other_next_states = torch.stack(other_agents_next_states, dim=1).to(self.device)
        other_next_actions = torch.stack(other_agents_next_actions, dim=1).to(self.device)
        
        # Flatten for critic input
        all_states = torch.cat([states.unsqueeze(1), other_states], dim=1)
        all_actions = torch.cat([actions.unsqueeze(1), other_actions], dim=1)
        all_next_states = torch.cat([next_states.unsqueeze(1), other_next_states], dim=1)
        all_next_actions = torch.cat([next_states.unsqueeze(1), other_next_actions], dim=1)
        
        # Flatten for network input
        critic_state = all_states.flatten(1)
        critic_action = all_actions.flatten(1)
        critic_next_state = all_next_states.flatten(1)
        critic_next_action = all_next_actions.flatten(1)
        
        # Train critic
        with autocast():
            # Current Q-value
            current_q = self.critic(states, actions).squeeze()
            
            # Target Q-value
            with torch.no_grad():
                target_q = rewards + self.config.gamma * self.target_critic(next_states, next_states) * (1 - dones)
            
            # Critic loss
            critic_loss = F.mse_loss(current_q, target_q)
        
        # Backward pass for critic
        self.critic_optimizer.zero_grad()
        self.scaler.scale(critic_loss).backward()
        self.scaler.unscale_(self.critic_optimizer)
        torch.nn.utils.clip_grad_norm_(self.critic.parameters(), max_norm=1.0)
        self.scaler.step(self.critic_optimizer)
        self.scaler.update()
        
        # Train actor
        with autocast():
            # Actor loss (negative Q-value)
            predicted_action = self.actor(states)
            actor_loss = -self.critic(states, predicted_action).mean()
        
        # Backward pass for actor
        self.actor_optimizer.zero_grad()
        self.scaler.scale(actor_loss).backward()
        self.scaler.unscale_(self.actor_optimizer)
        torch.nn.utils.clip_grad_norm_(self.actor.parameters(), max_norm=1.0)
        self.scaler.step(self.actor_optimizer)
        self.scaler.update()
        
        # Update learning rates
        self.actor_scheduler.step()
        self.critic_scheduler.step()
        
        self.training_step += 1
        
        return {
            "loss": (critic_loss.item() + actor_loss.item()),
            "actor_loss": actor_loss.item(),
            "critic_loss": critic_loss.item(),
            "learning_rate_actor": self.actor_scheduler.get_last_lr()[0],
            "learning_rate_critic": self.critic_scheduler.get_last_lr()[0]
        }
    
    def update_target_networks(self) -> None:
        """Update target networks using soft update."""
        for target_param, param in zip(self.target_actor.parameters(), self.actor.parameters()):
            target_param.data.copy_(self.config.tau * param.data + (1 - self.config.tau) * target_param.data)
        
        for target_param, param in zip(self.target_critic.parameters(), self.critic.parameters()):
            target_param.data.copy_(self.config.tau * param.data + (1 - self.config.tau) * target_param.data)
    
    def save_checkpoint(self, filepath: str) -> None:
        """Save agent checkpoint."""
        checkpoint = {
            'actor_state_dict': self.actor.state_dict(),
            'critic_state_dict': self.critic.state_dict(),
            'target_actor_state_dict': self.target_actor.state_dict(),
            'target_critic_state_dict': self.target_critic.state_dict(),
            'actor_optimizer_state_dict': self.actor_optimizer.state_dict(),
            'critic_optimizer_state_dict': self.critic_optimizer.state_dict(),
            'training_step': self.training_step,
            'agent_id': self.agent_id,
            'role': self.role.value,
            'config': self.config
        }
        torch.save(checkpoint, filepath)
        logger.info(f"Saved checkpoint for agent {self.agent_id} to {filepath}")
    
    def load_checkpoint(self, filepath: str) -> None:
        """Load agent checkpoint."""
        checkpoint = torch.load(filepath, map_location=self.device)
        
        self.actor.load_state_dict(checkpoint['actor_state_dict'])
        self.critic.load_state_dict(checkpoint['critic_state_dict'])
        self.target_actor.load_state_dict(checkpoint['target_actor_state_dict'])
        self.target_critic.load_state_dict(checkpoint['target_critic_state_dict'])
        self.actor_optimizer.load_state_dict(checkpoint['actor_optimizer_state_dict'])
        self.critic_optimizer.load_state_dict(checkpoint['critic_optimizer_state_dict'])
        self.training_step = checkpoint['training_step']
        
        logger.info(f"Loaded checkpoint for agent {self.agent_id} from {filepath}")

class MADDPGTrainer:
    """MADDPG trainer for transcendent communication evolution."""
    
    def __init__(
        self,
        config: TrainingConfig,
        debate_environment: TranscendentDebateEnvironment,
        topic_manager: TopicManager
    ):
        self.config = config
        self.device = torch.device(config.device)
        self.debate_env = debate_environment
        self.topic_manager = topic_manager
        
        # Initialize agents
        self.agents: List[MADDPGAgent] = []
        self._initialize_agents()
        
        # Training tracking
        self.training_history: List[Dict[str, Any]] = []
        self.best_performance = 0.0
        self.training_step = 0
        
        # Threading for parallel training
        self.executor = ThreadPoolExecutor(max_workers=config.num_workers)
        self.lock = threading.Lock()
        
        logger.info(f"Initialized MADDPG trainer with {len(self.agents)} agents")
    
    def _initialize_agents(self) -> None:
        """Initialize MADDPG agents."""
        # Define state and action dimensions based on protocol
        state_dim = self.config.protocol_dimensions + 512  # Protocol + concept embedding
        action_dim = self.config.protocol_dimensions
        
        # Create agents with different roles
        roles = [AgentRole.ENCODER, AgentRole.ENCODER, AgentRole.ENCODER,
                AgentRole.DECODER, AgentRole.DECODER, AgentRole.DECODER,
                AgentRole.CRITIC, AgentRole.CRITIC,
                AgentRole.SYNTHESIZER, AgentRole.SYNTHESIZER]
        
        for i, role in enumerate(roles):
            agent = MADDPGAgent(
                agent_id=f"maddpg_agent_{i}",
                role=role,
                state_dim=state_dim,
                action_dim=action_dim,
                config=self.config,
                device=self.config.device
            )
            self.agents.append(agent)
    
    def _calculate_reward(
        self,
        debate_result: DebateResult,
        agent_contributions: Dict[str, float]
    ) -> float:
        """Calculate reward for agent based on debate performance."""
        # Base reward from debate performance
        base_reward = debate_result.overall_score
        
        # Weight components
        efficiency_reward = debate_result.final_protocol_efficiency * self.config.efficiency_weight
        depth_reward = debate_result.philosophical_depth_achieved * self.config.depth_weight
        novelty_reward = debate_result.communication_novelty * self.config.novelty_weight
        transcendence_reward = self._calculate_transcendence_reward(debate_result) * self.config.transcendence_weight
        
        # Combine rewards
        total_reward = (efficiency_reward + depth_reward + novelty_reward + transcendence_reward)
        
        # Add agent-specific contribution bonus
        agent_bonus = 0.0
        for agent_id, contribution in agent_contributions.items():
            agent_bonus += contribution * 0.1
        
        final_reward = total_reward + agent_bonus
        
        return final_reward
    
    def _calculate_transcendence_reward(self, debate_result: DebateResult) -> float:
        """Calculate transcendence reward based on how well protocols transcend human language."""
        # Get topic characteristics
        topic = debate_result.topic
        
        # Calculate transcendence achievement
        transcendence_score = (
            debate_result.final_protocol_efficiency * topic.transcendence_potential +
            debate_result.communication_novelty * topic.human_language_limits
        ) / 2.0
        
        return transcendence_score
    
    def _prepare_agent_state(
        self,
        debate_result: DebateResult,
        agent_id: str
    ) -> torch.Tensor:
        """Prepare state representation for agent."""
        # Combine protocol and concept information
        topic_embedding = debate_result.topic.concept_embedding
        
        # Create agent-specific state
        agent_state = torch.zeros(self.config.protocol_dimensions, device=self.device)
        
        # Add protocol information (simplified for now)
        agent_state[:len(topic_embedding)] = topic_embedding[:self.config.protocol_dimensions]
        
        # Combine with concept embedding
        full_state = torch.cat([agent_state, topic_embedding])
        
        return full_state
    
    def train_epoch(self, num_debates: int = 10) -> Dict[str, Any]:
        """Train for one epoch with multiple debates."""
        epoch_start_time = time.time()
        
        # Run debates
        debate_results = []
        for i in range(num_debates):
            # Select topic for debate
            topic = self.topic_manager.get_random_topic(min_transcendence=0.7)
            
            # Run debate
            debate_result = self.debate_env.run_complete_debate(topic=topic, max_rounds=5)
            debate_results.append(debate_result)
            
            logger.info(f"Debate {i+1}/{num_debates} completed: Score {debate_result.overall_score:.4f}")
        
        # Train agents based on debate results
        training_metrics = self._train_agents_on_debates(debate_results)
        
        # Calculate epoch metrics
        epoch_duration = time.time() - epoch_start_time
        avg_debate_score = np.mean([dr.overall_score for dr in debate_results])
        best_debate_score = max([dr.overall_score for dr in debate_results])
        
        epoch_metrics = {
            "epoch": self.training_step,
            "num_debates": num_debates,
            "avg_debate_score": avg_debate_score,
            "best_debate_score": best_debate_score,
            "epoch_duration": epoch_duration,
            "training_metrics": training_metrics
        }
        
        # Update best performance
        if best_debate_score > self.best_performance:
            self.best_performance = best_debate_score
            epoch_metrics["new_best"] = True
        
        # Store training history
        self.training_history.append(epoch_metrics)
        self.training_step += 1
        
        return epoch_metrics
    
    def _train_agents_on_debates(
        self,
        debate_results: List[DebateResult]
    ) -> Dict[str, Any]:
        """Train agents based on debate results."""
        all_training_metrics = {}
        
        for agent in self.agents:
            # Prepare experiences for this agent
            experiences = []
            
            for debate_result in debate_results:
                # Calculate reward for this agent
                agent_contributions = {agent.agent_id: 1.0}  # Simplified
                reward = self._calculate_reward(debate_result, agent_contributions)
                
                # Prepare state
                state = self._prepare_agent_state(debate_result, agent.agent_id)
                
                # Generate action (simplified)
                action = agent.select_action(state.unsqueeze(0), add_noise=False).squeeze(0)
                
                # Next state (simplified)
                next_state = state + torch.randn_like(state) * 0.1
                
                # Store experience
                agent.store_experience(state, action, reward, next_state, False)
                
                experiences.append((state, action, reward, next_state))
            
            # Train agent
            if len(agent.experience_buffer) >= self.config.batch_size:
                # Get other agents' data for MADDPG training
                other_states = [exp[0] for exp in experiences[:len(self.agents)-1]]
                other_actions = [exp[1] for exp in experiences[:len(self.agents)-1]]
                other_next_states = [exp[3] for exp in experiences[:len(self.agents)-1]]
                other_next_actions = [torch.randn_like(exp[1]) for exp in experiences[:len(self.agents)-1]]
                
                training_metrics = agent.train_step(
                    other_states, other_actions, other_next_states, other_next_actions
                )
                all_training_metrics[agent.agent_id] = training_metrics
            
            # Update target networks periodically
            if self.training_step % self.config.target_update_frequency == 0:
                agent.update_target_networks()
        
        return all_training_metrics
    
    def train(
        self,
        num_epochs: Optional[int] = None,
        save_checkpoints: bool = True,
        checkpoint_frequency: int = 100
    ) -> List[Dict[str, Any]]:
        """Train the MADDPG system."""
        if num_epochs is None:
            num_epochs = self.config.num_epochs
        
        logger.info(f"Starting MADDPG training for {num_epochs} epochs")
        
        training_results = []
        
        for epoch in range(num_epochs):
            try:
                # Train one epoch
                epoch_metrics = self.train_epoch(num_debates=5)
                training_results.append(epoch_metrics)
                
                # Log progress
                logger.info(
                    f"Epoch {epoch+1}/{num_epochs}: "
                    f"Avg Score: {epoch_metrics['avg_debate_score']:.4f}, "
                    f"Best Score: {epoch_metrics['best_debate_score']:.4f}, "
                    f"Duration: {epoch_metrics['epoch_duration']:.2f}s"
                )
                
                # Save checkpoints
                if save_checkpoints and (epoch + 1) % checkpoint_frequency == 0:
                    self.save_checkpoints(f"checkpoints/epoch_{epoch+1}")
                
                # Early stopping if performance plateaus
                if epoch > 50:
                    recent_scores = [r['avg_debate_score'] for r in training_results[-10:]]
                    if max(recent_scores) - min(recent_scores) < 0.01:
                        logger.info("Performance plateau detected, stopping training")
                        break
                
            except Exception as e:
                logger.error(f"Error in epoch {epoch}: {e}")
                continue
        
        logger.info(f"MADDPG training completed. Best performance: {self.best_performance:.4f}")
        
        return training_results
    
    def save_checkpoints(self, directory: str) -> None:
        """Save checkpoints for all agents."""
        import os
        os.makedirs(directory, exist_ok=True)
        
        for agent in self.agents:
            checkpoint_path = os.path.join(directory, f"{agent.agent_id}_checkpoint.pth")
            agent.save_checkpoint(checkpoint_path)
        
        # Save trainer state
        trainer_state = {
            'training_step': self.training_step,
            'best_performance': self.best_performance,
            'training_history': self.training_history,
            'config': self.config
        }
        trainer_path = os.path.join(directory, "trainer_state.pth")
        torch.save(trainer_state, trainer_path)
        
        logger.info(f"Saved checkpoints to {directory}")
    
    def load_checkpoints(self, directory: str) -> None:
        """Load checkpoints for all agents."""
        import os
        
        for agent in self.agents:
            checkpoint_path = os.path.join(directory, f"{agent.agent_id}_checkpoint.pth")
            if os.path.exists(checkpoint_path):
                agent.load_checkpoint(checkpoint_path)
        
        # Load trainer state
        trainer_path = os.path.join(directory, "trainer_state.pth")
        if os.path.exists(trainer_path):
            trainer_state = torch.load(trainer_path, map_location=self.device)
            self.training_step = trainer_state['training_step']
            self.best_performance = trainer_state['best_performance']
            self.training_history = trainer_state['training_history']
            
            logger.info(f"Loaded checkpoints from {directory}")
    
    def get_training_statistics(self) -> Dict[str, Any]:
        """Get comprehensive training statistics."""
        if not self.training_history:
            return {"message": "No training history available"}
        
        recent_history = self.training_history[-10:]  # Last 10 epochs
        
        return {
            "total_epochs": len(self.training_history),
            "best_performance": self.best_performance,
            "current_training_step": self.training_step,
            "recent_avg_score": np.mean([h['avg_debate_score'] for h in recent_history]),
            "recent_best_score": max([h['best_debate_score'] for h in recent_history]),
            "recent_avg_duration": np.mean([h['epoch_duration'] for h in recent_history]),
            "performance_trend": self._calculate_performance_trend(),
            "agent_training_stats": self._get_agent_training_stats()
        }
    
    def _calculate_performance_trend(self) -> float:
        """Calculate performance trend over recent epochs."""
        if len(self.training_history) < 2:
            return 0.0
        
        recent_scores = [h['avg_debate_score'] for h in self.training_history[-10:]]
        if len(recent_scores) < 2:
            return 0.0
        
        x = np.arange(len(recent_scores))
        trend = np.polyfit(x, recent_scores, 1)[0]
        return trend
    
    def _get_agent_training_stats(self) -> Dict[str, Any]:
        """Get training statistics for individual agents."""
        stats = {}
        
        for agent in self.agents:
            stats[agent.agent_id] = {
                "training_steps": agent.training_step,
                "experience_buffer_size": len(agent.experience_buffer),
                "learning_rate_actor": agent.actor_scheduler.get_last_lr()[0],
                "learning_rate_critic": agent.critic_scheduler.get_last_lr()[0]
            }
        
        return stats
    
    def cleanup(self) -> None:
        """Clean up trainer resources."""
        if self.executor:
            self.executor.shutdown(wait=True)
        
        logger.info("MADDPG trainer cleaned up")

if __name__ == "__main__":
    # Test MADDPG training system
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    
    # Create configuration
    config = TrainingConfig(
        learning_rate=1e-3,
        num_epochs=10,
        num_agents=10,
        device=device
    )
    
    # Create components
    debate_env = TranscendentDebateEnvironment(
        num_agents=config.num_agents,
        device=device
    )
    topic_manager = TopicManager(device=device)
    
    # Create trainer
    trainer = MADDPGTrainer(config, debate_env, topic_manager)
    
    try:
        # Run short training session
        print("Starting MADDPG training test...")
        training_results = trainer.train(num_epochs=3, save_checkpoints=False)
        
        # Print results
        for result in training_results:
            print(f"Epoch {result['epoch']}: Avg Score {result['avg_debate_score']:.4f}")
        
        # Get statistics
        stats = trainer.get_training_statistics()
        print(f"Training statistics: {stats}")
        
    finally:
        # Cleanup
        trainer.cleanup()
        debate_env.cleanup()
    
    print("MADDPG training test completed successfully!")
