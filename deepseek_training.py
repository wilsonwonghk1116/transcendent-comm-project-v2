"""
DeepSeek-Enhanced Training Script for Transcendent Communication System.
Integrates DeepSeek R1 for enhanced philosophical reasoning and protocol evaluation.
"""

import torch
import ray
import asyncio
import logging
import os
import time
import json
import numpy as np
from typing import Dict, List, Tuple, Any
from datetime import datetime
import psutil
import GPUtil

# Import our components
from src.integrations.deepseek_integration import DeepSeekIntegration, DeepSeekEnhancedAgent
from src.environment.topic_manager import TopicManager
from src.models.advanced_encoder import AdvancedTranscendentEncoder, AdvancedTranscendentDecoder
from src.utils.monitoring import SystemMonitor
from configs.hardware_config import HardwareConfig
from configs.training_config import TrainingConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('deepseek_training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DeepSeekEnhancedTrainer:
    """
    Enhanced trainer that integrates DeepSeek for philosophical reasoning and evaluation.
    """
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.hardware_config = HardwareConfig()
        self.training_config = TrainingConfig()
        
        # Initialize DeepSeek integration
        self.deepseek_integration = DeepSeekIntegration()
        
        # Initialize system monitoring
        self.monitor = SystemMonitor()
        
        # Training metrics
        self.training_history = {
            'epochs': [],
            'deepseek_evaluations': [],
            'transcendence_scores': [],
            'philosophical_depth_scores': [],
            'protocol_evolutions': [],
            'system_stats': []
        }
        
        logger.info("DeepSeek Enhanced Trainer initialized")
    
    async def setup_models(self):
        """Initialize models and DeepSeek-enhanced agents."""
        logger.info("Setting up models with DeepSeek integration...")
        
        # Initialize topic manager
        self.topic_manager = TopicManager(device=str(self.device))
        
        # Initialize advanced models
        self.encoder = AdvancedTranscendentEncoder(
            input_dim=self.training_config.embedding_dim,
            protocol_dim=2048,
            num_layers=16,
            num_heads=16,
            ff_dim=8192,
            dropout=0.1,
            device=str(self.device)
        ).to(self.device)
        
        self.decoder = AdvancedTranscendentDecoder(
            protocol_dim=2048,
            output_dim=self.training_config.embedding_dim,
            num_layers=16,
            num_heads=16,
            ff_dim=8192,
            dropout=0.1,
            device=str(self.device)
        ).to(self.device)
        
        # Initialize DeepSeek-enhanced agents
        personalities = ["analytical", "intuitive", "dialectical", "transcendental", 
                        "empirical", "metaphysical", "ethical", "aesthetic", 
                        "pragmatic", "mystical"]
        
        self.deepseek_agents = {}
        async with self.deepseek_integration:
            for i, personality in enumerate(personalities):
                agent_id = f"deepseek_agent_{i:02d}_{personality}"
                self.deepseek_agents[agent_id] = DeepSeekEnhancedAgent(
                    agent_id=agent_id,
                    personality=personality,
                    deepseek_integration=self.deepseek_integration
                )
        
        # Initialize optimizers
        self.encoder_optimizer = torch.optim.AdamW(
            self.encoder.parameters(),
            lr=1e-4,
            weight_decay=0.01,
            betas=(0.9, 0.999)
        )
        
        self.decoder_optimizer = torch.optim.AdamW(
            self.decoder.parameters(),
            lr=1e-4,
            weight_decay=0.01,
            betas=(0.9, 0.999)
        )
        
        logger.info(f"Models setup completed with {len(self.deepseek_agents)} DeepSeek-enhanced agents")
    
    async def run_deepseek_evaluation(self, topic_id: str) -> Dict[str, Any]:
        """Run DeepSeek evaluation on a topic."""
        topic = self.topic_manager.topics[topic_id]
        
        # Generate concept embedding
        concept_embedding = self.topic_manager.get_concept_embedding(topic_id)
        
        # Encode to protocol
        with torch.no_grad():
            protocol, fidelity, transcendence = self.encoder(concept_embedding.unsqueeze(0).to(self.device))
            protocol = protocol.squeeze(0).cpu().numpy()
        
        # Get DeepSeek evaluations from multiple agents
        evaluations = []
        async with self.deepseek_integration:
            for agent_id, agent in self.deepseek_agents.items():
                try:
                    # Generate philosophical insight
                    insight = await agent.generate_enhanced_response(
                        topic=topic.question,
                        context={"depth": "transcendent"}
                    )
                    
                    # Evaluate protocol transcendence
                    protocol_eval = await agent.evaluate_protocol_transcendence(
                        protocol_vector=protocol,
                        topic=topic.question
                    )
                    
                    evaluations.append({
                        "agent_id": agent_id,
                        "insight": insight,
                        "protocol_evaluation": protocol_eval
                    })
                    
                except Exception as e:
                    logger.warning(f"Error in DeepSeek evaluation for {agent_id}: {e}")
                    continue
        
        # Aggregate evaluations
        if evaluations:
            avg_confidence = np.mean([e["insight"]["confidence"] for e in evaluations])
            avg_response_time = np.mean([e["insight"]["response_time"] for e in evaluations])
            
            # Extract transcendence scores from protocol evaluations
            transcendence_scores = []
            for eval_data in evaluations:
                if "evaluation" in eval_data["protocol_evaluation"] and "scores" in eval_data["protocol_evaluation"]["evaluation"]:
                    scores = eval_data["protocol_evaluation"]["evaluation"]["scores"]
                    if "overall_transcendence" in scores:
                        transcendence_scores.append(scores["overall_transcendence"])
            
            avg_transcendence = np.mean(transcendence_scores) if transcendence_scores else 0.0
            
            return {
                "topic_id": topic_id,
                "topic_question": topic.question,
                "num_evaluations": len(evaluations),
                "avg_confidence": avg_confidence,
                "avg_response_time": avg_response_time,
                "avg_transcendence": avg_transcendence,
                "transcendence_scores": transcendence_scores,
                "evaluations": evaluations[:3]  # Keep first 3 for detailed analysis
            }
        else:
            return {
                "topic_id": topic_id,
                "topic_question": topic.question,
                "error": "No successful evaluations"
            }
    
    async def train_with_deepseek_guidance(self, num_epochs: int = 50):
        """Train the system with DeepSeek guidance."""
        logger.info(f"Starting DeepSeek-guided training for {num_epochs} epochs...")
        
        # Get topics for evaluation
        topic_ids = list(self.topic_manager.topics.keys())
        
        for epoch in range(1, num_epochs + 1):
            epoch_start_time = time.time()
            
            # Run DeepSeek evaluations on a subset of topics
            evaluation_topics = np.random.choice(topic_ids, size=min(5, len(topic_ids)), replace=False)
            
            epoch_evaluations = []
            for topic_id in evaluation_topics:
                try:
                    evaluation = await self.run_deepseek_evaluation(topic_id)
                    epoch_evaluations.append(evaluation)
                except Exception as e:
                    logger.warning(f"Error evaluating topic {topic_id}: {e}")
                    continue
            
            # Calculate epoch metrics
            if epoch_evaluations:
                avg_transcendence = np.mean([e.get("avg_transcendence", 0) for e in epoch_evaluations])
                avg_confidence = np.mean([e.get("avg_confidence", 0) for e in epoch_evaluations])
                avg_response_time = np.mean([e.get("avg_response_time", 0) for e in epoch_evaluations])
            else:
                avg_transcendence = 0.0
                avg_confidence = 0.0
                avg_response_time = 0.0
            
            # Train the neural networks
            train_metrics = await self.train_neural_networks(epoch, epoch_evaluations)
            
            # Update training history
            epoch_duration = time.time() - epoch_start_time
            
            self.training_history['epochs'].append(epoch)
            self.training_history['deepseek_evaluations'].append(len(epoch_evaluations))
            self.training_history['transcendence_scores'].append(avg_transcendence)
            self.training_history['philosophical_depth_scores'].append(avg_confidence)
            
            # Log progress
            logger.info(f"Epoch {epoch}/{num_epochs} completed in {epoch_duration:.2f}s")
            logger.info(f"DeepSeek - Avg Transcendence: {avg_transcendence:.3f}, "
                       f"Avg Confidence: {avg_confidence:.3f}, "
                       f"Avg Response Time: {avg_response_time:.2f}s")
            logger.info(f"Neural - Loss: {train_metrics.get('loss', 0):.4f}, "
                       f"Fidelity: {train_metrics.get('fidelity', 0):.4f}")
            
            # Save checkpoint
            if epoch % 10 == 0:
                await self.save_deepseek_checkpoint(epoch, {
                    'deepseek_transcendence': avg_transcendence,
                    'deepseek_confidence': avg_confidence,
                    'neural_metrics': train_metrics
                })
            
            # Brief pause between epochs
            await asyncio.sleep(1)
        
        logger.info("DeepSeek-guided training completed!")
    
    async def train_neural_networks(self, epoch: int, deepseek_evaluations: List[Dict]) -> Dict[str, float]:
        """Train neural networks with DeepSeek guidance."""
        self.encoder.train()
        self.decoder.train()
        
        epoch_losses = []
        epoch_fidelities = []
        
        # Get training topics
        topic_ids = list(self.topic_manager.topics.keys())
        np.random.shuffle(topic_ids)
        
        # Use DeepSeek evaluations to weight training
        deepseek_weights = {}
        for eval_data in deepseek_evaluations:
            topic_id = eval_data["topic_id"]
            transcendence = eval_data.get("avg_transcendence", 0.5)
            deepseek_weights[topic_id] = transcendence
        
        for topic_id in topic_ids[:20]:  # Train on subset
            concept_embedding = self.topic_manager.get_concept_embedding(topic_id)
            concept_embedding = concept_embedding.unsqueeze(0).to(self.device)
            
            # Forward pass
            protocol, fidelity, transcendence = self.encoder(concept_embedding)
            reconstructed, confidence = self.decoder(protocol)
            
            # Calculate loss with DeepSeek weighting
            base_loss = torch.nn.MSELoss()(reconstructed.squeeze(0), concept_embedding.squeeze(0).cpu())
            
            # Apply DeepSeek guidance weight
            deepseek_weight = deepseek_weights.get(topic_id, 0.5)
            weighted_loss = base_loss * (1.0 + deepseek_weight)
            
            # Backward pass
            self.encoder_optimizer.zero_grad()
            self.decoder_optimizer.zero_grad()
            weighted_loss.backward()
            
            # Gradient clipping
            torch.nn.utils.clip_grad_norm_(self.encoder.parameters(), max_norm=1.0)
            torch.nn.utils.clip_grad_norm_(self.decoder.parameters(), max_norm=1.0)
            
            self.encoder_optimizer.step()
            self.decoder_optimizer.step()
            
            # Collect metrics
            epoch_losses.append(base_loss.item())
            epoch_fidelities.append(fidelity.item())
        
        return {
            'loss': np.mean(epoch_losses),
            'fidelity': np.mean(epoch_fidelities),
            'best_fidelity': np.max(epoch_fidelities)
        }
    
    async def save_deepseek_checkpoint(self, epoch: int, metrics: Dict[str, Any]):
        """Save checkpoint with DeepSeek evaluation data."""
        checkpoint_dir = "checkpoints/deepseek_enhanced"
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        checkpoint = {
            'epoch': epoch,
            'encoder_state_dict': self.encoder.state_dict(),
            'decoder_state_dict': self.decoder.state_dict(),
            'encoder_optimizer_state_dict': self.encoder_optimizer.state_dict(),
            'decoder_optimizer_state_dict': self.decoder_optimizer.state_dict(),
            'deepseek_metrics': metrics,
            'training_history': self.training_history,
            'timestamp': datetime.now().isoformat()
        }
        
        checkpoint_path = os.path.join(checkpoint_dir, f"deepseek_epoch_{epoch}.pth")
        torch.save(checkpoint, checkpoint_path)
        logger.info(f"DeepSeek checkpoint saved: {checkpoint_path}")
        
        # Save DeepSeek evaluation history
        history_path = os.path.join(checkpoint_dir, f"deepseek_history_{epoch}.json")
        with open(history_path, 'w') as f:
            json.dump(self.training_history, f, indent=2)
    
    async def run_comprehensive_evaluation(self) -> Dict[str, Any]:
        """Run comprehensive evaluation using DeepSeek."""
        logger.info("Running comprehensive DeepSeek evaluation...")
        
        # Test on diverse topics
        topic_ids = list(self.topic_manager.topics.keys())
        test_topics = np.random.choice(topic_ids, size=10, replace=False)
        
        evaluation_results = {
            'test_topics': [],
            'deepseek_insights': [],
            'transcendence_evolution': [],
            'philosophical_depth_analysis': []
        }
        
        async with self.deepseek_integration:
            for topic_id in test_topics:
                topic = self.topic_manager.topics[topic_id]
                
                # Get insights from multiple agents
                agent_insights = []
                for agent_id, agent in self.deepseek_agents.items():
                    try:
                        insight = await agent.generate_enhanced_response(
                            topic=topic.question,
                            context={"depth": "transcendent"}
                        )
                        agent_insights.append(insight)
                    except Exception as e:
                        logger.warning(f"Error getting insight from {agent_id}: {e}")
                        continue
                
                evaluation_results['test_topics'].append(topic_id)
                evaluation_results['deepseek_insights'].append({
                    'topic_id': topic_id,
                    'question': topic.question,
                    'agent_insights': agent_insights[:3]  # Keep first 3
                })
        
        # Calculate final metrics
        all_insights = []
        for insight_data in evaluation_results['deepseek_insights']:
            for agent_insight in insight_data['agent_insights']:
                all_insights.append(agent_insight)
        
        if all_insights:
            avg_confidence = np.mean([insight['confidence'] for insight in all_insights])
            avg_response_time = np.mean([insight['response_time'] for insight in all_insights])
            
            logger.info(f"Comprehensive DeepSeek Evaluation Results:")
            logger.info(f"Average Confidence: {avg_confidence:.3f}")
            logger.info(f"Average Response Time: {avg_response_time:.2f}s")
            logger.info(f"Total Insights Generated: {len(all_insights)}")
        
        return evaluation_results

async def main():
    """Main function to run DeepSeek-enhanced training."""
    try:
        # Create trainer
        trainer = DeepSeekEnhancedTrainer()
        
        # Setup models
        await trainer.setup_models()
        
        # Run DeepSeek-guided training
        await trainer.train_with_deepseek_guidance(num_epochs=30)
        
        # Run comprehensive evaluation
        final_results = await trainer.run_comprehensive_evaluation()
        
        # Save final results
        with open('deepseek_final_results.json', 'w') as f:
            json.dump(final_results, f, indent=2, default=str)
        
        logger.info("DeepSeek-enhanced training pipeline completed successfully!")
        
    except Exception as e:
        logger.error(f"DeepSeek training failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
