"""
Enhanced Debate-Driven Training System for Transcendent Communication Evolution
"""

import torch
import asyncio
import logging
import random
import time
import json
import os
from typing import Dict, List, Any, Tuple, Optional
from collections import deque

# Import our enhanced components
from src.environment.philosophical_debate_env import (
    PhilosophicalDebateEnvironment, DebatePhase, CommunicationProtocol, DebateMove, DebateOutcome
)
from src.environment.enhanced_philosophical_agents import (
    EnhancedPhilosophicalAgent, PhilosophicalPersonality
)
from src.environment.topic_manager import TopicManager
from src.integrations.deepseek_integration import DeepSeekIntegration, AgentPersonality
from src.evolution.communication_protocol_evolution import (
    CommunicationProtocolEvolution, EvolutionTrigger, CommunicationMetrics
)
from src.models.sonic_code_generator import SonicCodeGenerator, SonicEvolutionEngine
from src.utils.monitoring import SystemMonitor

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnhancedDebateTrainer:
    """
    Enhanced trainer that orchestrates philosophical debates between AI agents
    to evolve transcendent communication protocols.
    """
    
    def __init__(self, device: str = "cuda"):
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        
        # Core components
        self.debate_environment = None
        self.topic_manager = None
        self.deepseek_integration = None
        self.protocol_evolution = None
        self.sonic_generator = None
        self.system_monitor = None
        
        # Agents
        self.agents = {}
        self.agent_personalities = [
            PhilosophicalPersonality.ANALYTICAL,
            PhilosophicalPersonality.TRANSCENDENTAL,
            PhilosophicalPersonality.EXISTENTIAL,
            PhilosophicalPersonality.PRAGMATIC,
            PhilosophicalPersonality.SCIENTIFIC,
            PhilosophicalPersonality.MYSTICAL,
            PhilosophicalPersonality.SKEPTICAL,
            PhilosophicalPersonality.IDEALISTIC,
            PhilosophicalPersonality.NIHILISTIC,
            PhilosophicalPersonality.HOLISTIC
        ]
        
        # Training state
        self.training_history = deque(maxlen=1000)
        self.current_epoch = 0
        self.best_transcendence_score = 0.0
        self.total_debates = 0
        self.transcendence_achievements = 0
        
        # Performance tracking
        self.performance_metrics = {
            "debate_success_rate": 0.0,
            "protocol_evolution_rate": 0.0,
            "transcendence_achievement_rate": 0.0,
            "communication_efficiency": 0.0,
            "overall_training_quality": 0.0
        }
        
        logger.info(f"Enhanced Debate Trainer initialized on {self.device}")
    
    async def setup_components(self):
        """Initialize all training components."""
        logger.info("Setting up enhanced debate training components...")
        
        # Initialize core components
        self.debate_environment = PhilosophicalDebateEnvironment(device=str(self.device))
        self.topic_manager = TopicManager(device=str(self.device))
        self.deepseek_integration = DeepSeekIntegration()
        self.protocol_evolution = CommunicationProtocolEvolution(device=str(self.device))
        self.sonic_generator = SonicCodeGenerator(device=str(self.device))
        self.system_monitor = SystemMonitor()
        
        # Initialize agents
        await self._initialize_agents()
        
        # Register agents with debate environment
        for agent_id, agent in self.agents.items():
            self.debate_environment.register_agent(agent_id, agent)
        
        logger.info(f"Enhanced debate training setup completed with {len(self.agents)} agents")
    
    async def _initialize_agents(self):
        """Initialize all philosophical agents."""
        logger.info("Initializing philosophical agents...")
        
        for i, personality in enumerate(self.agent_personalities):
            agent_id = f"agent_{i+1}_{personality.value}"
            
            agent = EnhancedPhilosophicalAgent(
                agent_id=agent_id,
                personality=personality,
                device=str(self.device),
                deepseek_integration=self.deepseek_integration
            )
            
            self.agents[agent_id] = agent
            logger.info(f"Initialized agent {agent_id} with {personality.value} personality")
        
        logger.info(f"Initialized {len(self.agents)} philosophical agents")
    
    async def train_with_enhanced_debates(self, num_epochs: int = 20, debates_per_epoch: int = 5):
        """
        Train the system through enhanced philosophical debates.
        
        Args:
            num_epochs: Number of training epochs
            debates_per_epoch: Number of debates per epoch
        """
        logger.info(f"Starting enhanced debate training for {num_epochs} epochs...")
        
        # Create checkpoint directory
        os.makedirs("checkpoints/enhanced_debate", exist_ok=True)
        
        for epoch in range(1, num_epochs + 1):
            self.current_epoch = epoch
            epoch_start_time = time.time()
            
            logger.info(f"=== EPOCH {epoch}/{num_epochs} ===")
            
            # Conduct debates for this epoch
            epoch_results = await self._conduct_epoch_debates(debates_per_epoch)
            
            # Evaluate epoch performance
            epoch_metrics = await self._evaluate_epoch_performance(epoch_results)
            
            # Update training metrics
            self._update_training_metrics(epoch_metrics)
            
            # Log epoch results
            epoch_duration = time.time() - epoch_start_time
            logger.info(f"Epoch {epoch} completed in {epoch_duration:.2f}s")
            logger.info(f"Epoch Metrics: {epoch_metrics}")
            
            # Save checkpoints
            if epoch % 3 == 0:
                await self._save_checkpoint(epoch, epoch_metrics)
            
            # Check for transcendence achievements
            if epoch_metrics["transcendence_achievements"] > 0:
                logger.info(f"🎉 TRANSCENDENCE ACHIEVED in epoch {epoch}!")
                self.transcendence_achievements += epoch_metrics["transcendence_achievements"]
        
        logger.info("Enhanced debate training completed!")
        await self._generate_final_report()
    
    async def _conduct_epoch_debates(self, debates_per_epoch: int) -> List[DebateOutcome]:
        """Conduct debates for a single epoch."""
        epoch_results = []
        
        # Get random topics for this epoch
        topic_ids = list(self.topic_manager.topics.keys())
        selected_topics = random.sample(topic_ids, min(debates_per_epoch, len(topic_ids)))
        
        for i, topic_id in enumerate(selected_topics):
            logger.info(f"Debate {i+1}/{debates_per_epoch}: Topic {topic_id}")
            
            # Select agent pairs for debate
            agent_pairs = self._select_agent_pairs()
            
            try:
                # Conduct debate
                debate_result = await self.debate_environment.conduct_debate(
                    topic_id=topic_id,
                    agent_pairs=agent_pairs,
                    max_moves_per_agent=5,
                    enable_protocol_evolution=True
                )
                
                epoch_results.append(debate_result)
                self.total_debates += 1
                
                # Log debate summary
                logger.info(f"Debate completed: {len(debate_result.moves)} moves, "
                           f"winner: {debate_result.winner}, "
                           f"transcendence: {debate_result.transcendence_achieved}")
                
                # Store in training history
                self.training_history.append(debate_result)
                
            except Exception as e:
                logger.error(f"Error in debate {i+1}: {e}")
                continue
        
        return epoch_results
    
    def _select_agent_pairs(self) -> List[Tuple[str, str]]:
        """Select agent pairs for debates."""
        agent_ids = list(self.agents.keys())
        pairs = []
        
        # Create diverse pairings
        for i in range(0, len(agent_ids), 2):
            if i + 1 < len(agent_ids):
                pairs.append((agent_ids[i], agent_ids[i + 1]))
        
        # Add some cross-personality debates
        if len(agent_ids) >= 4:
            pairs.append((agent_ids[0], agent_ids[-1]))  # First and last
            pairs.append((agent_ids[1], agent_ids[-2]))  # Second and second-last
        
        return pairs[:3]  # Limit to 3 pairs per debate
    
    async def _evaluate_epoch_performance(self, epoch_results: List[DebateOutcome]) -> Dict[str, Any]:
        """Evaluate the performance of an epoch."""
        if not epoch_results:
            return {
                "total_debates": 0,
                "successful_debates": 0,
                "transcendence_achievements": 0,
                "average_efficiency": 0.0,
                "average_transcendence": 0.0,
                "protocol_evolutions": 0,
                "communication_evolution": {}
            }
        
        # Calculate metrics
        total_debates = len(epoch_results)
        successful_debates = sum(1 for result in epoch_results if result.winner is not None)
        transcendence_achievements = sum(1 for result in epoch_results if result.transcendence_achieved)
        
        # Communication metrics
        all_moves = []
        for result in epoch_results:
            all_moves.extend(result.moves)
        
        if all_moves:
            average_efficiency = sum(move.communication_efficiency for move in all_moves) / len(all_moves)
            average_transcendence = sum(move.transcendence_score for move in all_moves) / len(all_moves)
        else:
            average_efficiency = 0.0
            average_transcendence = 0.0
        
        # Protocol evolution metrics
        evolution_stats = self.protocol_evolution.get_evolution_statistics()
        protocol_evolutions = evolution_stats["total_evolutions"]
        
        # Communication evolution analysis
        communication_evolution = {}
        for result in epoch_results:
            if result.communication_evolution:
                for key, value in result.communication_evolution.items():
                    if key not in communication_evolution:
                        communication_evolution[key] = []
                    communication_evolution[key].append(value)
        
        return {
            "total_debates": total_debates,
            "successful_debates": successful_debates,
            "transcendence_achievements": transcendence_achievements,
            "average_efficiency": average_efficiency,
            "average_transcendence": average_transcendence,
            "protocol_evolutions": protocol_evolutions,
            "communication_evolution": communication_evolution,
            "success_rate": successful_debates / total_debates if total_debates > 0 else 0.0
        }
    
    def _update_training_metrics(self, epoch_metrics: Dict[str, Any]):
        """Update overall training metrics."""
        # Update performance metrics
        self.performance_metrics["debate_success_rate"] = epoch_metrics.get("success_rate", 0.0)
        self.performance_metrics["communication_efficiency"] = epoch_metrics.get("average_efficiency", 0.0)
        
        # Update transcendence tracking
        if epoch_metrics.get("transcendence_achievements", 0) > 0:
            self.transcendence_achievements += epoch_metrics["transcendence_achievements"]
            if epoch_metrics.get("average_transcendence", 0) > self.best_transcendence_score:
                self.best_transcendence_score = epoch_metrics["average_transcendence"]
        
        # Update protocol evolution rate
        evolution_stats = self.protocol_evolution.get_evolution_statistics()
        self.performance_metrics["protocol_evolution_rate"] = evolution_stats.get("success_rate", 0.0)
        
        # Calculate overall training quality
        self.performance_metrics["overall_training_quality"] = (
            self.performance_metrics["debate_success_rate"] * 0.3 +
            self.performance_metrics["communication_efficiency"] * 0.3 +
            self.performance_metrics["protocol_evolution_rate"] * 0.2 +
            (self.best_transcendence_score) * 0.2
        )
    
    async def _save_checkpoint(self, epoch: int, epoch_metrics: Dict[str, Any]):
        """Save training checkpoint."""
        checkpoint_data = {
            "epoch": epoch,
            "epoch_metrics": epoch_metrics,
            "performance_metrics": self.performance_metrics,
            "total_debates": self.total_debates,
            "transcendence_achievements": self.transcendence_achievements,
            "best_transcendence_score": self.best_transcendence_score,
            "evolution_statistics": self.protocol_evolution.get_evolution_statistics(),
            "agent_statistics": {
                agent_id: agent.get_agent_statistics() 
                for agent_id, agent in self.agents.items()
            },
            "timestamp": time.time()
        }
        
        checkpoint_path = f"checkpoints/enhanced_debate/epoch_{epoch}_checkpoint.json"
        with open(checkpoint_path, 'w') as f:
            json.dump(checkpoint_data, f, indent=2, default=str)
        
        logger.info(f"Checkpoint saved: {checkpoint_path}")
    
    async def _generate_final_report(self):
        """Generate final training report."""
        logger.info("Generating final training report...")
        
        # Get final statistics
        evolution_stats = self.protocol_evolution.get_evolution_statistics()
        system_stats = self.system_monitor.get_system_stats()
        
        final_report = {
            "training_summary": {
                "total_epochs": self.current_epoch,
                "total_debates": self.total_debates,
                "transcendence_achievements": self.transcendence_achievements,
                "best_transcendence_score": self.best_transcendence_score
            },
            "performance_metrics": self.performance_metrics,
            "evolution_statistics": evolution_stats,
            "agent_evolution_summaries": {
                agent_id: self.protocol_evolution.get_agent_evolution_summary(agent_id)
                for agent_id in self.agents.keys()
            },
            "system_statistics": system_stats,
            "training_history_length": len(self.training_history),
            "timestamp": time.time()
        }
        
        # Save final report
        with open("enhanced_debate_final_report.json", 'w') as f:
            json.dump(final_report, f, indent=2, default=str)
        
        logger.info("Final report saved: enhanced_debate_final_report.json")
        
        # Print summary
        logger.info("=== ENHANCED DEBATE TRAINING SUMMARY ===")
        logger.info(f"Total Epochs: {self.current_epoch}")
        logger.info(f"Total Debates: {self.total_debates}")
        logger.info(f"Transcendence Achievements: {self.transcendence_achievements}")
        logger.info(f"Best Transcendence Score: {self.best_transcendence_score:.4f}")
        logger.info(f"Overall Training Quality: {self.performance_metrics['overall_training_quality']:.4f}")
        logger.info(f"Protocol Evolutions: {evolution_stats['total_evolutions']}")
        logger.info(f"Evolution Success Rate: {evolution_stats['success_rate']:.4f}")
    
    async def monitor_training_progress(self):
        """Monitor training progress in real-time."""
        while True:
            try:
                # Get current system stats
                system_stats = self.system_monitor.get_system_stats()
                
                # Log progress
                logger.info(f"Training Progress - Epoch: {self.current_epoch}, "
                           f"Debates: {self.total_debates}, "
                           f"Transcendence: {self.transcendence_achievements}, "
                           f"GPU Usage: {system_stats.get('gpu_utilization', 0):.1f}%")
                
                await asyncio.sleep(30)  # Monitor every 30 seconds
                
            except Exception as e:
                logger.error(f"Error in monitoring: {e}")
                await asyncio.sleep(10)
    
    def get_current_status(self) -> Dict[str, Any]:
        """Get current training status."""
        evolution_stats = self.protocol_evolution.get_evolution_statistics()
        system_stats = self.system_monitor.get_system_stats()
        
        return {
            "current_epoch": self.current_epoch,
            "total_debates": self.total_debates,
            "transcendence_achievements": self.transcendence_achievements,
            "best_transcendence_score": self.best_transcendence_score,
            "performance_metrics": self.performance_metrics,
            "evolution_statistics": evolution_stats,
            "system_stats": system_stats,
            "active_agents": len(self.agents),
            "training_history_length": len(self.training_history)
        }

async def main():
    """Main training function."""
    logger.info("🚀 Starting Enhanced Debate-Driven Training System")
    
    # Initialize trainer
    trainer = EnhancedDebateTrainer()
    
    # Setup components
    await trainer.setup_components()
    
    # Start monitoring task
    monitoring_task = asyncio.create_task(trainer.monitor_training_progress())
    
    try:
        # Start training
        await trainer.train_with_enhanced_debates(
            num_epochs=20,
            debates_per_epoch=5
        )
        
    except KeyboardInterrupt:
        logger.info("Training interrupted by user")
        
    except Exception as e:
        logger.error(f"Training error: {e}")
        
    finally:
        # Cleanup
        monitoring_task.cancel()
        await trainer.deepseek_integration.close()
        
        # Final status
        final_status = trainer.get_current_status()
        logger.info(f"Final Training Status: {final_status}")
        
        logger.info("Enhanced Debate Training System completed!")

if __name__ == "__main__":
    asyncio.run(main())
