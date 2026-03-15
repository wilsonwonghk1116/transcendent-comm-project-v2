#!/usr/bin/env python3
"""
Simple test to verify basic functionality before full training.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

import torch
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_basic_setup():
    """Test basic setup and imports."""
    try:
        # Test PyTorch
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        logger.info(f"✅ PyTorch working on {device}")
        
        # Test basic tensor operations
        x = torch.randn(10, 32).to(device)
        y = torch.randn(32, 512).to(device)
        z = torch.mm(x, y)
        logger.info(f"✅ Tensor operations working - Result shape: {z.shape}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Basic setup failed: {e}")
        return False

def test_topic_manager():
    """Test topic manager with simple approach."""
    try:
        from environment.topic_manager import TopicManager
        
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        topic_manager = TopicManager(device=device)
        
        # Get a simple topic
        topic = topic_manager.get_random_topic()
        logger.info(f"✅ Topic manager working")
        logger.info(f"   Topic: {topic.question[:60]}...")
        logger.info(f"   Category: {topic.category.value}")
        logger.info(f"   Difficulty: {topic.difficulty_level}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Topic manager failed: {e}")
        return False

def test_simple_encoder():
    """Test a simple encoder without complex features."""
    try:
        import torch.nn as nn
        
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        
        # Create simple encoder
        encoder = nn.Sequential(
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Linear(256, 32),
            nn.Tanh()
        ).to(device)
        
        # Test forward pass
        input_tensor = torch.randn(1, 512).to(device)
        output = encoder(input_tensor)
        
        logger.info(f"✅ Simple encoder working - Input: {input_tensor.shape}, Output: {output.shape}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Simple encoder failed: {e}")
        return False

def test_ray_basic():
    """Test basic Ray functionality."""
    try:
        import ray
        
        # Initialize Ray with minimal resources
        ray.init(num_cpus=2, ignore_reinit_error=True)
        
        # Test simple remote function
        @ray.remote
        def simple_task(x):
            return x * 2
        
        result = ray.get(simple_task.remote(42))
        logger.info(f"✅ Ray working - Remote task result: {result}")
        
        ray.shutdown()
        return True
    except Exception as e:
        logger.error(f"❌ Ray test failed: {e}")
        return False

def main():
    """Run simple tests."""
    logger.info("🚀 Starting Simple System Tests...")
    
    tests = [
        ("Basic Setup", test_basic_setup),
        ("Topic Manager", test_topic_manager),
        ("Simple Encoder", test_simple_encoder),
        ("Ray Basic", test_ray_basic)
    ]
    
    results = []
    for test_name, test_func in tests:
        logger.info(f"\n🔍 Testing {test_name}...")
        result = test_func()
        results.append((test_name, result))
    
    # Summary
    logger.info("\n" + "="*50)
    logger.info("📊 TEST SUMMARY")
    logger.info("="*50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        logger.info("🎉 All basic tests passed! Ready to start training.")
        return True
    else:
        logger.error("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
