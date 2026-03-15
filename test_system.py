#!/usr/bin/env python3
"""
Quick system test to verify all components are working before full training.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

import torch
import ray
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_basic_imports():
    """Test that all modules can be imported."""
    try:
        from environment.topic_manager import TopicManager
        from environment.transcendent_debate_env import TranscendentDebateEnvironment
        from models.transcendent_encoder import TranscendentEncoder
        from models.transcendent_decoder import TranscendentDecoder
        from training.maddpg_transcendent import MADDPGTrainer, TrainingConfig
        from evolution.protocol_genetics import ProtocolGeneticAlgorithm, EvolutionConfig
        from utils.monitoring import RealTimeMonitor
        
        logger.info("✅ All modules imported successfully")
        return True
    except Exception as e:
        logger.error(f"❌ Import failed: {e}")
        return False

def test_topic_manager():
    """Test topic manager initialization."""
    try:
        from environment.topic_manager import TopicManager
        
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        topic_manager = TopicManager(device=device)
        
        # Test basic functionality
        topic = topic_manager.get_random_topic()
        logger.info(f"✅ Topic manager working - Random topic: {topic.question[:50]}...")
        
        stats = topic_manager.analyze_topic_statistics()
        logger.info(f"✅ Topic statistics: {stats['total_topics']} topics loaded")
        
        return True
    except Exception as e:
        logger.error(f"❌ Topic manager test failed: {e}")
        return False

def test_neural_networks():
    """Test neural network initialization."""
    try:
        from models.transcendent_encoder import TranscendentEncoder
        from models.transcendent_decoder import TranscendentDecoder
        
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        
        # Test encoder
        encoder = TranscendentEncoder(
            input_dim=512,
            protocol_dim=32,
            device=device
        )
        
        # Test decoder
        decoder = TranscendentDecoder(
            protocol_dim=32,
            output_dim=512,
            device=device
        )
        
        # Test forward pass
        test_input = {"concept_embedding": torch.randn(1, 10, 512).to(device)}
        encoder_output = encoder(test_input)
        decoder_input = {"received_protocol": encoder_output["encoded_protocol"]}
        decoder_output = decoder(decoder_input)
        
        logger.info("✅ Neural networks working - Forward pass successful")
        logger.info(f"   Encoder output shape: {encoder_output['encoded_protocol'].shape}")
        logger.info(f"   Decoder output shape: {decoder_output['decoded_concept'].shape}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Neural network test failed: {e}")
        return False

def test_ray_components():
    """Test Ray-based components."""
    try:
        from environment.agent_base import create_agent_pool, initialize_ray_cluster
        
        # Initialize Ray
        initialize_ray_cluster()
        
        # Create agent pool
        agents = create_agent_pool(4)  # Smaller pool for testing
        
        # Test agent communication
        test_input = {"concept_embedding": torch.randn(512)}
        response = ray.get(agents[0].process_debate_input.remote(test_input))
        
        logger.info("✅ Ray components working - Agent communication successful")
        logger.info(f"   Agent response shape: {response.shape}")
        
        ray.shutdown()
        return True
    except Exception as e:
        logger.error(f"❌ Ray components test failed: {e}")
        return False

def test_genetic_algorithm():
    """Test genetic algorithm initialization."""
    try:
        from evolution.protocol_genetics import ProtocolGeneticAlgorithm, EvolutionConfig
        
        config = EvolutionConfig(
            population_size=20,  # Smaller for testing
            max_generations=5,
            device="cuda:0" if torch.cuda.is_available() else "cpu"
        )
        
        ga = ProtocolGeneticAlgorithm(config)
        
        # Test one generation
        result = ga.evolve_generation()
        
        logger.info("✅ Genetic algorithm working")
        logger.info(f"   Generation {result['generation']}: Best fitness {result['best_fitness']:.4f}")
        
        ga.cleanup()
        return True
    except Exception as e:
        logger.error(f"❌ Genetic algorithm test failed: {e}")
        return False

def main():
    """Run all tests."""
    logger.info("🚀 Starting Transcendent Communication System Tests...")
    
    tests = [
        ("Basic Imports", test_basic_imports),
        ("Topic Manager", test_topic_manager),
        ("Neural Networks", test_neural_networks),
        ("Ray Components", test_ray_components),
        ("Genetic Algorithm", test_genetic_algorithm)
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
        logger.info("🎉 All tests passed! System is ready for training.")
        return True
    else:
        logger.error("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
