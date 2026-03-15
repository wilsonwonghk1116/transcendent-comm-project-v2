"""
Comprehensive Test Suite for Enhanced Debate System
"""

import asyncio
import logging
import torch
import time
from typing import Dict, List, Any

# Import our enhanced components
from src.environment.philosophical_debate_env import PhilosophicalDebateEnvironment, CommunicationProtocol
from src.environment.enhanced_philosophical_agents import EnhancedPhilosophicalAgent, PhilosophicalPersonality
from src.environment.topic_manager import TopicManager
from src.integrations.deepseek_integration import DeepSeekIntegration
from src.evolution.communication_protocol_evolution import CommunicationProtocolEvolution
from src.models.sonic_code_generator import SonicCodeGenerator
from enhanced_debate_training import EnhancedDebateTrainer

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnhancedDebateSystemTester:
    """Comprehensive test suite for the enhanced debate system."""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.test_results = {}
        
        logger.info(f"Enhanced Debate System Tester initialized on {self.device}")
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """Run all tests and return comprehensive results."""
        logger.info("🧪 Starting comprehensive enhanced debate system tests...")
        
        test_results = {}
        
        # Test 1: Core Component Tests
        logger.info("📋 Test 1: Core Component Tests")
        test_results["core_components"] = await self._test_core_components()
        
        # Test 2: Agent System Tests
        logger.info("📋 Test 2: Agent System Tests")
        test_results["agent_system"] = await self._test_agent_system()
        
        # Test 3: Debate Environment Tests
        logger.info("📋 Test 3: Debate Environment Tests")
        test_results["debate_environment"] = await self._test_debate_environment()
        
        # Test 4: Communication Evolution Tests
        logger.info("📋 Test 4: Communication Evolution Tests")
        test_results["communication_evolution"] = await self._test_communication_evolution()
        
        # Test 5: Sonic Code System Tests
        logger.info("📋 Test 5: Sonic Code System Tests")
        test_results["sonic_code_system"] = await self._test_sonic_code_system()
        
        # Test 6: Integration Tests
        logger.info("📋 Test 6: Integration Tests")
        test_results["integration"] = await self._test_integration()
        
        # Test 7: Performance Tests
        logger.info("📋 Test 7: Performance Tests")
        test_results["performance"] = await self._test_performance()
        
        # Generate final report
        logger.info("📊 Generating test report...")
        final_report = self._generate_test_report(test_results)
        
        return final_report
    
    async def _test_core_components(self) -> Dict[str, Any]:
        """Test core components initialization."""
        results = {"passed": 0, "failed": 0, "tests": []}
        
        try:
            # Test Topic Manager
            logger.info("  Testing TopicManager...")
            topic_manager = TopicManager(device=str(self.device))
            assert len(topic_manager.topics) == 100, "TopicManager should have 100 topics"
            results["tests"].append({"component": "TopicManager", "status": "PASS", "details": "100 topics loaded"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  TopicManager test failed: {e}")
            results["tests"].append({"component": "TopicManager", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test DeepSeek Integration
            logger.info("  Testing DeepSeek Integration...")
            deepseek_integration = DeepSeekIntegration()
            assert deepseek_integration is not None, "DeepSeek integration should initialize"
            results["tests"].append({"component": "DeepSeek Integration", "status": "PASS", "details": "Integration initialized"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  DeepSeek Integration test failed: {e}")
            results["tests"].append({"component": "DeepSeek Integration", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test Sonic Code Generator
            logger.info("  Testing Sonic Code Generator...")
            sonic_generator = SonicCodeGenerator(device=str(self.device))
            assert sonic_generator is not None, "Sonic generator should initialize"
            
            # Test generating a random sonic code
            random_input = torch.randn(512, device=self.device)
            sonic_code = sonic_generator.forward(random_input)
            assert sonic_code is not None, "Should generate sonic code"
            assert len(sonic_code.frequencies) > 0, "Should have frequencies"
            
            results["tests"].append({"component": "Sonic Code Generator", "status": "PASS", "details": "Generator working"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Sonic Code Generator test failed: {e}")
            results["tests"].append({"component": "Sonic Code Generator", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        return results
    
    async def _test_agent_system(self) -> Dict[str, Any]:
        """Test the enhanced philosophical agent system."""
        results = {"passed": 0, "failed": 0, "tests": []}
        
        try:
            # Test agent initialization
            logger.info("  Testing agent initialization...")
            agent = EnhancedPhilosophicalAgent(
                agent_id="test_agent",
                personality=PhilosophicalPersonality.ANALYTICAL,
                device=str(self.device)
            )
            
            assert agent.agent_id == "test_agent", "Agent ID should be set"
            assert agent.personality == PhilosophicalPersonality.ANALYTICAL, "Personality should be set"
            assert agent.belief_system is not None, "Belief system should be initialized"
            
            results["tests"].append({"component": "Agent Initialization", "status": "PASS", "details": "Agent created successfully"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Agent initialization test failed: {e}")
            results["tests"].append({"component": "Agent Initialization", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test agent response generation
            logger.info("  Testing agent response generation...")
            agent = EnhancedPhilosophicalAgent(
                agent_id="test_agent_2",
                personality=PhilosophicalPersonality.TRANSCENDENTAL,
                device=str(self.device)
            )
            
            # Test text response generation
            context = {
                "topic": "What is consciousness?",
                "phase": "opening",
                "personality": "transcendental",
                "belief_system": agent.belief_system,
                "argument_style": agent.argument_style
            }
            
            response = await agent._generate_text_response(context, "opening")
            assert response is not None, "Should generate response"
            assert isinstance(response, str), "Response should be string"
            assert len(response) > 0, "Response should not be empty"
            
            results["tests"].append({"component": "Agent Response Generation", "status": "PASS", "details": "Response generated"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Agent response generation test failed: {e}")
            results["tests"].append({"component": "Agent Response Generation", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test protocol evolution
            logger.info("  Testing agent protocol evolution...")
            agent = EnhancedPhilosophicalAgent(
                agent_id="test_agent_3",
                personality=PhilosophicalPersonality.MYSTICAL,
                device=str(self.device)
            )
            
            original_protocol = agent.current_protocol
            await agent.on_protocol_evolution(CommunicationProtocol.VECTOR_EMBEDDING)
            
            assert agent.current_protocol == CommunicationProtocol.VECTOR_EMBEDDING, "Protocol should evolve"
            assert len(agent.protocol_history) > 1, "Protocol history should be updated"
            
            results["tests"].append({"component": "Agent Protocol Evolution", "status": "PASS", "details": "Protocol evolved"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Agent protocol evolution test failed: {e}")
            results["tests"].append({"component": "Agent Protocol Evolution", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        return results
    
    async def _test_debate_environment(self) -> Dict[str, Any]:
        """Test the philosophical debate environment."""
        results = {"passed": 0, "failed": 0, "tests": []}
        
        try:
            # Test debate environment initialization
            logger.info("  Testing debate environment initialization...")
            debate_env = PhilosophicalDebateEnvironment(device=str(self.device))
            
            assert debate_env is not None, "Debate environment should initialize"
            assert len(debate_env.agents) == 0, "Should start with no agents"
            
            results["tests"].append({"component": "Debate Environment Init", "status": "PASS", "details": "Environment initialized"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Debate environment initialization test failed: {e}")
            results["tests"].append({"component": "Debate Environment Init", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test agent registration
            logger.info("  Testing agent registration...")
            debate_env = PhilosophicalDebateEnvironment(device=str(self.device))
            agent = EnhancedPhilosophicalAgent(
                agent_id="test_agent",
                personality=PhilosophicalPersonality.ANALYTICAL,
                device=str(self.device)
            )
            
            debate_env.register_agent("test_agent", agent)
            
            assert "test_agent" in debate_env.agents, "Agent should be registered"
            assert debate_env.get_agent_protocol("test_agent") == CommunicationProtocol.HUMAN_LANGUAGE, "Should start with human language"
            
            results["tests"].append({"component": "Agent Registration", "status": "PASS", "details": "Agent registered"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Agent registration test failed: {e}")
            results["tests"].append({"component": "Agent Registration", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        return results
    
    async def _test_communication_evolution(self) -> Dict[str, Any]:
        """Test communication protocol evolution system."""
        results = {"passed": 0, "failed": 0, "tests": []}
        
        try:
            # Test evolution system initialization
            logger.info("  Testing communication evolution initialization...")
            evolution_system = CommunicationProtocolEvolution(device=str(self.device))
            
            assert evolution_system is not None, "Evolution system should initialize"
            assert evolution_system.evolution_thresholds is not None, "Should have thresholds"
            
            results["tests"].append({"component": "Evolution System Init", "status": "PASS", "details": "System initialized"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Evolution system initialization test failed: {e}")
            results["tests"].append({"component": "Evolution System Init", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test evolution trigger analysis
            logger.info("  Testing evolution trigger analysis...")
            evolution_system = CommunicationProtocolEvolution(device=str(self.device))
            
            # Create mock debate moves
            from src.environment.philosophical_debate_env import DebateMove, DebatePhase
            
            moves = [
                DebateMove(
                    agent_id="test_agent",
                    phase=DebatePhase.OPENING,
                    content="Test content",
                    protocol=CommunicationProtocol.HUMAN_LANGUAGE,
                    timestamp=time.time(),
                    communication_efficiency=0.2,  # Low efficiency
                    transcendence_score=0.1
                ),
                DebateMove(
                    agent_id="test_agent",
                    phase=DebatePhase.ARGUMENT,
                    content="Test content 2",
                    protocol=CommunicationProtocol.HUMAN_LANGUAGE,
                    timestamp=time.time(),
                    communication_efficiency=0.25,  # Still low
                    transcendence_score=0.1
                )
            ]
            
            trigger = evolution_system.analyze_debate_for_evolution(moves, "test_agent")
            
            assert trigger is not None, "Should detect evolution trigger"
            assert trigger.value == "low_efficiency", "Should detect low efficiency trigger"
            
            results["tests"].append({"component": "Evolution Trigger Analysis", "status": "PASS", "details": "Trigger detected"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Evolution trigger analysis test failed: {e}")
            results["tests"].append({"component": "Evolution Trigger Analysis", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        return results
    
    async def _test_sonic_code_system(self) -> Dict[str, Any]:
        """Test the sonic code generation system."""
        results = {"passed": 0, "failed": 0, "tests": []}
        
        try:
            # Test sonic code generation
            logger.info("  Testing sonic code generation...")
            sonic_generator = SonicCodeGenerator(device=str(self.device))
            
            # Generate random sonic code
            random_input = torch.randn(512, device=self.device)
            sonic_code = sonic_generator.forward(random_input)
            
            assert sonic_code is not None, "Should generate sonic code"
            assert len(sonic_code.frequencies) > 0, "Should have frequencies"
            assert len(sonic_code.harmonics) >= 0, "Should have harmonics"
            assert len(sonic_code.temporal_patterns) > 0, "Should have temporal patterns"
            assert sonic_code.transcendence_level > 0, "Should have transcendence level"
            
            results["tests"].append({"component": "Sonic Code Generation", "status": "PASS", "details": "Code generated"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Sonic code generation test failed: {e}")
            results["tests"].append({"component": "Sonic Code Generation", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test sonic code evaluation
            logger.info("  Testing sonic code evaluation...")
            sonic_generator = SonicCodeGenerator(device=str(self.device))
            
            random_input = torch.randn(512, device=self.device)
            sonic_code = sonic_generator.forward(random_input)
            
            metrics = sonic_generator.evaluate_sonic_code(sonic_code)
            
            assert "overall_effectiveness" in metrics, "Should have overall effectiveness"
            assert "transcendence_level" in metrics, "Should have transcendence level"
            assert metrics["overall_effectiveness"] >= 0, "Effectiveness should be non-negative"
            
            results["tests"].append({"component": "Sonic Code Evaluation", "status": "PASS", "details": "Evaluation working"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Sonic code evaluation test failed: {e}")
            results["tests"].append({"component": "Sonic Code Evaluation", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        return results
    
    async def _test_integration(self) -> Dict[str, Any]:
        """Test integration between components."""
        results = {"passed": 0, "failed": 0, "tests": []}
        
        try:
            # Test enhanced debate trainer initialization
            logger.info("  Testing enhanced debate trainer initialization...")
            trainer = EnhancedDebateTrainer(device=str(self.device))
            
            assert trainer is not None, "Trainer should initialize"
            assert trainer.device == self.device, "Should use correct device"
            assert len(trainer.agent_personalities) == 10, "Should have 10 personality types"
            
            results["tests"].append({"component": "Enhanced Debate Trainer", "status": "PASS", "details": "Trainer initialized"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Enhanced debate trainer test failed: {e}")
            results["tests"].append({"component": "Enhanced Debate Trainer", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test component setup
            logger.info("  Testing component setup...")
            trainer = EnhancedDebateTrainer(device=str(self.device))
            
            # Test setup without full initialization (to avoid DeepSeek calls)
            trainer.debate_environment = PhilosophicalDebateEnvironment(device=str(self.device))
            trainer.topic_manager = TopicManager(device=str(self.device))
            trainer.protocol_evolution = CommunicationProtocolEvolution(device=str(self.device))
            trainer.sonic_generator = SonicCodeGenerator(device=str(self.device))
            
            assert trainer.debate_environment is not None, "Debate environment should be set"
            assert trainer.topic_manager is not None, "Topic manager should be set"
            assert trainer.protocol_evolution is not None, "Protocol evolution should be set"
            assert trainer.sonic_generator is not None, "Sonic generator should be set"
            
            results["tests"].append({"component": "Component Setup", "status": "PASS", "details": "Components setup"})
            results["passed"] += 1
            
        except Exception as e:
            logger.error(f"  Component setup test failed: {e}")
            results["tests"].append({"component": "Component Setup", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        return results
    
    async def _test_performance(self) -> Dict[str, Any]:
        """Test system performance."""
        results = {"passed": 0, "failed": 0, "tests": []}
        
        try:
            # Test GPU utilization
            logger.info("  Testing GPU utilization...")
            if torch.cuda.is_available():
                # Test tensor operations
                start_time = time.time()
                large_tensor = torch.randn(1000, 1000, device=self.device)
                result = torch.matmul(large_tensor, large_tensor.T)
                end_time = time.time()
                
                gpu_time = end_time - start_time
                assert gpu_time < 1.0, f"GPU operations should be fast, took {gpu_time:.2f}s"
                
                results["tests"].append({"component": "GPU Performance", "status": "PASS", "details": f"GPU operations in {gpu_time:.2f}s"})
                results["passed"] += 1
            else:
                results["tests"].append({"component": "GPU Performance", "status": "SKIP", "details": "CUDA not available"})
                
        except Exception as e:
            logger.error(f"  GPU performance test failed: {e}")
            results["tests"].append({"component": "GPU Performance", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        try:
            # Test memory usage
            logger.info("  Testing memory usage...")
            if torch.cuda.is_available():
                initial_memory = torch.cuda.memory_allocated()
                
                # Create some tensors
                tensors = [torch.randn(100, 100, device=self.device) for _ in range(10)]
                
                peak_memory = torch.cuda.max_memory_allocated()
                memory_increase = peak_memory - initial_memory
                
                # Should not use excessive memory
                assert memory_increase < 100 * 1024 * 1024, f"Memory usage too high: {memory_increase / 1024 / 1024:.1f}MB"
                
                # Clean up
                del tensors
                torch.cuda.empty_cache()
                
                results["tests"].append({"component": "Memory Usage", "status": "PASS", "details": f"Memory increase: {memory_increase / 1024 / 1024:.1f}MB"})
                results["passed"] += 1
            else:
                results["tests"].append({"component": "Memory Usage", "status": "SKIP", "details": "CUDA not available"})
                
        except Exception as e:
            logger.error(f"  Memory usage test failed: {e}")
            results["tests"].append({"component": "Memory Usage", "status": "FAIL", "details": str(e)})
            results["failed"] += 1
        
        return results
    
    def _generate_test_report(self, test_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive test report."""
        total_passed = sum(result["passed"] for result in test_results.values())
        total_failed = sum(result["failed"] for result in test_results.values())
        total_tests = total_passed + total_failed
        
        success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0
        
        report = {
            "test_summary": {
                "total_tests": total_tests,
                "passed": total_passed,
                "failed": total_failed,
                "success_rate": success_rate,
                "timestamp": time.time()
            },
            "detailed_results": test_results,
            "system_info": {
                "device": str(self.device),
                "cuda_available": torch.cuda.is_available(),
                "pytorch_version": torch.__version__
            },
            "recommendations": self._generate_recommendations(test_results)
        }
        
        return report
    
    def _generate_recommendations(self, test_results: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on test results."""
        recommendations = []
        
        total_failed = sum(result["failed"] for result in test_results.values())
        
        if total_failed == 0:
            recommendations.append("🎉 All tests passed! The enhanced debate system is ready for training.")
        else:
            recommendations.append(f"⚠️ {total_failed} tests failed. Review failed components before training.")
            
            for category, results in test_results.items():
                if results["failed"] > 0:
                    recommendations.append(f"Fix {category} issues: {results['failed']} failed tests")
        
        # System-specific recommendations
        if not torch.cuda.is_available():
            recommendations.append("💡 CUDA not available. Consider using GPU for better performance.")
        
        return recommendations

async def main():
    """Main test function."""
    logger.info("🚀 Starting Enhanced Debate System Tests")
    
    tester = EnhancedDebateSystemTester()
    
    try:
        # Run all tests
        test_report = await tester.run_all_tests()
        
        # Print summary
        summary = test_report["test_summary"]
        logger.info("=" * 60)
        logger.info("🧪 ENHANCED DEBATE SYSTEM TEST RESULTS")
        logger.info("=" * 60)
        logger.info(f"Total Tests: {summary['total_tests']}")
        logger.info(f"Passed: {summary['passed']} ✅")
        logger.info(f"Failed: {summary['failed']} ❌")
        logger.info(f"Success Rate: {summary['success_rate']:.1f}%")
        logger.info("=" * 60)
        
        # Print recommendations
        recommendations = test_report["recommendations"]
        logger.info("📋 RECOMMENDATIONS:")
        for rec in recommendations:
            logger.info(f"  {rec}")
        
        # Save report
        import json
        with open("enhanced_debate_test_report.json", "w") as f:
            json.dump(test_report, f, indent=2, default=str)
        
        logger.info("📄 Test report saved: enhanced_debate_test_report.json")
        
        if summary["failed"] == 0:
            logger.info("🎉 All tests passed! Enhanced debate system is ready!")
            return True
        else:
            logger.warning(f"⚠️ {summary['failed']} tests failed. Please fix issues before training.")
            return False
            
    except Exception as e:
        logger.error(f"Test suite failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
