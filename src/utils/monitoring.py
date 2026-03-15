"""
Comprehensive Monitoring and Evaluation System for Transcendent Communication Evolution
Real-time monitoring, performance tracking, and visualization.
"""

import torch
import torch.nn.functional as F
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import logging
import time
import psutil
import GPUtil
from typing import Dict, List, Tuple, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import json
import threading
from collections import deque
import pandas as pd
from datetime import datetime
import wandb
from tensorboardX import SummaryWriter

logger = logging.getLogger(__name__)

class MetricType(Enum):
    """Types of metrics to track."""
    PERFORMANCE = "performance"
    HARDWARE = "hardware"
    TRAINING = "training"
    EVOLUTION = "evolution"
    COMMUNICATION = "communication"

@dataclass
class MetricData:
    """Container for metric data."""
    metric_name: str
    metric_type: MetricType
    value: float
    timestamp: float
    metadata: Dict[str, Any]

@dataclass
class SystemStatus:
    """System status information."""
    cpu_usage: float
    memory_usage: float
    gpu_usage: float
    gpu_memory_usage: float
    gpu_temperature: float
    timestamp: float

class RealTimeMonitor:
    """Real-time monitoring system for transcendent communication evolution."""
    
    def __init__(
        self,
        log_interval: float = 10.0,
        enable_wandb: bool = True,
        enable_tensorboard: bool = True,
        log_dir: str = "logs"
    ):
        self.log_interval = log_interval
        self.enable_wandb = enable_wandb
        self.enable_tensorboard = enable_tensorboard
        self.log_dir = log_dir
        
        # Metric storage
        self.metrics: Dict[str, deque] = {}
        self.system_status_history: List[SystemStatus] = []
        
        # Monitoring threads
        self.monitoring_active = False
        self.monitor_thread: Optional[threading.Thread] = None
        
        # Visualization
        self.plot_data: Dict[str, List[Tuple[float, float]]] = {}
        
        # Initialize logging
        self._setup_logging()
        
        # Initialize external logging
        if self.enable_wandb:
            self._setup_wandb()
        
        if self.enable_tensorboard:
            self._setup_tensorboard()
        
        logger.info("RealTimeMonitor initialized")
    
    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        import os
        os.makedirs(self.log_dir, exist_ok=True)
        
        # Create log file
        log_file = os.path.join(self.log_dir, f"monitor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    def _setup_wandb(self) -> None:
        """Setup Weights & Biases logging."""
        try:
            wandb.init(
                project="transcendent-communication",
                name=f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                config={
                    "system": "transcendent-communication-evolution",
                    "version": "1.0.0"
                }
            )
            logger.info("WandB logging initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize WandB: {e}")
            self.enable_wandb = False
    
    def _setup_tensorboard(self) -> None:
        """Setup TensorBoard logging."""
        try:
            import os
            tb_dir = os.path.join(self.log_dir, "tensorboard")
            os.makedirs(tb_dir, exist_ok=True)
            
            self.tb_writer = SummaryWriter(tb_dir)
            logger.info("TensorBoard logging initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize TensorBoard: {e}")
            self.enable_tensorboard = False
    
    def log_metric(
        self,
        metric_name: str,
        value: float,
        metric_type: MetricType = MetricType.PERFORMANCE,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log a metric value."""
        if metadata is None:
            metadata = {}
        
        metric_data = MetricData(
            metric_name=metric_name,
            metric_type=metric_type,
            value=value,
            timestamp=time.time(),
            metadata=metadata
        )
        
        # Store metric
        if metric_name not in self.metrics:
            self.metrics[metric_name] = deque(maxlen=10000)
        
        self.metrics[metric_name].append(metric_data)
        
        # Update plot data
        if metric_name not in self.plot_data:
            self.plot_data[metric_name] = []
        
        self.plot_data[metric_name].append((metric_data.timestamp, value))
        
        # External logging
        if self.enable_wandb:
            try:
                wandb.log({metric_name: value}, step=int(time.time()))
            except Exception as e:
                logger.warning(f"Failed to log to WandB: {e}")
        
        if self.enable_tensorboard:
            try:
                self.tb_writer.add_scalar(metric_name, value, int(time.time()))
            except Exception as e:
                logger.warning(f"Failed to log to TensorBoard: {e}")
    
    def _monitor_system_resources(self) -> SystemStatus:
        """Monitor system resource usage."""
        try:
            # CPU usage
            cpu_usage = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_usage = memory.percent
            
            # GPU usage
            gpu_usage = 0.0
            gpu_memory_usage = 0.0
            gpu_temperature = 0.0
            
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    gpu = gpus[0]  # Use first GPU
                    gpu_usage = gpu.load * 100
                    gpu_memory_usage = gpu.memoryUtil * 100
                    gpu_temperature = gpu.temperature
            except Exception as e:
                logger.warning(f"Failed to get GPU metrics: {e}")
            
            status = SystemStatus(
                cpu_usage=cpu_usage,
                memory_usage=memory_usage,
                gpu_usage=gpu_usage,
                gpu_memory_usage=gpu_memory_usage,
                gpu_temperature=gpu_temperature,
                timestamp=time.time()
            )
            
            return status
            
        except Exception as e:
            logger.error(f"Failed to monitor system resources: {e}")
            return SystemStatus(0, 0, 0, 0, 0, time.time())
    
    def start_monitoring(self) -> None:
        """Start real-time monitoring."""
        if self.monitoring_active:
            logger.warning("Monitoring already active")
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        logger.info("Real-time monitoring started")
    
    def stop_monitoring(self) -> None:
        """Stop real-time monitoring."""
        self.monitoring_active = False
        
        if self.monitor_thread:
            self.monitor_thread.join()
        
        logger.info("Real-time monitoring stopped")
    
    def _monitoring_loop(self) -> None:
        """Main monitoring loop."""
        while self.monitoring_active:
            try:
                # Monitor system resources
                system_status = self._monitor_system_resources()
                self.system_status_history.append(system_status)
                
                # Log system metrics
                self.log_metric("system/cpu_usage", system_status.cpu_usage, MetricType.HARDWARE)
                self.log_metric("system/memory_usage", system_status.memory_usage, MetricType.HARDWARE)
                self.log_metric("system/gpu_usage", system_status.gpu_usage, MetricType.HARDWARE)
                self.log_metric("system/gpu_memory_usage", system_status.gpu_memory_usage, MetricType.HARDWARE)
                self.log_metric("system/gpu_temperature", system_status.gpu_temperature, MetricType.HARDWARE)
                
                # Log every interval
                time.sleep(self.log_interval)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(self.log_interval)
    
    def get_metric_history(
        self,
        metric_name: str,
        time_window: Optional[float] = None
    ) -> List[MetricData]:
        """Get metric history within time window."""
        if metric_name not in self.metrics:
            return []
        
        metrics = list(self.metrics[metric_name])
        
        if time_window is not None:
            current_time = time.time()
            cutoff_time = current_time - time_window
            metrics = [m for m in metrics if m.timestamp >= cutoff_time]
        
        return metrics
    
    def get_system_status_history(
        self,
        time_window: Optional[float] = None
    ) -> List[SystemStatus]:
        """Get system status history within time window."""
        if time_window is not None:
            current_time = time.time()
            cutoff_time = current_time - time_window
            return [s for s in self.system_status_history if s.timestamp >= cutoff_time]
        
        return self.system_status_history
    
    def create_performance_report(self) -> Dict[str, Any]:
        """Create comprehensive performance report."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "metrics_summary": {},
            "system_performance": {},
            "trends": {},
            "recommendations": []
        }
        
        # Metrics summary
        for metric_name, metric_data in self.metrics.items():
            if metric_data:
                values = [m.value for m in metric_data]
                report["metrics_summary"][metric_name] = {
                    "count": len(values),
                    "mean": np.mean(values),
                    "std": np.std(values),
                    "min": np.min(values),
                    "max": np.max(values),
                    "latest": values[-1] if values else 0
                }
        
        # System performance
        if self.system_status_history:
            recent_status = self.system_status_history[-10:]  # Last 10 measurements
            
            report["system_performance"] = {
                "cpu_usage": {
                    "mean": np.mean([s.cpu_usage for s in recent_status]),
                    "max": np.max([s.cpu_usage for s in recent_status])
                },
                "memory_usage": {
                    "mean": np.mean([s.memory_usage for s in recent_status]),
                    "max": np.max([s.memory_usage for s in recent_status])
                },
                "gpu_usage": {
                    "mean": np.mean([s.gpu_usage for s in recent_status]),
                    "max": np.max([s.gpu_usage for s in recent_status])
                },
                "gpu_temperature": {
                    "mean": np.mean([s.gpu_temperature for s in recent_status]),
                    "max": np.max([s.gpu_temperature for s in recent_status])
                }
            }
        
        # Trends
        report["trends"] = self._analyze_trends()
        
        # Recommendations
        report["recommendations"] = self._generate_recommendations()
        
        return report
    
    def _analyze_trends(self) -> Dict[str, Any]:
        """Analyze trends in metrics."""
        trends = {}
        
        for metric_name, metric_data in self.metrics.items():
            if len(metric_data) >= 10:  # Need enough data for trend analysis
                values = [m.value for m in metric_data]
                timestamps = [m.timestamp for m in metric_data]
                
                # Calculate trend
                x = np.array(timestamps)
                y = np.array(values)
                
                if len(x) > 1:
                    # Linear trend
                    trend_slope = np.polyfit(x, y, 1)[0]
                    
                    # Volatility
                    volatility = np.std(np.diff(values))
                    
                    trends[metric_name] = {
                        "trend": "increasing" if trend_slope > 0 else "decreasing" if trend_slope < 0 else "stable",
                        "slope": trend_slope,
                        "volatility": volatility,
                        "correlation": np.corrcoef(x, y)[0, 1] if len(x) > 1 else 0
                    }
        
        return trends
    
    def _generate_recommendations(self) -> List[str]:
        """Generate performance recommendations."""
        recommendations = []
        
        # Check system resources
        if self.system_status_history:
            recent_status = self.system_status_history[-5:]
            avg_cpu = np.mean([s.cpu_usage for s in recent_status])
            avg_gpu = np.mean([s.gpu_usage for s in recent_status])
            avg_gpu_temp = np.mean([s.gpu_temperature for s in recent_status])
            
            if avg_cpu > 90:
                recommendations.append("High CPU usage detected. Consider reducing parallel processes.")
            
            if avg_gpu > 95:
                recommendations.append("GPU usage is very high. Monitor for potential throttling.")
            
            if avg_gpu_temp > 80:
                recommendations.append("GPU temperature is high. Check cooling and consider reducing load.")
        
        # Check performance trends
        trends = self._analyze_trends()
        for metric_name, trend_info in trends.items():
            if "performance" in metric_name.lower() and trend_info["trend"] == "decreasing":
                recommendations.append(f"Performance metric '{metric_name}' is declining. Review training parameters.")
        
        return recommendations
    
    def plot_metrics(
        self,
        metric_names: Optional[List[str]] = None,
        time_window: Optional[float] = None,
        save_path: Optional[str] = None
    ) -> None:
        """Create plots of metrics."""
        if metric_names is None:
            metric_names = list(self.plot_data.keys())
        
        # Create subplots
        num_metrics = len(metric_names)
        if num_metrics == 0:
            logger.warning("No metrics to plot")
            return
        
        fig, axes = plt.subplots(num_metrics, 1, figsize=(12, 4 * num_metrics))
        if num_metrics == 1:
            axes = [axes]
        
        for i, metric_name in enumerate(metric_names):
            if metric_name in self.plot_data:
                data = self.plot_data[metric_name]
                
                if time_window is not None:
                    current_time = time.time()
                    cutoff_time = current_time - time_window
                    data = [(t, v) for t, v in data if t >= cutoff_time]
                
                if data:
                    timestamps, values = zip(*data)
                    axes[i].plot(timestamps, values, label=metric_name)
                    axes[i].set_title(f"{metric_name}")
                    axes[i].set_ylabel("Value")
                    axes[i].grid(True)
                    axes[i].legend()
        
        plt.xlabel("Time")
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Metrics plot saved to {save_path}")
        
        plt.show()
    
    def save_metrics(self, filepath: str) -> None:
        """Save metrics to file."""
        metrics_data = {}
        
        for metric_name, metric_data in self.metrics.items():
            metrics_data[metric_name] = [
                {
                    "value": m.value,
                    "timestamp": m.timestamp,
                    "metadata": m.metadata
                }
                for m in metric_data
            ]
        
        with open(filepath, 'w') as f:
            json.dump(metrics_data, f, indent=2)
        
        logger.info(f"Metrics saved to {filepath}")
    
    def load_metrics(self, filepath: str) -> None:
        """Load metrics from file."""
        with open(filepath, 'r') as f:
            metrics_data = json.load(f)
        
        for metric_name, data_list in metrics_data.items():
            self.metrics[metric_name] = deque(maxlen=10000)
            
            for data_point in data_list:
                metric_data = MetricData(
                    metric_name=metric_name,
                    metric_type=MetricType.PERFORMANCE,  # Default type
                    value=data_point["value"],
                    timestamp=data_point["timestamp"],
                    metadata=data_point["metadata"]
                )
                self.metrics[metric_name].append(metric_data)
        
        logger.info(f"Metrics loaded from {filepath}")
    
    def cleanup(self) -> None:
        """Clean up monitoring resources."""
        self.stop_monitoring()
        
        if self.enable_tensorboard and hasattr(self, 'tb_writer'):
            self.tb_writer.close()
        
        if self.enable_wandb:
            try:
                wandb.finish()
            except Exception as e:
                logger.warning(f"Failed to finish WandB: {e}")
        
        logger.info("RealTimeMonitor cleaned up")

class TranscendentEvaluator:
    """Advanced evaluator for transcendent communication protocols."""
    
    def __init__(self, device: str = "cuda:0"):
        self.device = torch.device(device)
        self.evaluation_cache: Dict[str, Dict[str, float]] = {}
        
        logger.info("TranscendentEvaluator initialized")
    
    def evaluate_protocol_efficiency(
        self,
        protocol: torch.Tensor,
        reference_protocols: Optional[List[torch.Tensor]] = None
    ) -> Dict[str, float]:
        """Evaluate protocol efficiency metrics."""
        metrics = {}
        
        # Information density
        info_density = torch.norm(protocol).item()
        metrics["information_density"] = info_density
        
        # Entropy
        entropy = -torch.sum(protocol * torch.log(protocol + 1e-8)).item()
        metrics["entropy"] = entropy
        
        # Spectral efficiency
        fft = torch.fft.fft(protocol)
        spectral_energy = torch.norm(torch.abs(fft)).item()
        metrics["spectral_efficiency"] = spectral_energy
        
        # Compression ratio (simplified)
        effective_dimensions = torch.sum(torch.abs(protocol) > 0.1).item()
        compression_ratio = effective_dimensions / len(protocol)
        metrics["compression_ratio"] = compression_ratio
        
        # Compare with reference protocols if provided
        if reference_protocols:
            similarities = []
            for ref_protocol in reference_protocols:
                if ref_protocol.shape == protocol.shape:
                    similarity = torch.cosine_similarity(
                        protocol.unsqueeze(0),
                        ref_protocol.unsqueeze(0),
                        dim=1
                    ).item()
                    similarities.append(similarity)
            
            if similarities:
                metrics["avg_similarity_to_references"] = np.mean(similarities)
                metrics["max_similarity_to_references"] = np.max(similarities)
                metrics["min_similarity_to_references"] = np.min(similarities)
        
        return metrics
    
    def evaluate_transcendence_quality(
        self,
        protocol: torch.Tensor,
        topic_complexity: float = 0.8,
        language_defiance: float = 0.8
    ) -> Dict[str, float]:
        """Evaluate transcendence quality of protocol."""
        metrics = {}
        
        # Quantum-inspired properties
        quantum_score = self._evaluate_quantum_properties(protocol)
        metrics["quantum_score"] = quantum_score
        
        # Non-linearity
        linearity = self._evaluate_linearity(protocol)
        metrics["non_linearity"] = 1.0 - linearity
        
        # Dimensional complexity
        dimensional_complexity = self._evaluate_dimensional_complexity(protocol)
        metrics["dimensional_complexity"] = dimensional_complexity
        
        # Transcendence score
        transcendence_score = (
            quantum_score * 0.4 +
            (1.0 - linearity) * 0.3 +
            dimensional_complexity * 0.3
        ) * topic_complexity * language_defiance
        
        metrics["transcendence_score"] = transcendence_score
        
        return metrics
    
    def _evaluate_quantum_properties(self, protocol: torch.Tensor) -> float:
        """Evaluate quantum-inspired properties."""
        # Superposition simulation
        superposition_score = 0.0
        for i in range(0, len(protocol) - 1, 2):
            if i + 1 < len(protocol):
                # Check for quantum-like correlations
                correlation = abs(protocol[i].item() - protocol[i + 1].item())
                superposition_score += correlation
        
        superposition_score /= (len(protocol) // 2)
        
        # Entanglement simulation
        entanglement_score = self._simulate_entanglement(protocol)
        
        # Combine scores
        quantum_score = (superposition_score + entanglement_score) / 2.0
        
        return min(quantum_score, 1.0)
    
    def _simulate_entanglement(self, protocol: torch.Tensor) -> float:
        """Simulate quantum entanglement."""
        if len(protocol) < 2:
            return 0.0
        
        # Create entangled pairs
        num_pairs = len(protocol) // 2
        entanglement_scores = []
        
        for i in range(num_pairs):
            idx1, idx2 = i * 2, i * 2 + 1
            
            if idx2 < len(protocol):
                # Calculate phase relationship
                phase_diff = torch.angle(torch.complex(protocol[idx1], protocol[idx2]))
                entanglement = abs(torch.sin(phase_diff).item())
                entanglement_scores.append(entanglement)
        
        return np.mean(entanglement_scores) if entanglement_scores else 0.0
    
    def _evaluate_linearity(self, protocol: torch.Tensor) -> float:
        """Evaluate linearity of protocol."""
        if len(protocol) < 2:
            return 1.0
        
        # Calculate autocorrelation
        autocorr = torch.corrcoef(torch.stack([protocol[:-1], protocol[1:]]))[0, 1]
        
        if torch.isnan(autocorr):
            return 0.0
        
        return abs(autocorr.item())
    
    def _evaluate_dimensional_complexity(self, protocol: torch.Tensor) -> float:
        """Evaluate dimensional complexity."""
        # SVD analysis
        svd = torch.svd(protocol)
        singular_values = svd.S
        
        # Effective rank
        effective_rank = torch.sum(singular_values > 0.1).item()
        complexity = effective_rank / len(protocol)
        
        return complexity
    
    def comprehensive_evaluation(
        self,
        protocol: torch.Tensor,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Perform comprehensive evaluation of protocol."""
        if context is None:
            context = {}
        
        evaluation_results = {
            "timestamp": time.time(),
            "protocol_shape": list(protocol.shape),
            "efficiency_metrics": self.evaluate_protocol_efficiency(protocol),
            "transcendence_metrics": self.evaluate_transcendence_quality(
                protocol,
                context.get("topic_complexity", 0.8),
                context.get("language_defiance", 0.8)
            ),
            "context": context
        }
        
        # Overall score
        efficiency_score = np.mean(list(evaluation_results["efficiency_metrics"].values()))
        transcendence_score = evaluation_results["transcendence_metrics"]["transcendence_score"]
        
        evaluation_results["overall_score"] = (efficiency_score + transcendence_score) / 2.0
        
        return evaluation_results

class SystemMonitor:
    """Simple system monitor for basic hardware stats."""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info("SystemMonitor initialized")
    
    def get_gpu_stats(self) -> Dict[str, float]:
        """Get GPU statistics."""
        try:
            gpus = GPUtil.getGPUs()
            if gpus:
                gpu = gpus[0]
                return {
                    'utilization': gpu.load * 100,
                    'memory_used': gpu.memoryUsed,
                    'memory_total': gpu.memoryTotal,
                    'temperature': gpu.temperature
                }
        except Exception as e:
            logger.warning(f"Failed to get GPU stats: {e}")
        
        return {'utilization': 0.0, 'memory_used': 0.0, 'memory_total': 0.0, 'temperature': 0.0}
    
    def get_cpu_stats(self) -> Dict[str, float]:
        """Get CPU statistics."""
        try:
            return {
                'usage': psutil.cpu_percent(interval=1),
                'memory_percent': psutil.virtual_memory().percent,
                'memory_available': psutil.virtual_memory().available / (1024**3)  # GB
            }
        except Exception as e:
            logger.warning(f"Failed to get CPU stats: {e}")
        
        return {'usage': 0.0, 'memory_percent': 0.0, 'memory_available': 0.0}
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get comprehensive system statistics."""
        return {
            'gpu': self.get_gpu_stats(),
            'cpu': self.get_cpu_stats(),
            'timestamp': time.time()
        }

if __name__ == "__main__":
    # Test monitoring system
    print("Testing RealTimeMonitor...")
    
    monitor = RealTimeMonitor(log_interval=5.0, enable_wandb=False, enable_tensorboard=False)
    
    try:
        # Start monitoring
        monitor.start_monitoring()
        
        # Log some test metrics
        for i in range(10):
            monitor.log_metric("test/metric_1", i * 0.1, MetricType.PERFORMANCE)
            monitor.log_metric("test/metric_2", np.sin(i * 0.5), MetricType.TRAINING)
            time.sleep(1)
        
        # Get performance report
        report = monitor.create_performance_report()
        print(f"Performance report: {report}")
        
        # Test evaluator
        print("\nTesting TranscendentEvaluator...")
        evaluator = TranscendentEvaluator()
        
        # Create test protocol
        test_protocol = torch.randn(32, device=evaluator.device)
        test_protocol = F.normalize(test_protocol, dim=0)
        
        # Comprehensive evaluation
        evaluation = evaluator.comprehensive_evaluation(
            test_protocol,
            {"topic_complexity": 0.9, "language_defiance": 0.8}
        )
        
        print(f"Evaluation results: {evaluation}")
        
    finally:
        monitor.cleanup()
    
    print("Monitoring system test completed successfully!")
