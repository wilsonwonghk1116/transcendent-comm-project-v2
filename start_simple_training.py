#!/usr/bin/env python3
"""
Simplified training script for transcendent communication evolution.
This version focuses on core functionality and gradually builds up complexity.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

import torch
import torch.nn as nn
import torch.optim as optim
import ray
import numpy as np
import logging
import time
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleTranscendentEncoder(nn.Module):
    """Simplified transcendent encoder for initial training."""
    
    def __init__(self, input_dim=512, protocol_dim=32, device="cuda:0"):
        super().__init__()
        self.device = torch.device(device)
        self.protocol_dim = protocol_dim
        
        # Simple encoder network
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(128, protocol_dim),
            nn.Tanh()
        ).to(self.device)
        
        # Protocol evolution parameters
        self.protocol_weights = nn.Parameter(torch.randn(protocol_dim, device=self.device))
        
    def forward(self, concept_embedding):
        """Encode philosophical concept to protocol."""
        # Encode concept
        encoded = self.encoder(concept_embedding)
        
        # Apply protocol weights
        protocol = encoded * self.protocol_weights.unsqueeze(0)
        
        # Normalize
        protocol = torch.nn.functional.normalize(protocol, dim=-1)
        
        return protocol

class SimpleTranscendentDecoder(nn.Module):
    """Simplified transcendent decoder for initial training."""
    
    def __init__(self, protocol_dim=32, output_dim=512, device="cuda:0"):
        super().__init__()
        self.device = torch.device(device)
        
        # Simple decoder network
        self.decoder = nn.Sequential(
            nn.Linear(protocol_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(128, 256),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(256, output_dim),
            nn.Tanh()
        ).to(self.device)
        
    def forward(self, protocol):
        """Decode protocol back to philosophical concept."""
        return self.decoder(protocol)

class SimpleDebateSimulator:
    """Simplified debate simulator for training."""
    
    def __init__(self, topic_manager, device="cuda:0"):
        self.topic_manager = topic_manager
        self.device = torch.device(device)
        
    def simulate_debate(self, encoder, decoder, num_rounds=5):
        """Simulate a philosophical debate."""
        # Select a random topic
        topic = self.topic_manager.get_random_topic()
        
        # Get concept embedding
        concept_embedding = topic.concept_embedding.unsqueeze(0)
        
        debate_scores = []
        
        for round_num in range(num_rounds):
            # Encode concept to protocol
            protocol = encoder(concept_embedding)
            
            # Add some noise to simulate transmission
            noise = torch.randn_like(protocol) * 0.01
            received_protocol = protocol + noise
            
            # Decode back to concept
            reconstructed = decoder(received_protocol)
            
            # Calculate fidelity score
            fidelity = torch.cosine_similarity(
                concept_embedding.flatten(1), 
                reconstructed.flatten(1), 
                dim=1
            ).item()
            
            # Calculate transcendence score (based on topic difficulty)
            transcendence = topic.transcendence_potential * fidelity
            
            # Overall score
            score = (fidelity + transcendence) / 2.0
            debate_scores.append(score)
            
        return {
            "topic_id": topic.id,
            "topic_question": topic.question,
            "avg_score": np.mean(debate_scores),
            "fidelity": np.mean([s for s in debate_scores]),
            "transcendence": topic.transcendence_potential
        }

def train_transcendent_system():
    """Main training function."""
    logger.info("🚀 Starting Simplified Transcendent Communication Training...")
    
    # Setup device
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    logger.info(f"Using device: {device}")
    
    # Initialize components
    from environment.topic_manager import TopicManager
    topic_manager = TopicManager(device=device)
    
    # Create models
    encoder = SimpleTranscendentEncoder(device=device)
    decoder = SimpleTranscendentDecoder(device=device)
    
    # Create simulator
    simulator = SimpleDebateSimulator(topic_manager, device=device)
    
    # Optimizers
    encoder_optimizer = optim.AdamW(encoder.parameters(), lr=0.001, weight_decay=1e-5)
    decoder_optimizer = optim.AdamW(decoder.parameters(), lr=0.001, weight_decay=1e-5)
    
    # Training parameters
    num_epochs = 100
    debates_per_epoch = 10
    
    logger.info(f"Training for {num_epochs} epochs with {debates_per_epoch} debates per epoch")
    
    # Training loop
    best_score = 0.0
    training_history = []
    
    for epoch in range(num_epochs):
        epoch_start_time = time.time()
        epoch_scores = []
        
        # Run debates
        for debate_num in range(debates_per_epoch):
            # Simulate debate
            debate_result = simulator.simulate_debate(encoder, decoder)
            epoch_scores.append(debate_result["avg_score"])
            
            # Training step (simplified)
            topic = topic_manager.get_topic(debate_result["topic_id"])
            concept_embedding = topic.concept_embedding.unsqueeze(0)
            
            # Forward pass
            protocol = encoder(concept_embedding)
            reconstructed = decoder(protocol)
            
            # Loss calculation
            reconstruction_loss = nn.MSELoss()(reconstructed, concept_embedding)
            
            # Transcendence loss (encourage protocol evolution)
            transcendence_loss = -torch.norm(protocol).mean() * topic.transcendence_potential
            
            total_loss = reconstruction_loss + transcendence_loss * 0.1
            
            # Backward pass
            encoder_optimizer.zero_grad()
            decoder_optimizer.zero_grad()
            total_loss.backward()
            
            # Gradient clipping
            torch.nn.utils.clip_grad_norm_(encoder.parameters(), max_norm=1.0)
            torch.nn.utils.clip_grad_norm_(decoder.parameters(), max_norm=1.0)
            
            encoder_optimizer.step()
            decoder_optimizer.step()
        
        # Calculate epoch metrics
        avg_score = np.mean(epoch_scores)
        epoch_duration = time.time() - epoch_start_time
        
        # Update best score
        if avg_score > best_score:
            best_score = avg_score
        
        # Store history
        training_history.append({
            "epoch": epoch + 1,
            "avg_score": avg_score,
            "best_score": best_score,
            "duration": epoch_duration,
            "topics_used": debates_per_epoch
        })
        
        # Log progress
        logger.info(
            f"Epoch {epoch+1}/{num_epochs}: "
            f"Avg Score: {avg_score:.4f}, "
            f"Best Score: {best_score:.4f}, "
            f"Duration: {epoch_duration:.2f}s"
        )
        
        # Save checkpoint every 20 epochs
        if (epoch + 1) % 20 == 0:
            checkpoint_path = f"checkpoints/epoch_{epoch+1}.pth"
            os.makedirs("checkpoints", exist_ok=True)
            
            torch.save({
                "encoder_state_dict": encoder.state_dict(),
                "decoder_state_dict": decoder.state_dict(),
                "encoder_optimizer_state_dict": encoder_optimizer.state_dict(),
                "decoder_optimizer_state_dict": decoder_optimizer.state_dict(),
                "epoch": epoch + 1,
                "best_score": best_score,
                "training_history": training_history
            }, checkpoint_path)
            
            logger.info(f"Checkpoint saved: {checkpoint_path}")
    
    # Final results
    logger.info("\n" + "="*60)
    logger.info("🎉 TRAINING COMPLETED!")
    logger.info("="*60)
    logger.info(f"Final Best Score: {best_score:.4f}")
    logger.info(f"Total Epochs: {num_epochs}")
    logger.info(f"Total Debates: {num_epochs * debates_per_epoch}")
    
    # Save final model
    final_checkpoint_path = "checkpoints/final_model.pth"
    torch.save({
        "encoder_state_dict": encoder.state_dict(),
        "decoder_state_dict": decoder.state_dict(),
        "encoder_optimizer_state_dict": encoder_optimizer.state_dict(),
        "decoder_optimizer_state_dict": decoder_optimizer.state_dict(),
        "epoch": num_epochs,
        "best_score": best_score,
        "training_history": training_history
    }, final_checkpoint_path)
    
    logger.info(f"Final model saved: {final_checkpoint_path}")
    
    # Test final model
    logger.info("\n🧪 Testing Final Model...")
    test_results = []
    for _ in range(5):
        result = simulator.simulate_debate(encoder, decoder)
        test_results.append(result)
        logger.info(f"Topic {result['topic_id']}: Score {result['avg_score']:.4f} "
                   f"(Fidelity: {result['fidelity']:.4f}, "
                   f"Transcendence: {result['transcendence']:.4f})")
    
    avg_test_score = np.mean([r["avg_score"] for r in test_results])
    logger.info(f"\nFinal Test Average Score: {avg_test_score:.4f}")
    
    return training_history, best_score

def main():
    """Main function."""
    try:
        # Create output directories
        os.makedirs("outputs", exist_ok=True)
        os.makedirs("checkpoints", exist_ok=True)
        os.makedirs("logs", exist_ok=True)
        
        # Start training
        training_history, best_score = train_transcendent_system()
        
        logger.info("\n🎯 Training Summary:")
        logger.info(f"✅ Best Score Achieved: {best_score:.4f}")
        logger.info(f"✅ Training History: {len(training_history)} epochs")
        logger.info(f"✅ Models Saved: checkpoints/ directory")
        
        logger.info("\n🚀 Next Steps:")
        logger.info("1. Review training history in checkpoints/")
        logger.info("2. Analyze model performance")
        logger.info("3. Scale up to full system when ready")
        
        return True
        
    except KeyboardInterrupt:
        logger.info("\n⏹️ Training interrupted by user")
        return False
    except Exception as e:
        logger.error(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
