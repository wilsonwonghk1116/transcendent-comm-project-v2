"""
Training configuration for the Transcendent Communication System.
"""

from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class TrainingConfig:
    """Training configuration class."""
    
    def __init__(self):
        # Model Architecture
        self.embedding_dim = 512
        self.protocol_dim = 1024
        self.num_layers = 8
        self.num_heads = 8
        self.ff_dim = 2048
        self.dropout_rate = 0.1
        
        # Training Parameters
        self.learning_rate = 1e-4
        self.weight_decay = 0.01
        self.beta1 = 0.9
        self.beta2 = 0.999
        self.eps = 1e-8
        
        # Training Schedule
        self.num_epochs = 200
        self.warmup_steps = 1000
        self.max_steps = 100000
        self.eval_steps = 500
        self.save_steps = 1000
        
        # Multi-Agent Parameters
        self.num_agents = 10
        self.num_philosophical_topics = 100
        self.debate_rounds_per_session = 10
        self.sessions_per_curriculum = 50
        
        # Protocol Evolution
        self.protocol_mutation_rate = 0.1
        self.protocol_crossover_rate = 0.8
        self.population_size = 50
        self.elite_size = 10
        
        # Evaluation Metrics
        self.transcendence_threshold = 0.8
        self.fidelity_threshold = 0.9
        self.efficiency_threshold = 0.85
        
        # Curriculum Learning
        self.curriculum_difficulty_start = 0.2
        self.curriculum_difficulty_end = 1.0
        self.curriculum_progression_steps = 10
        
        # MADDPG Parameters
        self.maddpg_lr_actor = 1e-4
        self.maddpg_lr_critic = 1e-3
        self.maddpg_tau = 0.01
        self.maddpg_gamma = 0.99
        self.maddpg_buffer_size = 100000
        self.maddpg_batch_size = 256
        
        # Genetic Algorithm Parameters
        self.ga_population_size = 100
        self.ga_mutation_rate = 0.15
        self.ga_crossover_rate = 0.7
        self.ga_elite_ratio = 0.1
        self.ga_generations = 100
        
        # Monitoring
        self.log_interval = 10
        self.checkpoint_interval = 100
        self.evaluation_interval = 50
        
        # Advanced Features
        self.enable_quantum_attention = True
        self.enable_protocol_evolution = True
        self.enable_curriculum_learning = True
        self.enable_multi_agent_debates = True
        
        # Safety and Ethics
        self.content_filtering = True
        self.ethical_constraints = True
        self.bias_detection = True
        
        logger.info("Training configuration initialized")
    
    def get_model_config(self) -> Dict[str, Any]:
        """Get model configuration."""
        return {
            'embedding_dim': self.embedding_dim,
            'protocol_dim': self.protocol_dim,
            'num_layers': self.num_layers,
            'num_heads': self.num_heads,
            'ff_dim': self.ff_dim,
            'dropout_rate': self.dropout_rate
        }
    
    def get_optimizer_config(self) -> Dict[str, Any]:
        """Get optimizer configuration."""
        return {
            'learning_rate': self.learning_rate,
            'weight_decay': self.weight_decay,
            'beta1': self.beta1,
            'beta2': self.beta2,
            'eps': self.eps
        }
    
    def get_training_schedule(self) -> Dict[str, Any]:
        """Get training schedule configuration."""
        return {
            'num_epochs': self.num_epochs,
            'warmup_steps': self.warmup_steps,
            'max_steps': self.max_steps,
            'eval_steps': self.eval_steps,
            'save_steps': self.save_steps
        }
