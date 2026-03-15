#!/usr/bin/env python3
"""
Main Training Script for Transcendent Communication Evolution
Orchestrates the complete training pipeline with all components.
"""

import os
import sys
import torch
import ray
import logging
import argparse
import time
from typing import Dict, Any, Optional
import json
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from environment.transcendent_debate_env import TranscendentDebateEnvironment
from environment.topic_manager import TopicManager
from training.maddpg_transcendent import MADDPGTrainer, TrainingConfig
from evolution.protocol_genetics import ProtocolGeneticAlgorithm, EvolutionConfig
from training.curriculum_trainer import CurriculumTrainer, CurriculumConfig
from utils.monitoring import RealTimeMonitor, MetricType
from models.transcendent_encoder import TranscendentEncoder
from models.transcendent_decoder import TranscendentDecoder

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TranscendentTrainingOrchestrator:
    """
    Main orchestrator for transcendent communication evolution training.
    Coordinates all components and manages the training pipeline.
    """
    
    def __init__(
        self,
        config_path: str = "configs/training_config.yaml",
        output_dir: str = "outputs",
        enable_monitoring: bool = True,
        enable_visualization: bool = True
    ):
        self.config_path = config_path
        self.output_dir = output_dir
        self.enable_monitoring = enable_monitoring
        self.enable_visualization = enable_visualization
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, "checkpoints"), exist_ok=True)
        os.makedirs(os.path.join(output_dir, "logs"), exist_ok=True)
        os.makedirs(os.path.join(output_dir, "visualizations"), exist_ok=True)
        
        # Initialize components
        self.device = self._setup_device()
        self.config = self._load_config()
        
        # Core components
        self.topic_manager: Optional[TopicManager] = None
        self.debate_environment: Optional[TranscendentDebateEnvironment] = None
        self.maddpg_trainer: Optional[MADDPGTrainer] = None
        self.genetic_algorithm: Optional[ProtocolGeneticAlgorithm] = None
        self.curriculum_trainer: Optional[CurriculumTrainer] = None
        self.monitor: Optional[RealTimeMonitor] = None
        
        # Training state
        self.training_start_time = None
        self.training_results = []
        
        logger.info("TranscendentTrainingOrchestrator initialized")
    
    def _setup_device(self) -> torch.device:
        """Setup and verify device configuration."""
        if torch.cuda.is_available():
            device = torch.device("cuda:0")
            logger.info(f"Using GPU: {torch.cuda.get_device_name(0)}")
            logger.info(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        else:
            device = torch.device("cpu")
            logger.info("Using CPU")
        
        return device
    
    def _load_config(self) -> Dict[str, Any]:
        """Load training configuration."""
        try:
            import yaml
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Loaded configuration from {self.config_path}")
            return config
        except Exception as e:
            logger.warning(f"Failed to load config file {self.config_path}: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "training": {
                "num_agents": 10,
                "protocol_dimensions": 32,
                "max_debate_rounds": 20,
                "learning_rate": 1e-3,
                "num_epochs": 1000,
                "batch_size": 256,
                "device": str(self.device)
            },
            "evolution": {
                "population_size": 200,
                "max_generations": 1000,
                "mutation_rate": 0.1,
                "crossover_rate": 0.8
            },
            "curriculum": {
                "topics_per_epoch": 10,
                "max_stage_duration": 100,
                "performance_threshold": 0.8
            },
            "monitoring": {
                "log_interval": 10,
                "enable_wandb": False,
                "enable_tensorboard": True
            }
        }
    
    def initialize_components(self) -> None:
        """Initialize all training components."""
        logger.info("Initializing training components...")
        
        # Initialize Ray cluster
        self._initialize_ray()
        
        # Initialize topic manager
        self.topic_manager = TopicManager(device=str(self.device))
        logger.info(f"Initialized TopicManager with {len(self.topic_manager.topics)} topics")
        
        # Initialize debate environment
        self.debate_environment = TranscendentDebateEnvironment(
            num_agents=self.config["training"]["num_agents"],
            max_debate_rounds=self.config["training"]["max_debate_rounds"],
            protocol_dimensions=self.config["training"]["protocol_dimensions"],
            device=str(self.device)
        )
        logger.info("Initialized TranscendentDebateEnvironment")
        
        # Initialize monitoring
        if self.enable_monitoring:
            self.monitor = RealTimeMonitor(
                log_interval=self.config["monitoring"]["log_interval"],
                enable_wandb=self.config["monitoring"]["enable_wandb"],
                enable_tensorboard=self.config["monitoring"]["enable_tensorboard"],
                log_dir=os.path.join(self.output_dir, "logs")
            )
            self.monitor.start_monitoring()
            logger.info("Initialized RealTimeMonitor")
        
        # Initialize MADDPG trainer
        maddpg_config = TrainingConfig(
            num_agents=self.config["training"]["num_agents"],
            protocol_dimensions=self.config["training"]["protocol_dimensions"],
            learning_rate=self.config["training"]["learning_rate"],
            num_epochs=self.config["training"]["num_epochs"],
            batch_size=self.config["training"]["batch_size"],
            device=str(self.device)
        )
        
        self.maddpg_trainer = MADDPGTrainer(
            config=maddpg_config,
            debate_environment=self.debate_environment,
            topic_manager=self.topic_manager
        )
        logger.info("Initialized MADDPGTrainer")
        
        # Initialize genetic algorithm
        evolution_config = EvolutionConfig(
            population_size=self.config["evolution"]["population_size"],
            max_generations=self.config["evolution"]["max_generations"],
            mutation_rate=self.config["evolution"]["mutation_rate"],
            crossover_rate=self.config["evolution"]["crossover_rate"],
            protocol_dimensions=self.config["training"]["protocol_dimensions"],
            device=str(self.device)
        )
        
        self.genetic_algorithm = ProtocolGeneticAlgorithm(evolution_config)
        logger.info("Initialized ProtocolGeneticAlgorithm")
        
        # Initialize curriculum trainer
        curriculum_config = CurriculumConfig(
            topics_per_epoch=self.config["curriculum"]["topics_per_epoch"],
            max_stage_duration=self.config["curriculum"]["max_stage_duration"],
            performance_threshold=self.config["curriculum"]["performance_threshold"],
            device=str(self.device)
        )
        
        self.curriculum_trainer = CurriculumTrainer(
            config=curriculum_config,
            topic_manager=self.topic_manager,
            debate_environment=self.debate_environment,
            monitor=self.monitor
        )
        logger.info("Initialized CurriculumTrainer")
        
        logger.info("All components initialized successfully")
    
    def _initialize_ray(self) -> None:
        """Initialize Ray cluster."""
        if not ray.is_initialized():
            ray.init(
                num_cpus=80,  # Match Xeon configuration
                num_gpus=1 if torch.cuda.is_available() else 0,
                dashboard_host="0.0.0.0",
                dashboard_port=8265,
                log_to_driver=True
            )
            logger.info("Ray cluster initialized")
        else:
            logger.info("Ray cluster already initialized")
    
    def run_curriculum_training(self, max_epochs: Optional[int] = None) -> Dict[str, Any]:
        """Run curriculum-based training."""
        logger.info("Starting curriculum-based training...")
        
        if max_epochs is None:
            max_epochs = self.config["training"]["num_epochs"]
        
        self.training_start_time = time.time()
        
        # Run curriculum training
        curriculum_results = self.curriculum_trainer.train_curriculum(max_epochs=max_epochs)
        
        # Log final results
        if self.monitor:
            final_stats = self.curriculum_trainer.get_curriculum_statistics()
            self.monitor.log_metric("training/final_stage", final_stats["current_stage"]["stage_index"], MetricType.TRAINING)
            self.monitor.log_metric("training/final_performance", final_stats["performance_trends"]["recent_avg_performance"], MetricType.TRAINING)
        
        training_duration = time.time() - self.training_start_time
        
        results = {
            "training_type": "curriculum",
            "duration": training_duration,
            "epochs_completed": len(curriculum_results),
            "final_results": curriculum_results[-1] if curriculum_results else {},
            "curriculum_statistics": self.curriculum_trainer.get_curriculum_statistics(),
            "best_performance": max([r["avg_score"] for r in curriculum_results]) if curriculum_results else 0.0
        }
        
        self.training_results.append(results)
        
        logger.info(f"Curriculum training completed in {training_duration:.2f} seconds")
        
        return results
    
    def run_evolution_training(self, max_generations: Optional[int] = None) -> Dict[str, Any]:
        """Run evolution-based training."""
        logger.info("Starting evolution-based training...")
        
        if max_generations is None:
            max_generations = self.config["evolution"]["max_generations"]
        
        self.training_start_time = time.time()
        
        # Run genetic evolution
        evolution_results = self.genetic_algorithm.evolve(max_generations=max_generations)
        
        # Log final results
        if self.monitor:
            final_stats = self.genetic_algorithm.get_evolution_statistics()
            self.monitor.log_metric("evolution/final_fitness", final_stats["best_fitness"], MetricType.EVOLUTION)
            self.monitor.log_metric("evolution/generations_completed", final_stats["total_generations"], MetricType.EVOLUTION)
        
        training_duration = time.time() - self.training_start_time
        
        results = {
            "training_type": "evolution",
            "duration": training_duration,
            "generations_completed": len(evolution_results),
            "final_results": evolution_results[-1] if evolution_results else {},
            "evolution_statistics": self.genetic_algorithm.get_evolution_statistics(),
            "best_fitness": max([r["best_fitness"] for r in evolution_results]) if evolution_results else 0.0
        }
        
        self.training_results.append(results)
        
        logger.info(f"Evolution training completed in {training_duration:.2f} seconds")
        
        return results
    
    def run_hybrid_training(
        self,
        curriculum_epochs: int = 500,
        evolution_generations: int = 500,
        alternating: bool = True
    ) -> Dict[str, Any]:
        """Run hybrid training combining curriculum and evolution."""
        logger.info("Starting hybrid training...")
        
        self.training_start_time = time.time()
        hybrid_results = []
        
        if alternating:
            # Alternate between curriculum and evolution
            for cycle in range(5):  # 5 cycles of alternation
                logger.info(f"Starting training cycle {cycle + 1}/5")
                
                # Curriculum phase
                logger.info("Curriculum phase...")
                curriculum_results = self.curriculum_trainer.train_curriculum(
                    max_epochs=curriculum_epochs // 5
                )
                hybrid_results.extend([{"phase": "curriculum", "cycle": cycle + 1, **r} for r in curriculum_results])
                
                # Evolution phase
                logger.info("Evolution phase...")
                evolution_results = self.genetic_algorithm.evolve(
                    max_generations=evolution_generations // 5
                )
                hybrid_results.extend([{"phase": "evolution", "cycle": cycle + 1, **r} for r in evolution_results])
        else:
            # Sequential training
            # Curriculum first
            curriculum_results = self.curriculum_trainer.train_curriculum(max_epochs=curriculum_epochs)
            hybrid_results.extend([{"phase": "curriculum", **r} for r in curriculum_results])
            
            # Then evolution
            evolution_results = self.genetic_algorithm.evolve(max_generations=evolution_generations)
            hybrid_results.extend([{"phase": "evolution", **r} for r in evolution_results])
        
        training_duration = time.time() - self.training_start_time
        
        results = {
            "training_type": "hybrid",
            "duration": training_duration,
            "total_results": len(hybrid_results),
            "curriculum_statistics": self.curriculum_trainer.get_curriculum_statistics(),
            "evolution_statistics": self.genetic_algorithm.get_evolution_statistics(),
            "best_performance": max([r.get("avg_score", r.get("best_fitness", 0)) for r in hybrid_results])
        }
        
        self.training_results.append(results)
        
        logger.info(f"Hybrid training completed in {training_duration:.2f} seconds")
        
        return results
    
    def save_training_results(self, filename: str = "training_results.json") -> None:
        """Save training results to file."""
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(self.training_results, f, indent=2, default=str)
        
        logger.info(f"Training results saved to {filepath}")
    
    def save_checkpoints(self, checkpoint_name: str = "final_checkpoint") -> None:
        """Save checkpoints for all components."""
        checkpoint_dir = os.path.join(self.output_dir, "checkpoints", checkpoint_name)
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        # Save MADDPG checkpoints
        if self.maddpg_trainer:
            self.maddpg_trainer.save_checkpoints(os.path.join(checkpoint_dir, "maddpg"))
        
        # Save genetic algorithm population
        if self.genetic_algorithm:
            self.genetic_algorithm.save_population(os.path.join(checkpoint_dir, "genetic_algorithm_population.json"))
        
        # Save curriculum state
        if self.curriculum_trainer:
            self.curriculum_trainer.save_curriculum_state(os.path.join(checkpoint_dir, "curriculum_state.json"))
        
        # Save topic manager
        if self.topic_manager:
            self.topic_manager.save_topics(os.path.join(checkpoint_dir, "topics.json"))
        
        logger.info(f"Checkpoints saved to {checkpoint_dir}")
    
    def generate_training_report(self) -> Dict[str, Any]:
        """Generate comprehensive training report."""
        report = {
            "timestamp": time.time(),
            "training_summary": {
                "total_training_sessions": len(self.training_results),
                "total_duration": sum([r["duration"] for r in self.training_results]),
                "best_overall_performance": max([r.get("best_performance", r.get("best_fitness", 0)) for r in self.training_results])
            },
            "component_statistics": {}
        }
        
        # Add component statistics
        if self.curriculum_trainer:
            report["component_statistics"]["curriculum"] = self.curriculum_trainer.get_curriculum_statistics()
        
        if self.genetic_algorithm:
            report["component_statistics"]["evolution"] = self.genetic_algorithm.get_evolution_statistics()
        
        if self.debate_environment:
            report["component_statistics"]["debate_environment"] = self.debate_environment.get_environment_statistics()
        
        if self.monitor:
            report["component_statistics"]["monitoring"] = self.monitor.create_performance_report()
        
        return report
    
    def cleanup(self) -> None:
        """Clean up all resources."""
        logger.info("Cleaning up resources...")
        
        # Stop monitoring
        if self.monitor:
            self.monitor.cleanup()
        
        # Cleanup components
        if self.debate_environment:
            self.debate_environment.cleanup()
        
        if self.maddpg_trainer:
            self.maddpg_trainer.cleanup()
        
        if self.genetic_algorithm:
            self.genetic_algorithm.cleanup()
        
        # Shutdown Ray
        if ray.is_initialized():
            ray.shutdown()
        
        logger.info("Cleanup completed")

def main():
    """Main training function."""
    parser = argparse.ArgumentParser(description="Transcendent Communication Evolution Training")
    parser.add_argument("--mode", type=str, choices=["curriculum", "evolution", "hybrid"], 
                       default="hybrid", help="Training mode")
    parser.add_argument("--config", type=str, default="configs/training_config.yaml",
                       help="Configuration file path")
    parser.add_argument("--output", type=str, default="outputs",
                       help="Output directory")
    parser.add_argument("--epochs", type=int, default=1000,
                       help="Number of training epochs")
    parser.add_argument("--generations", type=int, default=1000,
                       help="Number of evolution generations")
    parser.add_argument("--no-monitoring", action="store_true",
                       help="Disable monitoring")
    parser.add_argument("--checkpoint-name", type=str, default="training_checkpoint",
                       help="Checkpoint name")
    
    args = parser.parse_args()
    
    # Create orchestrator
    orchestrator = TranscendentTrainingOrchestrator(
        config_path=args.config,
        output_dir=args.output,
        enable_monitoring=not args.no_monitoring
    )
    
    try:
        # Initialize components
        orchestrator.initialize_components()
        
        # Run training based on mode
        if args.mode == "curriculum":
            results = orchestrator.run_curriculum_training(max_epochs=args.epochs)
        elif args.mode == "evolution":
            results = orchestrator.run_evolution_training(max_generations=args.generations)
        else:  # hybrid
            results = orchestrator.run_hybrid_training(
                curriculum_epochs=args.epochs,
                evolution_generations=args.generations
            )
        
        # Save results and checkpoints
        orchestrator.save_training_results()
        orchestrator.save_checkpoints(args.checkpoint_name)
        
        # Generate and save report
        report = orchestrator.generate_training_report()
        with open(os.path.join(args.output, "training_report.json"), 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info("Training completed successfully!")
        logger.info(f"Results: {results}")
        
    except KeyboardInterrupt:
        logger.info("Training interrupted by user")
    except Exception as e:
        logger.error(f"Training failed with error: {e}")
        raise
    finally:
        # Cleanup
        orchestrator.cleanup()

if __name__ == "__main__":
    main()
