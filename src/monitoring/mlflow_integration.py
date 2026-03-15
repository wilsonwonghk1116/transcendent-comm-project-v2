"""
MLflow Integration for Transcendent Communication System.
Advanced experiment tracking, model versioning, and artifact management.
"""

import mlflow
import mlflow.pytorch
import mlflow.sklearn
import torch
import numpy as np
import json
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import os

from src.models.advanced_encoder import AdvancedTranscendentEncoder, AdvancedTranscendentDecoder
from src.environment.advanced_debate_env import AdvancedDebateEnvironment

logger = logging.getLogger(__name__)

class TranscendentMLflowTracker:
    """
    MLflow integration for transcendent communication experiments.
    """
    
    def __init__(self, experiment_name: str = "transcendent-communication"):
        self.experiment_name = experiment_name
        self.setup_mlflow()
    
    def setup_mlflow(self):
        """Setup MLflow experiment."""
        try:
            # Set tracking URI (can be local or remote)
            mlflow.set_tracking_uri("http://localhost:5000")
            
            # Create or get experiment
            experiment = mlflow.get_experiment_by_name(self.experiment_name)
            if experiment is None:
                mlflow.create_experiment(self.experiment_name)
            
            mlflow.set_experiment(self.experiment_name)
            logger.info(f"MLflow experiment '{self.experiment_name}' ready")
            
        except Exception as e:
            logger.warning(f"Failed to setup MLflow: {e}")
            # Fallback to local tracking
            mlflow.set_tracking_uri("file:///tmp/mlflow")
    
    def start_run(self, run_name: str = None, tags: Dict[str, str] = None) -> mlflow.ActiveRun:
        """Start a new MLflow run."""
        if tags is None:
            tags = {}
        
        # Add default tags
        tags.update({
            "project": "transcendent-communication",
            "version": "1.0.0",
            "framework": "pytorch",
            "timestamp": datetime.now().isoformat()
        })
        
        return mlflow.start_run(run_name=run_name, tags=tags)
    
    def log_training_parameters(self, config: Dict[str, Any]):
        """Log training parameters."""
        # Log hyperparameters
        for key, value in config.items():
            if isinstance(value, (int, float, str, bool)):
                mlflow.log_param(key, value)
            else:
                mlflow.log_param(key, str(value))
        
        # Log configuration as artifact
        config_path = "config.json"
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        mlflow.log_artifact(config_path)
        os.remove(config_path)
    
    def log_training_metrics(self, metrics: Dict[str, float], step: int = None):
        """Log training metrics."""
        for key, value in metrics.items():
            if step is not None:
                mlflow.log_metric(key, value, step=step)
            else:
                mlflow.log_metric(key, value)
    
    def log_model_artifacts(
        self,
        encoder: AdvancedTranscendentEncoder,
        decoder: AdvancedTranscendentDecoder,
        model_config: Dict[str, Any]
    ):
        """Log model artifacts."""
        # Log PyTorch models
        mlflow.pytorch.log_model(
            encoder,
            "encoder",
            extra_files={"config.json": json.dumps(model_config, indent=2)}
        )
        
        mlflow.pytorch.log_model(
            decoder,
            "decoder",
            extra_files={"config.json": json.dumps(model_config, indent=2)}
        )
        
        # Log model summary
        encoder_params = sum(p.numel() for p in encoder.parameters())
        decoder_params = sum(p.numel() for p in decoder.parameters())
        
        mlflow.log_metrics({
            "encoder_parameters": encoder_params,
            "decoder_parameters": decoder_params,
            "total_parameters": encoder_params + decoder_params
        })
    
    def log_protocol_analysis(self, protocols: List[torch.Tensor], analysis_results: Dict[str, Any]):
        """Log protocol analysis results."""
        # Log analysis metrics
        for key, value in analysis_results.items():
            if isinstance(value, (int, float)):
                mlflow.log_metric(f"protocol_{key}", value)
            elif isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    if isinstance(sub_value, (int, float)):
                        mlflow.log_metric(f"protocol_{key}_{sub_key}", sub_value)
        
        # Save protocol samples
        if protocols:
            protocol_samples = [p.cpu().numpy() for p in protocols[:10]]  # First 10 protocols
            np.save("protocol_samples.npy", protocol_samples)
            mlflow.log_artifact("protocol_samples.npy")
            os.remove("protocol_samples.npy")
    
    def log_debate_results(self, debate_session: Any):
        """Log debate session results."""
        # Log debate metrics
        mlflow.log_metrics({
            "debate_transcendence_score": debate_session.final_transcendence_score,
            "debate_duration": debate_session.duration,
            "debate_rounds": len(debate_session.rounds),
            "num_participants": len(debate_session.participants)
        })
        
        # Log protocol evolution
        if hasattr(debate_session, 'protocol_evolution'):
            for agent_id, evolution_history in debate_session.protocol_evolution.items():
                mlflow.log_metric(f"agent_{agent_id}_protocol_evolutions", len(evolution_history))
        
        # Save debate summary
        debate_summary = {
            "session_id": debate_session.session_id,
            "topic_id": debate_session.topic_id,
            "final_transcendence_score": debate_session.final_transcendence_score,
            "duration": debate_session.duration,
            "num_rounds": len(debate_session.rounds),
            "participants": debate_session.participants
        }
        
        with open("debate_summary.json", 'w') as f:
            json.dump(debate_summary, f, indent=2)
        mlflow.log_artifact("debate_summary.json")
        os.remove("debate_summary.json")
    
    def log_system_metrics(self, system_stats: Dict[str, Any]):
        """Log system performance metrics."""
        # Log hardware metrics
        if 'gpu' in system_stats:
            gpu_stats = system_stats['gpu']
            mlflow.log_metrics({
                "gpu_utilization": gpu_stats.get('utilization', 0),
                "gpu_memory_used": gpu_stats.get('memory_used', 0),
                "gpu_temperature": gpu_stats.get('temperature', 0)
            })
        
        if 'cpu' in system_stats:
            cpu_stats = system_stats['cpu']
            mlflow.log_metrics({
                "cpu_usage": cpu_stats.get('usage', 0),
                "memory_available": cpu_stats.get('memory_available', 0)
            })
    
    def log_transcendence_evaluation(self, evaluation_results: Dict[str, Any]):
        """Log transcendence evaluation results."""
        # Log transcendence metrics
        transcendence_metrics = evaluation_results.get('transcendence_metrics', {})
        for key, value in transcendence_metrics.items():
            if isinstance(value, (int, float)):
                mlflow.log_metric(f"transcendence_{key}", value)
        
        # Log efficiency metrics
        efficiency_metrics = evaluation_results.get('efficiency_metrics', {})
        for key, value in efficiency_metrics.items():
            if isinstance(value, (int, float)):
                mlflow.log_metric(f"efficiency_{key}", value)
        
        # Log overall score
        overall_score = evaluation_results.get('overall_score', 0)
        mlflow.log_metric("overall_score", overall_score)
        
        # Save detailed evaluation
        with open("evaluation_results.json", 'w') as f:
            json.dump(evaluation_results, f, indent=2)
        mlflow.log_artifact("evaluation_results.json")
        os.remove("evaluation_results.json")
    
    def log_agent_performance(self, agent_stats: List[Dict[str, Any]]):
        """Log individual agent performance."""
        # Log aggregate metrics
        total_debates = sum(stats.get('total_debates', 0) for stats in agent_stats)
        avg_efficiency = np.mean([stats.get('communication_efficiency', 0) for stats in agent_stats])
        max_transcendence = max([stats.get('transcendence_achieved', 0) for stats in agent_stats])
        
        mlflow.log_metrics({
            "total_debates": total_debates,
            "avg_communication_efficiency": avg_efficiency,
            "max_transcendence_achieved": max_transcendence,
            "num_agents": len(agent_stats)
        })
        
        # Log individual agent performance
        for i, stats in enumerate(agent_stats):
            agent_id = stats.get('agent_id', f'agent_{i}')
            mlflow.log_metrics({
                f"agent_{agent_id}_total_debates": stats.get('total_debates', 0),
                f"agent_{agent_id}_efficiency": stats.get('communication_efficiency', 0),
                f"agent_{agent_id}_transcendence": stats.get('transcendence_achieved', 0),
                f"agent_{agent_id}_protocol_evolutions": stats.get('protocol_evolution_count', 0)
            })
    
    def log_curriculum_progress(self, curriculum_data: Dict[str, Any]):
        """Log curriculum learning progress."""
        # Log curriculum metrics
        mlflow.log_metrics({
            "curriculum_difficulty_level": curriculum_data.get('current_difficulty', 0),
            "curriculum_completion_rate": curriculum_data.get('completion_rate', 0),
            "curriculum_topics_covered": curriculum_data.get('topics_covered', 0),
            "curriculum_performance_trend": curriculum_data.get('performance_trend', 0)
        })
        
        # Save curriculum data
        with open("curriculum_progress.json", 'w') as f:
            json.dump(curriculum_data, f, indent=2)
        mlflow.log_artifact("curriculum_progress.json")
        os.remove("curriculum_progress.json")
    
    def log_hyperparameter_sweep(self, sweep_results: Dict[str, Any]):
        """Log hyperparameter sweep results."""
        # Log best parameters
        best_params = sweep_results.get('best_parameters', {})
        for key, value in best_params.items():
            mlflow.log_param(f"best_{key}", value)
        
        # Log sweep metrics
        mlflow.log_metrics({
            "sweep_best_score": sweep_results.get('best_score', 0),
            "sweep_total_runs": sweep_results.get('total_runs', 0),
            "sweep_convergence_rate": sweep_results.get('convergence_rate', 0)
        })
        
        # Save sweep summary
        with open("hyperparameter_sweep.json", 'w') as f:
            json.dump(sweep_results, f, indent=2)
        mlflow.log_artifact("hyperparameter_sweep.json")
        os.remove("hyperparameter_sweep.json")
    
    def log_custom_metrics(self, metrics: Dict[str, Any]):
        """Log custom metrics and artifacts."""
        for key, value in metrics.items():
            if isinstance(value, (int, float)):
                mlflow.log_metric(key, value)
            elif isinstance(value, str):
                mlflow.log_text(value, f"{key}.txt")
            elif isinstance(value, (list, dict)):
                with open(f"{key}.json", 'w') as f:
                    json.dump(value, f, indent=2)
                mlflow.log_artifact(f"{key}.json")
                os.remove(f"{key}.json")
    
    def get_best_run(self, metric_name: str = "overall_score", ascending: bool = False) -> Optional[mlflow.entities.Run]:
        """Get the best run based on a metric."""
        try:
            experiment = mlflow.get_experiment_by_name(self.experiment_name)
            if experiment is None:
                return None
            
            runs = mlflow.search_runs(
                experiment_ids=[experiment.experiment_id],
                order_by=[f"metrics.{metric_name} {'ASC' if ascending else 'DESC'}"]
            )
            
            if runs.empty:
                return None
            
            best_run_id = runs.iloc[0]['run_id']
            return mlflow.get_run(best_run_id)
            
        except Exception as e:
            logger.error(f"Failed to get best run: {e}")
            return None
    
    def compare_runs(self, run_ids: List[str]) -> Dict[str, Any]:
        """Compare multiple runs."""
        try:
            comparison_data = {}
            
            for run_id in run_ids:
                run = mlflow.get_run(run_id)
                comparison_data[run_id] = {
                    'metrics': run.data.metrics,
                    'params': run.data.params,
                    'tags': run.data.tags,
                    'status': run.info.status
                }
            
            return comparison_data
            
        except Exception as e:
            logger.error(f"Failed to compare runs: {e}")
            return {}
    
    def export_run_data(self, run_id: str, output_dir: str):
        """Export all data from a run."""
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            run = mlflow.get_run(run_id)
            
            # Export metrics
            metrics_file = os.path.join(output_dir, "metrics.json")
            with open(metrics_file, 'w') as f:
                json.dump(run.data.metrics, f, indent=2)
            
            # Export parameters
            params_file = os.path.join(output_dir, "parameters.json")
            with open(params_file, 'w') as f:
                json.dump(run.data.params, f, indent=2)
            
            # Download artifacts
            artifacts_dir = os.path.join(output_dir, "artifacts")
            os.makedirs(artifacts_dir, exist_ok=True)
            mlflow.artifacts.download_artifacts(run_id, dst_path=artifacts_dir)
            
            logger.info(f"Run data exported to {output_dir}")
            
        except Exception as e:
            logger.error(f"Failed to export run data: {e}")

def create_mlflow_experiment_tracking():
    """Create a comprehensive MLflow experiment tracking setup."""
    
    # Initialize tracker
    tracker = TranscendentMLflowTracker("transcendent-communication-v1")
    
    # Example usage
    with tracker.start_run(run_name="transcendent-experiment-001", tags={"type": "comprehensive"}) as run:
        # Log configuration
        config = {
            "learning_rate": 1e-4,
            "batch_size": 32,
            "num_epochs": 100,
            "protocol_dim": 1024,
            "num_agents": 10
        }
        tracker.log_training_parameters(config)
        
        # Log metrics (example)
        metrics = {
            "loss": 0.123,
            "accuracy": 0.987,
            "transcendence_score": 0.845
        }
        tracker.log_training_metrics(metrics)
        
        logger.info(f"MLflow run started: {run.info.run_id}")
    
    return tracker

if __name__ == "__main__":
    # Test MLflow integration
    tracker = create_mlflow_experiment_tracking()
    print("MLflow integration test completed")
