"""
Multi-Agent Training Script for Advanced Transcendent Communication System.
Implements 10 AI agents with MADDPG, protocol evolution, and real-time debates.
"""

import torch
import ray
import logging
import os
import time
import json
import numpy as np
from typing import Dict, List, Tuple, Any
from datetime import datetime
import psutil
import GPUtil

# Import our advanced components
from src.environment.advanced_debate_env import AdvancedDebateEnvironment
from src.environment.advanced_agent import AgentPersonality, CommunicationProtocol
from src.training.maddpg_transcendent import MADDPG
from src.evolution.protocol_genetics import ProtocolGeneticAlgorithm
from configs.hardware_config import HardwareConfig
from configs.training_config import TrainingConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('multi_agent_training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class MultiAgentTrainer:
    """
    Advanced multi-agent trainer with MADDPG and protocol evolution.
    """
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.hardware_config = HardwareConfig()
        self.training_config = TrainingConfig()
        
        # Initialize Ray
        if not ray.is_initialized():
            ray.init(
                num_cpus=self.hardware_config.ray_num_cpus,
                num_gpus=self.hardware_config.ray_num_gpus,
                ignore_reinit_error=True
            )
            logger.info("Ray initialized for multi-agent training")
        
        # Initialize debate environment
        self.debate_env = AdvancedDebateEnvironment(num_agents=10, device=str(self.device))
        
        # Initialize MADDPG
        self.maddpg = MADDPG(
            num_agents=10,
            state_dim=512,  # Concept embedding dimension
            action_dim=1024,  # Protocol dimension
            device=str(self.device)
        )
        
        # Initialize genetic algorithm for protocol evolution
        self.genetic_algorithm = ProtocolGeneticAlgorithm(
            population_size=50,
            mutation_rate=0.1,
            crossover_rate=0.8,
            device=str(self.device)
        )
        
        # Training metrics
        self.training_history = {
            'sessions': [],
            'transcendence_scores': [],
            'protocol_evolutions': [],
            'agent_performances': [],
            'system_stats': []
        }
        
        logger.info("Multi-Agent Trainer initialized")
    
    def train_maddpg_agents(self, num_episodes: int = 100):
        """Train agents using MADDPG algorithm."""
        logger.info(f"Starting MADDPG training for {num_episodes} episodes")
        
        for episode in range(num_episodes):
            episode_start_time = time.time()
            
            # Run a debate session
            topic_id = self._select_training_topic()
            debate_session = self.debate_env.run_complete_debate(topic_id, num_rounds=8)
            
            # Extract states, actions, and rewards for MADDPG
            states, actions, rewards = self._extract_maddpg_data(debate_session)
            
            # Train MADDPG agents
            if len(states) > 0:
                maddpg_loss = self.maddpg.update(states, actions, rewards)
                
                # Log MADDPG training progress
                if episode % 10 == 0:
                    logger.info(f"MADDPG Episode {episode}: Loss = {maddpg_loss:.4f}")
            
            # Evolve protocols based on performance
            if episode % 5 == 0:
                self._evolve_agent_protocols(debate_session)
            
            # Update training history
            episode_duration = time.time() - episode_start_time
            self.training_history['sessions'].append({
                'episode': episode,
                'topic_id': topic_id,
                'transcendence_score': debate_session.final_transcendence_score,
                'duration': episode_duration,
                'timestamp': time.time()
            })
            
            # Log progress
            if episode % 10 == 0:
                avg_transcendence = np.mean([
                    session['transcendence_score'] 
                    for session in self.training_history['sessions'][-10:]
                ])
                logger.info(f"Episode {episode}: Average transcendence = {avg_transcendence:.4f}")
            
            # Save checkpoint
            if episode % 20 == 0:
                self.save_multi_agent_checkpoint(episode)
        
        logger.info("MADDPG training completed!")
    
    def _select_training_topic(self) -> str:
        """Select a topic for training based on curriculum."""
        # Simple curriculum: start with easier topics, progress to harder ones
        topics = list(self.debate_env.topic_manager.topics.keys())
        return np.random.choice(topics)
    
    def _extract_maddpg_data(self, debate_session) -> Tuple[List, List, List]:
        """Extract states, actions, and rewards from debate session for MADDPG."""
        states = []
        actions = []
        rewards = []
        
        for round_data in debate_session.rounds:
            for agent_id, response in round_data.agent_responses.items():
                # State: concept embedding
                concept_embedding = self.debate_env.topic_manager.get_concept_embedding(
                    round_data.topic_id
                )
                states.append(concept_embedding.numpy())
                
                # Action: generated protocol
                protocol = np.array(response['protocol'])
                actions.append(protocol)
                
                # Reward: transcendence score
                reward = response['transcendence_potential']
                rewards.append(reward)
        
        return states, actions, rewards
    
    def _evolve_agent_protocols(self, debate_session):
        """Evolve agent protocols using genetic algorithm."""
        # Collect performance metrics for each agent
        agent_performances = []
        
        for round_data in debate_session.rounds:
            for agent_id, response in round_data.agent_responses.items():
                performance = {
                    'agent_id': agent_id,
                    'transcendence': response['transcendence_potential'],
                    'confidence': response['confidence'],
                    'protocol': response['protocol']
                }
                agent_performances.append(performance)
        
        # Use genetic algorithm to evolve protocols
        if len(agent_performances) > 0:
            evolved_protocols = self.genetic_algorithm.evolve_protocols(agent_performances)
            
            # Update agent protocols
            for agent_id, new_protocol in evolved_protocols.items():
                # Find agent and update protocol (simplified for now)
                logger.info(f"Evolved protocol for agent {agent_id}")
        
        # Update training history
        self.training_history['protocol_evolutions'].append({
            'session_id': debate_session.session_id,
            'num_evolutions': len(agent_performances),
            'timestamp': time.time()
        })
    
    def run_comprehensive_training(self, num_sessions: int = 100):
        """Run comprehensive multi-agent training."""
        logger.info(f"Starting comprehensive multi-agent training for {num_sessions} sessions")
        
        # Phase 1: MADDPG training
        logger.info("Phase 1: MADDPG Training")
        self.train_maddpg_agents(num_episodes=num_sessions // 2)
        
        # Phase 2: Curriculum learning
        logger.info("Phase 2: Curriculum Learning")
        self.debate_env.run_curriculum_training(
            num_sessions=num_sessions // 2,
            topics_per_session=3
        )
        
        # Phase 3: Protocol evolution
        logger.info("Phase 3: Advanced Protocol Evolution")
        self._run_advanced_protocol_evolution()
        
        logger.info("Comprehensive multi-agent training completed!")
    
    def _run_advanced_protocol_evolution(self):
        """Run advanced protocol evolution with genetic algorithms."""
        logger.info("Running advanced protocol evolution...")
        
        # Run multiple evolution cycles
        for cycle in range(10):
            # Run debates to collect performance data
            topic_ids = np.random.choice(
                list(self.debate_env.topic_manager.topics.keys()), 
                size=5
            )
            
            cycle_performances = []
            for topic_id in topic_ids:
                debate_session = self.debate_env.run_complete_debate(topic_id)
                cycle_performances.append(debate_session.final_transcendence_score)
            
            # Evolve protocols based on performance
            self.debate_env.evolve_agent_protocols(performance_threshold=0.6)
            
            avg_performance = np.mean(cycle_performances)
            logger.info(f"Evolution cycle {cycle + 1}: Average performance = {avg_performance:.4f}")
        
        logger.info("Advanced protocol evolution completed!")
    
    def save_multi_agent_checkpoint(self, session_num: int):
        """Save comprehensive multi-agent checkpoint."""
        checkpoint_dir = "checkpoints/multi_agent"
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        # Get current agent stats
        agent_stats = [ray.get(agent.get_agent_stats.remote()) for agent in self.debate_env.agents]
        
        checkpoint = {
            'session_num': session_num,
            'training_history': self.training_history,
            'agent_stats': agent_stats,
            'maddpg_state': self.maddpg.get_state_dict(),
            'genetic_algorithm_state': self.genetic_algorithm.get_state_dict(),
            'environment_stats': self.debate_env.get_environment_stats(),
            'timestamp': datetime.now().isoformat()
        }
        
        checkpoint_path = os.path.join(checkpoint_dir, f"multi_agent_checkpoint_{session_num}.json")
        with open(checkpoint_path, 'w') as f:
            json.dump(checkpoint, f, indent=2, default=str)
        
        logger.info(f"Multi-agent checkpoint saved: {checkpoint_path}")
    
    def run_final_evaluation(self) -> Dict[str, Any]:
        """Run final evaluation of the multi-agent system."""
        logger.info("Running final evaluation...")
        
        # Test on diverse topics
        test_topics = np.random.choice(
            list(self.debate_env.topic_manager.topics.keys()),
            size=10,
            replace=False
        )
        
        evaluation_results = {
            'test_topics': [],
            'transcendence_scores': [],
            'protocol_distributions': [],
            'agent_performances': []
        }
        
        for topic_id in test_topics:
            debate_session = self.debate_env.run_complete_debate(topic_id)
            
            evaluation_results['test_topics'].append(topic_id)
            evaluation_results['transcendence_scores'].append(debate_session.final_transcendence_score)
            
            # Get agent stats
            agent_stats = [ray.get(agent.get_agent_stats.remote()) for agent in self.debate_env.agents]
            evaluation_results['agent_performances'].append(agent_stats)
        
        # Calculate final metrics
        final_transcendence = np.mean(evaluation_results['transcendence_scores'])
        final_std = np.std(evaluation_results['transcendence_scores'])
        
        logger.info(f"Final Evaluation Results:")
        logger.info(f"Average Transcendence: {final_transcendence:.4f} ± {final_std:.4f}")
        logger.info(f"Best Transcendence: {np.max(evaluation_results['transcendence_scores']):.4f}")
        logger.info(f"Worst Transcendence: {np.min(evaluation_results['transcendence_scores']):.4f}")
        
        return evaluation_results

def main():
    """Main function to run multi-agent training."""
    try:
        # Create trainer
        trainer = MultiAgentTrainer()
        
        # Run comprehensive training
        trainer.run_comprehensive_training(num_sessions=50)
        
        # Run final evaluation
        final_results = trainer.run_final_evaluation()
        
        # Save final results
        with open('final_multi_agent_results.json', 'w') as f:
            json.dump(final_results, f, indent=2, default=str)
        
        logger.info("Multi-agent training pipeline completed successfully!")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        raise
    finally:
        # Shutdown Ray
        ray.shutdown()
        logger.info("Ray shut down")

if __name__ == "__main__":
    main()
