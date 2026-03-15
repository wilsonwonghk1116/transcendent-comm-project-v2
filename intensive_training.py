"""
Intensive Training Script for Advanced Transcendent Communication System.
Optimized for RTX 3090 with larger models, mixed precision training, and advanced optimization.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.cuda.amp import autocast, GradScaler
import ray
import logging
import os
import time
import numpy as np
from typing import Dict, List, Tuple, Any
import json
from datetime import datetime
import psutil
import GPUtil

# Import our advanced models and components
from src.models.advanced_encoder import AdvancedTranscendentEncoder, AdvancedTranscendentDecoder
from src.environment.topic_manager import TopicManager
from src.utils.monitoring import SystemMonitor
from configs.hardware_config import HardwareConfig
from configs.training_config import TrainingConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('intensive_training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class IntensiveTrainer:
    """
    Advanced trainer with larger models, mixed precision, and comprehensive monitoring.
    """
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.hardware_config = HardwareConfig()
        self.training_config = TrainingConfig()
        
        # Mixed precision training
        self.scaler = GradScaler()
        
        # System monitoring
        self.monitor = SystemMonitor()
        
        # Training metrics
        self.training_history = {
            'epochs': [],
            'losses': [],
            'fidelities': [],
            'transcendence_scores': [],
            'gpu_utilization': [],
            'memory_usage': []
        }
        
        logger.info(f"Intensive Trainer initialized on device: {self.device}")
    
    def setup_models(self):
        """Initialize advanced models with larger architectures."""
        logger.info("Setting up advanced models...")
        
        # Advanced encoder with larger architecture
        self.encoder = AdvancedTranscendentEncoder(
            input_dim=self.training_config.embedding_dim,
            protocol_dim=2048,  # Increased from 1024
            num_layers=16,      # Increased from 12
            num_heads=16,       # Increased from 8
            ff_dim=8192,        # Increased from 4096
            dropout=0.1,
            device=str(self.device)
        ).to(self.device)
        
        # Advanced decoder with matching architecture
        self.decoder = AdvancedTranscendentDecoder(
            protocol_dim=2048,
            output_dim=self.training_config.embedding_dim,
            num_layers=16,
            num_heads=16,
            ff_dim=8192,
            dropout=0.1,
            device=str(self.device)
        ).to(self.device)
        
        # Topic manager
        self.topic_manager = TopicManager(
            num_topics=self.training_config.num_philosophical_topics,
            device=str(self.device)
        )
        
        # Advanced optimizers with different learning rates
        self.encoder_optimizer = optim.AdamW(
            self.encoder.parameters(),
            lr=1e-4,
            weight_decay=0.01,
            betas=(0.9, 0.999)
        )
        
        self.decoder_optimizer = optim.AdamW(
            self.decoder.parameters(),
            lr=1e-4,
            weight_decay=0.01,
            betas=(0.9, 0.999)
        )
        
        # Learning rate schedulers
        self.encoder_scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(
            self.encoder_optimizer, T_0=10, T_mult=2
        )
        
        self.decoder_scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(
            self.decoder_optimizer, T_0=10, T_mult=2
        )
        
        # Loss functions
        self.reconstruction_loss = nn.MSELoss()
        self.fidelity_loss = nn.BCELoss()
        self.transcendence_loss = nn.BCELoss()
        
        logger.info("Advanced models setup completed")
        logger.info(f"Encoder parameters: {sum(p.numel() for p in self.encoder.parameters()):,}")
        logger.info(f"Decoder parameters: {sum(p.numel() for p in self.decoder.parameters()):,}")
    
    def calculate_advanced_loss(
        self,
        original_embedding: torch.Tensor,
        reconstructed_embedding: torch.Tensor,
        fidelity_score: torch.Tensor,
        transcendence_score: torch.Tensor,
        confidence_score: torch.Tensor
    ) -> Dict[str, torch.Tensor]:
        """Calculate comprehensive loss with multiple objectives."""
        
        # Reconstruction loss (primary objective)
        recon_loss = self.reconstruction_loss(reconstructed_embedding, original_embedding)
        
        # Fidelity loss (encourage high fidelity)
        target_fidelity = torch.ones_like(fidelity_score) * 0.9  # Target 90% fidelity
        fidelity_loss = self.fidelity_loss(fidelity_score, target_fidelity)
        
        # Transcendence loss (encourage high transcendence)
        target_transcendence = torch.ones_like(transcendence_score) * 0.8  # Target 80% transcendence
        transcendence_loss = self.transcendence_loss(transcendence_score, target_transcendence)
        
        # Confidence loss (encourage high confidence)
        target_confidence = torch.ones_like(confidence_score) * 0.85  # Target 85% confidence
        confidence_loss = self.fidelity_loss(confidence_score, target_confidence)
        
        # Semantic distance loss (encourage semantic preservation)
        semantic_loss = torch.mean(torch.abs(
            torch.cosine_similarity(original_embedding, reconstructed_embedding, dim=1) - 1.0
        ))
        
        # Total loss with weighted combination
        total_loss = (
            0.4 * recon_loss +
            0.2 * fidelity_loss +
            0.2 * transcendence_loss +
            0.1 * confidence_loss +
            0.1 * semantic_loss
        )
        
        return {
            'total': total_loss,
            'reconstruction': recon_loss,
            'fidelity': fidelity_loss,
            'transcendence': transcendence_loss,
            'confidence': confidence_loss,
            'semantic': semantic_loss
        }
    
    def train_epoch(self, epoch: int) -> Dict[str, float]:
        """Train for one epoch with advanced techniques."""
        self.encoder.train()
        self.decoder.train()
        
        epoch_losses = []
        epoch_fidelities = []
        epoch_transcendence = []
        
        # Get random topics for this epoch
        topic_ids = list(self.topic_manager.topics.keys())
        np.random.shuffle(topic_ids)
        
        for i, topic_id in enumerate(topic_ids):
            # Get concept embedding
            concept_embedding = self.topic_manager.get_concept_embedding(topic_id)
            concept_embedding = concept_embedding.unsqueeze(0).to(self.device)
            
            # Forward pass with mixed precision
            with autocast():
                # Encode
                protocol, fidelity, transcendence = self.encoder(concept_embedding)
                
                # Decode
                reconstructed, confidence = self.decoder(protocol)
                
                # Calculate losses
                losses = self.calculate_advanced_loss(
                    concept_embedding, reconstructed, fidelity, transcendence, confidence
                )
            
            # Backward pass with gradient scaling
            self.encoder_optimizer.zero_grad()
            self.decoder_optimizer.zero_grad()
            
            self.scaler.scale(losses['total']).backward()
            
            # Gradient clipping
            self.scaler.unscale_(self.encoder_optimizer)
            self.scaler.unscale_(self.decoder_optimizer)
            torch.nn.utils.clip_grad_norm_(self.encoder.parameters(), max_norm=1.0)
            torch.nn.utils.clip_grad_norm_(self.decoder.parameters(), max_norm=1.0)
            
            # Update parameters
            self.scaler.step(self.encoder_optimizer)
            self.scaler.step(self.decoder_optimizer)
            self.scaler.update()
            
            # Update learning rates
            self.encoder_scheduler.step()
            self.decoder_scheduler.step()
            
            # Collect metrics
            epoch_losses.append(losses['total'].item())
            epoch_fidelities.append(fidelity.item())
            epoch_transcendence.append(transcendence.item())
            
            # Log progress
            if (i + 1) % 50 == 0:
                logger.info(f"Epoch {epoch}, Batch {i+1}/{len(topic_ids)}, "
                          f"Loss: {losses['total'].item():.4f}, "
                          f"Fidelity: {fidelity.item():.4f}, "
                          f"Transcendence: {transcendence.item():.4f}")
        
        return {
            'avg_loss': np.mean(epoch_losses),
            'avg_fidelity': np.mean(epoch_fidelities),
            'avg_transcendence': np.mean(epoch_transcendence),
            'best_fidelity': np.max(epoch_fidelities),
            'best_transcendence': np.max(epoch_transcendence)
        }
    
    def evaluate(self) -> Dict[str, float]:
        """Evaluate model performance."""
        self.encoder.eval()
        self.decoder.eval()
        
        eval_losses = []
        eval_fidelities = []
        eval_transcendence = []
        
        with torch.no_grad():
            for topic_id in list(self.topic_manager.topics.keys())[:20]:  # Evaluate on subset
                concept_embedding = self.topic_manager.get_concept_embedding(topic_id)
                concept_embedding = concept_embedding.unsqueeze(0).to(self.device)
                
                with autocast():
                    protocol, fidelity, transcendence = self.encoder(concept_embedding)
                    reconstructed, confidence = self.decoder(protocol)
                    
                    losses = self.calculate_advanced_loss(
                        concept_embedding, reconstructed, fidelity, transcendence, confidence
                    )
                
                eval_losses.append(losses['total'].item())
                eval_fidelities.append(fidelity.item())
                eval_transcendence.append(transcendence.item())
        
        return {
            'eval_loss': np.mean(eval_losses),
            'eval_fidelity': np.mean(eval_fidelities),
            'eval_transcendence': np.mean(eval_transcendence)
        }
    
    def save_checkpoint(self, epoch: int, metrics: Dict[str, float]):
        """Save comprehensive checkpoint."""
        checkpoint_dir = "checkpoints/intensive"
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        checkpoint = {
            'epoch': epoch,
            'encoder_state_dict': self.encoder.state_dict(),
            'decoder_state_dict': self.decoder.state_dict(),
            'encoder_optimizer_state_dict': self.encoder_optimizer.state_dict(),
            'decoder_optimizer_state_dict': self.decoder_optimizer.state_dict(),
            'encoder_scheduler_state_dict': self.encoder_scheduler.state_dict(),
            'decoder_scheduler_state_dict': self.decoder_scheduler.state_dict(),
            'scaler_state_dict': self.scaler.state_dict(),
            'metrics': metrics,
            'training_history': self.training_history,
            'timestamp': datetime.now().isoformat()
        }
        
        checkpoint_path = os.path.join(checkpoint_dir, f"intensive_epoch_{epoch}.pth")
        torch.save(checkpoint, checkpoint_path)
        logger.info(f"Checkpoint saved: {checkpoint_path}")
        
        # Save final model
        if epoch % 10 == 0:
            final_path = os.path.join(checkpoint_dir, f"final_intensive_epoch_{epoch}.pth")
            torch.save(checkpoint, final_path)
    
    def train(self, num_epochs: int = 200):
        """Main training loop."""
        logger.info(f"🚀 Starting intensive training for {num_epochs} epochs...")
        logger.info(f"Model size: Encoder {sum(p.numel() for p in self.encoder.parameters()):,} params, "
                   f"Decoder {sum(p.numel() for p in self.decoder.parameters()):,} params")
        
        best_fidelity = 0.0
        best_transcendence = 0.0
        
        for epoch in range(1, num_epochs + 1):
            start_time = time.time()
            
            # Train epoch
            train_metrics = self.train_epoch(epoch)
            
            # Evaluate
            eval_metrics = self.evaluate()
            
            # System monitoring
            gpu_stats = self.monitor.get_gpu_stats()
            cpu_stats = self.monitor.get_cpu_stats()
            
            # Update training history
            self.training_history['epochs'].append(epoch)
            self.training_history['losses'].append(train_metrics['avg_loss'])
            self.training_history['fidelities'].append(train_metrics['avg_fidelity'])
            self.training_history['transcendence_scores'].append(train_metrics['avg_transcendence'])
            self.training_history['gpu_utilization'].append(gpu_stats.get('utilization', 0))
            self.training_history['memory_usage'].append(gpu_stats.get('memory_used', 0))
            
            epoch_duration = time.time() - start_time
            
            # Log comprehensive metrics
            logger.info(f"Epoch {epoch}/{num_epochs} completed in {epoch_duration:.2f}s")
            logger.info(f"Train - Loss: {train_metrics['avg_loss']:.4f}, "
                       f"Fidelity: {train_metrics['avg_fidelity']:.4f}, "
                       f"Transcendence: {train_metrics['avg_transcendence']:.4f}")
            logger.info(f"Eval  - Loss: {eval_metrics['eval_loss']:.4f}, "
                       f"Fidelity: {eval_metrics['eval_fidelity']:.4f}, "
                       f"Transcendence: {eval_metrics['eval_transcendence']:.4f}")
            logger.info(f"GPU - Utilization: {gpu_stats.get('utilization', 0):.1f}%, "
                       f"Memory: {gpu_stats.get('memory_used', 0):.1f}GB/{gpu_stats.get('memory_total', 0):.1f}GB")
            
            # Save checkpoint
            if epoch % 5 == 0 or train_metrics['avg_fidelity'] > best_fidelity:
                self.save_checkpoint(epoch, {**train_metrics, **eval_metrics})
                best_fidelity = max(best_fidelity, train_metrics['avg_fidelity'])
                best_transcendence = max(best_transcendence, train_metrics['avg_transcendence'])
            
            # Save training history
            if epoch % 10 == 0:
                history_path = "checkpoints/intensive/training_history.json"
                with open(history_path, 'w') as f:
                    json.dump(self.training_history, f, indent=2)
        
        logger.info("🎉 Intensive training completed!")
        logger.info(f"Best Fidelity: {best_fidelity:.4f}")
        logger.info(f"Best Transcendence: {best_transcendence:.4f}")

def main():
    """Main function to run intensive training."""
    # Initialize Ray
    if not ray.is_initialized():
        ray.init(num_cpus=os.cpu_count(), num_gpus=torch.cuda.device_count(), ignore_reinit_error=True)
        logger.info("Ray initialized for intensive training")
    
    # Create trainer
    trainer = IntensiveTrainer()
    
    # Setup models
    trainer.setup_models()
    
    # Start training
    trainer.train(num_epochs=200)
    
    # Shutdown Ray
    ray.shutdown()
    logger.info("Ray shut down")

if __name__ == "__main__":
    main()
