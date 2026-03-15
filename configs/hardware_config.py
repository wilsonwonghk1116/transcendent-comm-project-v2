"""
Hardware configuration for the Transcendent Communication System.
Optimized for RTX 3090 and multi-core CPU systems.
"""

import os
import torch
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class HardwareConfig:
    """Hardware configuration class."""
    
    def __init__(self):
        # GPU Configuration
        self.gpu_available = torch.cuda.is_available()
        self.gpu_count = torch.cuda.device_count() if self.gpu_available else 0
        self.gpu_memory_gb = 24  # RTX 3090 has 24GB VRAM
        
        # CPU Configuration
        self.cpu_count = os.cpu_count() or 80  # Xeon CPUs with 80 cores
        self.cpu_threads = self.cpu_count  # 80 threads
        
        # Ray Configuration
        self.ray_num_cpus = min(self.cpu_threads, 40)  # Use up to 40 CPUs for Ray
        self.ray_num_gpus = self.gpu_count
        
        # Training Configuration
        self.batch_size = 32 if self.gpu_available else 8
        self.gradient_accumulation_steps = 4
        self.mixed_precision = True
        self.gradient_checkpointing = True
        
        # Memory Configuration
        self.max_memory_fraction = 0.9  # Use 90% of GPU memory
        self.pin_memory = True
        self.num_workers = min(self.cpu_count // 2, 16)
        
        # Distributed Training
        self.distributed_backend = "nccl" if self.gpu_available else "gloo"
        self.find_unused_parameters = False
        
        # Optimization
        self.compile_models = True  # PyTorch 2.0 compilation
        self.channels_last = False  # Memory format optimization
        
        logger.info(f"Hardware Config: {self.cpu_count} CPUs, {self.gpu_count} GPUs, "
                   f"Ray: {self.ray_num_cpus} CPUs, {self.ray_num_gpus} GPUs")
    
    def get_torch_config(self) -> Dict[str, Any]:
        """Get PyTorch configuration."""
        return {
            'device': 'cuda' if self.gpu_available else 'cpu',
            'mixed_precision': self.mixed_precision,
            'gradient_checkpointing': self.gradient_checkpointing,
            'compile_models': self.compile_models,
            'channels_last': self.channels_last,
            'max_memory_fraction': self.max_memory_fraction,
            'pin_memory': self.pin_memory,
            'num_workers': self.num_workers
        }
    
    def get_ray_config(self) -> Dict[str, Any]:
        """Get Ray configuration."""
        return {
            'num_cpus': self.ray_num_cpus,
            'num_gpus': self.ray_num_gpus,
            'object_store_memory': int(2e9),  # 2GB object store
            'dashboard_host': '0.0.0.0',
            'dashboard_port': 8265
        }
