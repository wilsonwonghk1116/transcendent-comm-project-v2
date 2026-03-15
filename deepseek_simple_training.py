"""
Simplified DeepSeek-Enhanced Training Script.
Uses the working simple models with DeepSeek integration for philosophical reasoning.
"""

import torch
import asyncio
import logging
import os
import time
import json
import numpy as np
from typing import Dict, List, Tuple, Any
from datetime import datetime

# Import our working components
from src.integrations.deepseek_integration import DeepSeekIntegration, DeepSeekEnhancedAgent
from src.environment.topic_manager import TopicManager
from src.models.transcendent_encoder import TranscendentEncoder
from src.models.transcendent_decoder import TranscendentDecoder
from src.utils.monitoring import SystemMonitor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('deepseek_simple_training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SimpleDeepSeekTrainer:
    """
    Simplified trainer that integrates DeepSeek with working neural models.
    """
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Initialize DeepSeek integration
        self.deepseek_integration = DeepSeekIntegration()
        
        # Initialize system monitoring
        self.monitor = SystemMonitor()
        
        # Training metrics
        self.training_history = {
            'epochs': [],
            'deepseek_evaluations': [],
            'transcendence_scores': [],
            'neural_losses': []
        }
        
        logger.info("Simple DeepSeek Enhanced Trainer initialized")
    
    async def setup_models(self):
        """Initialize working models and DeepSeek-enhanced agents."""
        logger.info("Setting up simplified models with DeepSeek integration...")
        
        # Initialize topic manager
        self.topic_manager = TopicManager(device=str(self.device))
        
        # Initialize working neural models (the ones that work)
        self.encoder = TranscendentEncoder(
            input_dim=512,
            protocol_dim=1024,
            hidden_dim=256,
            num_layers=6,
            num_heads=8,
            dropout=0.1,
            max_protocol_dim=1024,
            device=str(self.device)
        ).to(self.device)
        
        self.decoder = TranscendentDecoder(
            protocol_dim=1024,
            output_dim=512,
            hidden_dim=256,
            num_layers=6,
            num_heads=8,
            dropout=0.1,
            device=str(self.device)
        ).to(self.device)
        
        # Initialize DeepSeek-enhanced agents
        personalities = ["analytical", "transcendental", "mystical"]  # Start with 3 for simplicity
        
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
        self.encoder_optimizer = torch.optim.Adam(
            self.encoder.parameters(),
            lr=1e-4
        )
        
        self.decoder_optimizer = torch.optim.Adam(
            self.decoder.parameters(),
            lr=1e-4
        )
        
        logger.info(f"Simplified models setup completed with {len(self.deepseek_agents)} DeepSeek-enhanced agents")
    
    async def run_deepseek_philosophical_analysis(self, topic_id: str) -> Dict[str, Any]:
        """Run DeepSeek philosophical analysis on a topic."""
        topic = self.topic_manager.topics[topic_id]
        
        # Get philosophical insights from DeepSeek agents
        insights = []
        async with self.deepseek_integration:
            for agent_id, agent in self.deepseek_agents.items():
                try:
                    insight = await agent.generate_enhanced_response(
                        topic=topic.question,
                        context={"depth": "deep"}
                    )
                    insights.append({
                        "agent_id": agent_id,
                        "insight": insight
                    })
                except Exception as e:
                    logger.warning(f"Error getting insight from {agent_id}: {e}")
                    continue
        
        # Calculate aggregate metrics
        if insights:
            avg_confidence = np.mean([i["insight"]["confidence"] for i in insights])
            avg_response_time = np.mean([i["insight"]["response_time"] for i in insights])
            
            return {
                "topic_id": topic_id,
                "topic_question": topic.question,
                "num_insights": len(insights),
                "avg_confidence": avg_confidence,
                "avg_response_time": avg_response_time,
                "insights": insights
            }
        else:
            return {
                "topic_id": topic_id,
                "topic_question": topic.question,
                "error": "No successful insights"
            }
    
    async def train_neural_networks(self, epoch: int, deepseek_analysis: List[Dict]) -> Dict[str, float]:
        """Train neural networks with DeepSeek philosophical guidance."""
        self.encoder.train()
        self.decoder.train()
        
        epoch_losses = []
        epoch_fidelities = []
        
        # Get training topics
        topic_ids = list(self.topic_manager.topics.keys())
        np.random.shuffle(topic_ids)
        
        # Use DeepSeek analysis to weight training
        deepseek_weights = {}
        for analysis in deepseek_analysis:
            topic_id = analysis["topic_id"]
            confidence = analysis.get("avg_confidence", 0.5)
            deepseek_weights[topic_id] = confidence
        
        for topic_id in topic_ids[:10]:  # Train on subset
            concept_embedding = self.topic_manager.get_concept_embedding(topic_id)
            concept_embedding = concept_embedding.unsqueeze(0).to(self.device)
            
            # Forward pass - encoder expects dictionary input
            encoder_input = {"concept_embedding": concept_embedding}
            encoder_output = self.encoder(encoder_input)
            protocol = encoder_output["protocol"]
            
            # Decoder expects tensor input
            decoder_output = self.decoder(protocol)
            reconstructed = decoder_output["reconstructed"]
            
            # Calculate loss with DeepSeek weighting
            base_loss = torch.nn.MSELoss()(reconstructed.squeeze(0), concept_embedding.squeeze(0).cpu())
            
            # Apply DeepSeek guidance weight
            deepseek_weight = deepseek_weights.get(topic_id, 0.5)
            weighted_loss = base_loss * (1.0 + deepseek_weight * 0.1)  # Small weight influence
            
            # Backward pass
            self.encoder_optimizer.zero_grad()
            self.decoder_optimizer.zero_grad()
            weighted_loss.backward()
            
            self.encoder_optimizer.step()
            self.decoder_optimizer.step()
            
            # Collect metrics
            epoch_losses.append(base_loss.item())
            
            # Calculate fidelity
            with torch.no_grad():
                fidelity = torch.cosine_similarity(
                    reconstructed.squeeze(0), 
                    concept_embedding.squeeze(0).cpu(), 
                    dim=0
                ).item()
                epoch_fidelities.append(fidelity)
        
        return {
            'loss': np.mean(epoch_losses),
            'fidelity': np.mean(epoch_fidelities),
            'best_fidelity': np.max(epoch_fidelities)
        }
    
    async def train_with_deepseek_guidance(self, num_epochs: int = 20):
        """Train the system with DeepSeek philosophical guidance."""
        logger.info(f"Starting simplified DeepSeek-guided training for {num_epochs} epochs...")
        
        # Get topics for evaluation
        topic_ids = list(self.topic_manager.topics.keys())
        
        for epoch in range(1, num_epochs + 1):
            epoch_start_time = time.time()
            
            # Run DeepSeek analysis on a subset of topics
            analysis_topics = np.random.choice(topic_ids, size=min(3, len(topic_ids)), replace=False)
            
            epoch_analyses = []
            for topic_id in analysis_topics:
                try:
                    analysis = await self.run_deepseek_philosophical_analysis(topic_id)
                    epoch_analyses.append(analysis)
                except Exception as e:
                    logger.warning(f"Error analyzing topic {topic_id}: {e}")
                    continue
            
            # Calculate epoch metrics
            if epoch_analyses:
                avg_confidence = np.mean([a.get("avg_confidence", 0) for a in epoch_analyses])
                avg_response_time = np.mean([a.get("avg_response_time", 0) for a in epoch_analyses])
            else:
                avg_confidence = 0.0
                avg_response_time = 0.0
            
            # Train the neural networks
            train_metrics = await self.train_neural_networks(epoch, epoch_analyses)
            
            # Update training history
            epoch_duration = time.time() - epoch_start_time
            
            self.training_history['epochs'].append(epoch)
            self.training_history['deepseek_evaluations'].append(len(epoch_analyses))
            self.training_history['neural_losses'].append(train_metrics['loss'])
            
            # Log progress
            logger.info(f"Epoch {epoch}/{num_epochs} completed in {epoch_duration:.2f}s")
            logger.info(f"DeepSeek - Avg Confidence: {avg_confidence:.3f}, "
                       f"Avg Response Time: {avg_response_time:.2f}s")
            logger.info(f"Neural - Loss: {train_metrics['loss']:.4f}, "
                       f"Fidelity: {train_metrics['fidelity']:.4f}")
            
            # Save checkpoint
            if epoch % 5 == 0:
                await self.save_simple_checkpoint(epoch, {
                    'deepseek_confidence': avg_confidence,
                    'neural_metrics': train_metrics
                })
            
            # Brief pause between epochs
            await asyncio.sleep(1)
        
        logger.info("Simplified DeepSeek-guided training completed!")
    
    async def save_simple_checkpoint(self, epoch: int, metrics: Dict[str, Any]):
        """Save checkpoint with DeepSeek analysis data."""
        checkpoint_dir = "checkpoints/deepseek_simple"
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
        
        checkpoint_path = os.path.join(checkpoint_dir, f"simple_deepseek_epoch_{epoch}.pth")
        torch.save(checkpoint, checkpoint_path)
        logger.info(f"Simple DeepSeek checkpoint saved: {checkpoint_path}")
        
        # Save DeepSeek analysis history
        history_path = os.path.join(checkpoint_dir, f"deepseek_analysis_history_{epoch}.json")
        with open(history_path, 'w') as f:
            json.dump(self.training_history, f, indent=2)
    
    async def run_final_evaluation(self) -> Dict[str, Any]:
        """Run final evaluation with DeepSeek analysis."""
        logger.info("Running final DeepSeek philosophical evaluation...")
        
        # Test on diverse topics
        topic_ids = list(self.topic_manager.topics.keys())
        test_topics = np.random.choice(topic_ids, size=5, replace=False)
        
        evaluation_results = {
            'test_topics': [],
            'deepseek_philosophical_insights': [],
            'neural_performance': []
        }
        
        async with self.deepseek_integration:
            for topic_id in test_topics:
                topic = self.topic_manager.topics[topic_id]
                
                # Get philosophical insights
                analysis = await self.run_deepseek_philosophical_analysis(topic_id)
                
                # Test neural network performance
                concept_embedding = self.topic_manager.get_concept_embedding(topic_id)
                concept_embedding = concept_embedding.unsqueeze(0).to(self.device)
                
                with torch.no_grad():
                    encoder_input = {"concept_embedding": concept_embedding}
                    encoder_output = self.encoder(encoder_input)
                    protocol = encoder_output["protocol"]
                    
                    decoder_output = self.decoder(protocol)
                    reconstructed = decoder_output["reconstructed"]
                    
                    fidelity = torch.cosine_similarity(
                        reconstructed.squeeze(0), 
                        concept_embedding.squeeze(0).cpu(), 
                        dim=0
                    ).item()
                
                evaluation_results['test_topics'].append(topic_id)
                evaluation_results['deepseek_philosophical_insights'].append(analysis)
                evaluation_results['neural_performance'].append({
                    'topic_id': topic_id,
                    'fidelity': fidelity
                })
        
        # Calculate final metrics
        neural_fidelities = [p['fidelity'] for p in evaluation_results['neural_performance']]
        avg_fidelity = np.mean(neural_fidelities)
        
        logger.info(f"Final Evaluation Results:")
        logger.info(f"Average Neural Fidelity: {avg_fidelity:.4f}")
        logger.info(f"DeepSeek Analyses: {len(evaluation_results['deepseek_philosophical_insights'])}")
        
        return evaluation_results

async def main():
    """Main function to run simplified DeepSeek-enhanced training."""
    try:
        # Create trainer
        trainer = SimpleDeepSeekTrainer()
        
        # Setup models
        await trainer.setup_models()
        
        # Run DeepSeek-guided training
        await trainer.train_with_deepseek_guidance(num_epochs=20)
        
        # Run final evaluation
        final_results = await trainer.run_final_evaluation()
        
        # Save final results
        with open('deepseek_simple_final_results.json', 'w') as f:
            json.dump(final_results, f, indent=2, default=str)
        
        logger.info("Simplified DeepSeek-enhanced training pipeline completed successfully!")
        
    except Exception as e:
        logger.error(f"DeepSeek simple training failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
