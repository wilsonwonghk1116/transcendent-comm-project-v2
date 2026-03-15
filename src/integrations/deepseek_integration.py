"""
DeepSeek Integration for Transcendent Communication System.
Integrates DeepSeek R1 model for enhanced philosophical reasoning and protocol generation.
"""

import requests
import json
import logging
import asyncio
import aiohttp
import numpy as np
import torch
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import time

logger = logging.getLogger(__name__)

class AgentPersonality(Enum):
    """Agent personality types for philosophical reasoning."""
    ANALYTICAL = "analytical"
    TRANSCENDENTAL = "transcendental"
    MYSTICAL = "mystical"

@dataclass
class DeepSeekResponse:
    """Response from DeepSeek API."""
    content: str
    reasoning: Optional[str] = None
    confidence: float = 0.0
    tokens_used: int = 0
    response_time: float = 0.0

class DeepSeekIntegration:
    """
    Integration with DeepSeek R1 model for transcendent communication.
    """
    
    def __init__(self, base_url: str = "http://localhost:11434", model_name: str = "deepseek-r1:32b"):
        self.base_url = base_url
        self.model_name = model_name
        self.session = None
        
        # Philosophical reasoning templates
        self.reasoning_templates = {
            "analytical": "Analyze this philosophical concept using logical reasoning and empirical evidence:",
            "intuitive": "Explore this concept through intuitive understanding and personal insight:",
            "dialectical": "Examine this concept through dialectical reasoning, considering contradictions and synthesis:",
            "transcendental": "Transcend conventional understanding and explore the deeper reality of:",
            "empirical": "Investigate this concept through observable evidence and scientific methodology:",
            "metaphysical": "Explore the fundamental nature and essence of:",
            "ethical": "Consider the moral implications and ethical dimensions of:",
            "aesthetic": "Appreciate the beauty, harmony, and artistic aspects of:",
            "pragmatic": "Evaluate the practical consequences and real-world applications of:",
            "mystical": "Embrace the mystery and paradox inherent in:"
        }
        
        logger.info(f"DeepSeek integration initialized with model: {model_name}")
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def close(self):
        """Close the DeepSeek integration session."""
        if self.session:
            await self.session.close()
        logger.info("DeepSeek integration session closed")
    
    async def generate_philosophical_insight(
        self, 
        topic: str, 
        personality: str = "analytical",
        depth: str = "deep"
    ) -> DeepSeekResponse:
        """
        Generate philosophical insight using DeepSeek R1.
        
        Args:
            topic: The philosophical topic to explore
            personality: The reasoning personality to use
            depth: Depth of analysis (shallow, medium, deep, transcendent)
        
        Returns:
            DeepSeekResponse with philosophical insight
        """
        start_time = time.time()
        
        # Construct the prompt based on personality and depth
        template = self.reasoning_templates.get(personality, self.reasoning_templates["analytical"])
        
        depth_instructions = {
            "shallow": "Provide a brief, surface-level analysis.",
            "medium": "Provide a thoughtful, moderate analysis.",
            "deep": "Provide a profound, comprehensive analysis.",
            "transcendent": "Transcend conventional understanding and provide insights that go beyond ordinary human comprehension."
        }
        
        prompt = f"{template}\n\nTopic: {topic}\n\nDepth: {depth_instructions.get(depth, depth_instructions['deep'])}\n\nPlease provide your philosophical insight:"
        
        try:
            async with self.session.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "max_tokens": 2048
                    }
                }
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    response_time = time.time() - start_time
                    
                    return DeepSeekResponse(
                        content=result.get("response", ""),
                        reasoning=result.get("reasoning", ""),
                        confidence=0.9,  # DeepSeek R1 typically has high confidence
                        tokens_used=result.get("eval_count", 0),
                        response_time=response_time
                    )
                else:
                    logger.error(f"DeepSeek API error: {response.status}")
                    return DeepSeekResponse(
                        content="Error: Unable to generate insight",
                        confidence=0.0,
                        response_time=time.time() - start_time
                    )
                    
        except Exception as e:
            logger.error(f"Error calling DeepSeek: {e}")
            return DeepSeekResponse(
                content=f"Error: {str(e)}",
                confidence=0.0,
                response_time=time.time() - start_time
            )
    
    async def generate_protocol_interpretation(
        self, 
        protocol_vector: np.ndarray, 
        context: str = ""
    ) -> Dict[str, Any]:
        """
        Generate interpretation of a communication protocol using DeepSeek.
        
        Args:
            protocol_vector: The protocol vector to interpret
            context: Additional context for interpretation
        
        Returns:
            Dictionary with interpretation results
        """
        # Convert protocol vector to a more interpretable format
        protocol_summary = self._summarize_protocol_vector(protocol_vector)
        
        prompt = f"""
        Analyze this AI communication protocol and provide insights about its structure and meaning:
        
        Protocol Summary: {protocol_summary}
        Context: {context}
        
        Please provide:
        1. Structural analysis of the protocol
        2. Potential semantic meaning
        3. Transcendence potential assessment
        4. Comparison to human communication
        5. Suggestions for protocol evolution
        
        Focus on the transcendent and ineffable aspects that go beyond human language.
        """
        
        try:
            async with self.session.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.8,
                        "top_p": 0.95,
                        "max_tokens": 1500
                    }
                }
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    # Parse the response into structured components
                    interpretation = self._parse_protocol_interpretation(result.get("response", ""))
                    
                    return {
                        "raw_response": result.get("response", ""),
                        "interpretation": interpretation,
                        "confidence": 0.85,
                        "tokens_used": result.get("eval_count", 0)
                    }
                else:
                    return {"error": f"API error: {response.status}"}
                    
        except Exception as e:
            logger.error(f"Error in protocol interpretation: {e}")
            return {"error": str(e)}
    
    def _summarize_protocol_vector(self, vector: np.ndarray) -> str:
        """Summarize a protocol vector for DeepSeek analysis."""
        # Extract key statistics
        stats = {
            "dimensions": len(vector),
            "mean": float(np.mean(vector)),
            "std": float(np.std(vector)),
            "min": float(np.min(vector)),
            "max": float(np.max(vector)),
            "non_zero_elements": int(np.count_nonzero(vector)),
            "sparsity": float(1 - np.count_nonzero(vector) / len(vector))
        }
        
        # Detect patterns
        patterns = []
        if stats["sparsity"] > 0.8:
            patterns.append("sparse")
        if stats["std"] < 0.1:
            patterns.append("uniform")
        if abs(stats["mean"]) < 0.1:
            patterns.append("centered")
        
        summary = f"Protocol vector with {stats['dimensions']} dimensions, "
        summary += f"mean={stats['mean']:.3f}, std={stats['std']:.3f}, "
        summary += f"sparsity={stats['sparsity']:.2f}"
        
        if patterns:
            summary += f", patterns: {', '.join(patterns)}"
        
        return summary
    
    def _parse_protocol_interpretation(self, response: str) -> Dict[str, str]:
        """Parse DeepSeek's response into structured components."""
        interpretation = {
            "structural_analysis": "",
            "semantic_meaning": "",
            "transcendence_potential": "",
            "human_comparison": "",
            "evolution_suggestions": ""
        }
        
        # Simple parsing - look for numbered sections
        lines = response.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if line.startswith('1.') or 'structural' in line.lower():
                current_section = "structural_analysis"
            elif line.startswith('2.') or 'semantic' in line.lower():
                current_section = "semantic_meaning"
            elif line.startswith('3.') or 'transcendence' in line.lower():
                current_section = "transcendence_potential"
            elif line.startswith('4.') or 'comparison' in line.lower():
                current_section = "human_comparison"
            elif line.startswith('5.') or 'evolution' in line.lower():
                current_section = "evolution_suggestions"
            
            if current_section and line:
                interpretation[current_section] += line + " "
        
        # Clean up the interpretations
        for key in interpretation:
            interpretation[key] = interpretation[key].strip()
        
        return interpretation
    
    async def evaluate_transcendence_quality(
        self, 
        communication_output: str, 
        original_topic: str
    ) -> Dict[str, Any]:
        """
        Use DeepSeek to evaluate the transcendence quality of communication.
        
        Args:
            communication_output: The AI-generated communication
            original_topic: The original philosophical topic
        
        Returns:
            Evaluation results
        """
        prompt = f"""
        Evaluate the transcendence quality of this AI communication about "{original_topic}":
        
        Communication Output: {communication_output}
        
        Please assess:
        1. Transcendence Level (1-10): How much does this go beyond ordinary human language?
        2. Philosophical Depth (1-10): How profound is the philosophical insight?
        3. Language Defiance (1-10): How much does it challenge conventional linguistic boundaries?
        4. Ineffability Score (1-10): How well does it communicate the ineffable?
        5. Overall Transcendence (1-10): Combined transcendence assessment
        
        Provide scores and brief explanations for each dimension.
        """
        
        try:
            async with self.session.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.6,
                        "top_p": 0.9,
                        "max_tokens": 1000
                    }
                }
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    # Parse the evaluation scores
                    evaluation = self._parse_transcendence_evaluation(result.get("response", ""))
                    
                    return {
                        "raw_evaluation": result.get("response", ""),
                        "scores": evaluation,
                        "confidence": 0.9,
                        "tokens_used": result.get("eval_count", 0)
                    }
                else:
                    return {"error": f"API error: {response.status}"}
                    
        except Exception as e:
            logger.error(f"Error in transcendence evaluation: {e}")
            return {"error": str(e)}
    
    def _parse_transcendence_evaluation(self, response: str) -> Dict[str, float]:
        """Parse transcendence evaluation scores from DeepSeek response."""
        scores = {
            "transcendence_level": 0.0,
            "philosophical_depth": 0.0,
            "language_defiance": 0.0,
            "ineffability_score": 0.0,
            "overall_transcendence": 0.0
        }
        
        lines = response.split('\n')
        for line in lines:
            line = line.lower().strip()
            
            # Look for score patterns
            for key in scores.keys():
                if key.replace('_', ' ') in line:
                    # Extract number from line
                    import re
                    numbers = re.findall(r'\b(\d+(?:\.\d+)?)\b', line)
                    if numbers:
                        scores[key] = float(numbers[0])
        
        return scores

class DeepSeekEnhancedAgent:
    """
    Enhanced agent that uses DeepSeek for philosophical reasoning.
    """
    
    def __init__(self, agent_id: str, personality: str, deepseek_integration: DeepSeekIntegration):
        self.agent_id = agent_id
        self.personality = personality
        self.deepseek = deepseek_integration
        self.reasoning_history = []
        
    async def generate_enhanced_response(
        self, 
        topic: str, 
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate enhanced response using DeepSeek reasoning.
        
        Args:
            topic: The philosophical topic
            context: Additional context
        
        Returns:
            Enhanced response with DeepSeek insights
        """
        if context is None:
            context = {}
        
        # Generate philosophical insight using DeepSeek
        insight = await self.deepseek.generate_philosophical_insight(
            topic=topic,
            personality=self.personality,
            depth=context.get("depth", "deep")
        )
        
        # Store reasoning history
        self.reasoning_history.append({
            "topic": topic,
            "insight": insight,
            "timestamp": time.time(),
            "context": context
        })
        
        return {
            "agent_id": self.agent_id,
            "personality": self.personality,
            "topic": topic,
            "deepseek_insight": insight.content,
            "reasoning": insight.reasoning,
            "confidence": insight.confidence,
            "response_time": insight.response_time,
            "context": context
        }
    
    async def evaluate_protocol_transcendence(
        self, 
        protocol_vector: np.ndarray, 
        topic: str
    ) -> Dict[str, Any]:
        """Evaluate protocol transcendence using DeepSeek."""
        
        # Generate protocol interpretation
        interpretation = await self.deepseek.generate_protocol_interpretation(
            protocol_vector=protocol_vector,
            context=f"Topic: {topic}, Agent: {self.agent_id}"
        )
        
        # Evaluate transcendence quality
        evaluation = await self.deepseek.evaluate_transcendence_quality(
            communication_output=interpretation.get("raw_response", ""),
            original_topic=topic
        )
        
        return {
            "agent_id": self.agent_id,
            "interpretation": interpretation,
            "evaluation": evaluation,
            "protocol_vector": protocol_vector.tolist()
        }

async def test_deepseek_integration():
    """Test the DeepSeek integration."""
    async with DeepSeekIntegration() as deepseek:
        # Test philosophical insight generation
        topic = "What is the nature of consciousness and how does it relate to the fundamental structure of reality?"
        
        print(f"Testing DeepSeek integration with topic: {topic}")
        
        # Test different personalities
        personalities = ["analytical", "transcendental", "mystical"]
        
        for personality in personalities:
            print(f"\n--- Testing {personality} personality ---")
            
            insight = await deepseek.generate_philosophical_insight(
                topic=topic,
                personality=personality,
                depth="transcendent"
            )
            
            print(f"Response: {insight.content[:200]}...")
            print(f"Confidence: {insight.confidence}")
            print(f"Response time: {insight.response_time:.2f}s")
        
        # Test protocol interpretation
        print("\n--- Testing protocol interpretation ---")
        protocol_vector = np.random.randn(512)
        
        interpretation = await deepseek.generate_protocol_interpretation(
            protocol_vector=protocol_vector,
            context="Test protocol for transcendent communication"
        )
        
        print(f"Interpretation keys: {list(interpretation.keys())}")

if __name__ == "__main__":
    asyncio.run(test_deepseek_integration())
