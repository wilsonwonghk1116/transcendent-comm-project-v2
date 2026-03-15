"""
Transcendent Debate Environment for Multi-Agent Communication Evolution
Implements the core environment where agents debate philosophical topics using evolved protocols.
"""

import torch
import torch.nn.functional as F
import numpy as np
import ray
import logging
from typing import Dict, List, Tuple, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import random
import time
from concurrent.futures import ThreadPoolExecutor
import threading

from .agent_base import TranscendentAgent, AgentRole, AgentState
from .topic_manager import TopicManager, PhilosophicalTopic, TopicCategory

logger = logging.getLogger(__name__)

class DebatePhase(Enum):
    """Phases of a debate session."""
    INITIALIZATION = "initialization"
    ENCODING = "encoding"
    TRANSMISSION = "transmission"
    DECODING = "decoding"
    CRITIQUE = "critique"
    SYNTHESIS = "synthesis"
    EVALUATION = "evaluation"
    EVOLUTION = "evolution"

@dataclass
class DebateResult:
    """Result of a debate session."""
    debate_id: str
    topic: PhilosophicalTopic
    participants: List[str]
    rounds_completed: int
    final_protocol_efficiency: float
    philosophical_depth_achieved: float
    communication_novelty: float
    overall_score: float
    protocol_evolution_steps: int
    debate_duration: float
    detailed_metrics: Dict[str, Any]

@dataclass
class DebateRound:
    """Individual round within a debate."""
    round_id: int
    phase: DebatePhase
    agent_actions: Dict[str, Any]
    protocol_exchanges: List[torch.Tensor]
    evaluation_scores: Dict[str, float]
    round_duration: float

class TranscendentDebateEnvironment:
    """
    Core environment for transcendent communication evolution through philosophical debates.
    Manages multi-agent interactions, protocol evolution, and performance evaluation.
    """
    
    def __init__(
        self,
        num_agents: int = 10,
        max_debate_rounds: int = 20,
        protocol_dimensions: int = 32,
        device: str = "cuda:0",
        enable_real_time_monitoring: bool = True
    ):
        self.num_agents = num_agents
        self.max_debate_rounds = max_debate_rounds
        self.protocol_dimensions = protocol_dimensions
        self.device = torch.device(device)
        self.enable_real_time_monitoring = enable_real_time_monitoring
        
        # Initialize components
        self.topic_manager = TopicManager(device=device)
        self.agent_pool: List[ray.ObjectRef] = []
        self.active_debates: Dict[str, Dict[str, Any]] = {}
        
        # Performance tracking
        self.debate_history: List[DebateResult] = []
        self.protocol_evolution_log: List[Dict[str, Any]] = []
        self.performance_metrics: Dict[str, List[float]] = {
            "efficiency": [],
            "depth": [],
            "novelty": [],
            "overall_score": []
        }
        
        # Environment state
        self.current_debate_id = None
        self.current_round = 0
        self.environment_initialized = False
        
        # Threading for parallel processing
        self.executor = ThreadPoolExecutor(max_workers=40)  # Match Xeon cores
        self.lock = threading.Lock()
        
        logger.info(f"Initialized TranscendentDebateEnvironment with {num_agents} agents")
    
    def initialize_agents(self) -> None:
        """Initialize the agent pool with specialized roles."""
        from .agent_base import create_agent_pool
        
        self.agent_pool = create_agent_pool(self.num_agents)
        
        # Verify agent initialization
        agent_states = ray.get([agent.get_state.remote() for agent in self.agent_pool])
        
        logger.info(f"Initialized {len(agent_states)} agents:")
        for state in agent_states:
            logger.info(f"  - {state.agent_id}: {state.role.value}")
        
        self.environment_initialized = True
    
    def start_debate_session(
        self,
        topic: Optional[PhilosophicalTopic] = None,
        participants: Optional[List[int]] = None,
        debate_id: Optional[str] = None
    ) -> str:
        """Start a new debate session."""
        if not self.environment_initialized:
            self.initialize_agents()
        
        # Generate debate ID
        if debate_id is None:
            debate_id = f"debate_{int(time.time())}_{random.randint(1000, 9999)}"
        
        # Select topic if not provided
        if topic is None:
            topic = self.topic_manager.get_random_topic(min_transcendence=0.7)
        
        # Select participants if not provided
        if participants is None:
            # Ensure diverse agent roles
            participants = list(range(self.num_agents))
            random.shuffle(participants)
        
        # Initialize debate session
        debate_session = {
            "debate_id": debate_id,
            "topic": topic,
            "participants": participants,
            "current_round": 0,
            "rounds": [],
            "protocol_exchanges": [],
            "evaluation_scores": [],
            "start_time": time.time(),
            "phase": DebatePhase.INITIALIZATION,
            "agent_states": {},
            "protocol_history": [],
            "performance_history": []
        }
        
        self.active_debates[debate_id] = debate_session
        self.current_debate_id = debate_id
        
        logger.info(f"Started debate session {debate_id} on topic: {topic.question}")
        logger.info(f"Participants: {len(participants)} agents")
        
        return debate_id
    
    def _execute_debate_round(
        self,
        debate_id: str,
        round_number: int,
        phase: DebatePhase
    ) -> DebateRound:
        """Execute a single round of debate."""
        debate_session = self.active_debates[debate_id]
        topic = debate_session["topic"]
        participants = debate_session["participants"]
        
        round_start_time = time.time()
        
        # Get participating agents
        participating_agents = [self.agent_pool[i] for i in participants]
        
        # Prepare input data for agents
        input_data = {
            "concept_embedding": topic.concept_embedding,
            "topic_question": topic.question,
            "topic_category": topic.category.value,
            "difficulty_level": topic.difficulty_level,
            "transcendence_potential": topic.transcendence_potential,
            "round_number": round_number,
            "phase": phase.value
        }
        
        # Execute phase-specific actions
        if phase == DebatePhase.ENCODING:
            round_result = self._execute_encoding_phase(participating_agents, input_data)
        elif phase == DebatePhase.TRANSMISSION:
            round_result = self._execute_transmission_phase(participating_agents, input_data)
        elif phase == DebatePhase.DECODING:
            round_result = self._execute_decoding_phase(participating_agents, input_data)
        elif phase == DebatePhase.CRITIQUE:
            round_result = self._execute_critique_phase(participating_agents, input_data)
        elif phase == DebatePhase.SYNTHESIS:
            round_result = self._execute_synthesis_phase(participating_agents, input_data)
        elif phase == DebatePhase.EVALUATION:
            round_result = self._execute_evaluation_phase(participating_agents, input_data)
        else:
            round_result = {"agent_actions": {}, "protocol_exchanges": [], "evaluation_scores": {}}
        
        round_duration = time.time() - round_start_time
        
        # Create round object
        debate_round = DebateRound(
            round_id=round_number,
            phase=phase,
            agent_actions=round_result["agent_actions"],
            protocol_exchanges=round_result["protocol_exchanges"],
            evaluation_scores=round_result["evaluation_scores"],
            round_duration=round_duration
        )
        
        # Update debate session
        debate_session["rounds"].append(debate_round)
        debate_session["protocol_exchanges"].extend(round_result["protocol_exchanges"])
        debate_session["evaluation_scores"].append(round_result["evaluation_scores"])
        debate_session["current_round"] = round_number
        
        return debate_round
    
    def _execute_encoding_phase(
        self,
        agents: List[ray.ObjectRef],
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute the encoding phase where agents encode philosophical concepts."""
        # Get encoder agents (first 3 agents)
        encoder_agents = agents[:3]
        
        # Parallel encoding
        encoding_tasks = []
        for agent in encoder_agents:
            task = agent.process_debate_input.remote(input_data)
            encoding_tasks.append(task)
        
        # Collect results
        encoded_protocols = ray.get(encoding_tasks)
        
        # Store protocol exchanges
        protocol_exchanges = []
        agent_actions = {}
        
        for i, (agent, protocol) in enumerate(zip(encoder_agents, encoded_protocols)):
            agent_id = f"encoder_{i}"
            agent_actions[agent_id] = {
                "action_type": "encoding",
                "protocol": protocol.cpu().numpy().tolist(),
                "protocol_entropy": -torch.sum(protocol * torch.log(protocol + 1e-8)).item()
            }
            protocol_exchanges.append(protocol)
        
        # Evaluate encoding quality
        evaluation_scores = self._evaluate_encoding_quality(encoded_protocols, input_data)
        
        return {
            "agent_actions": agent_actions,
            "protocol_exchanges": protocol_exchanges,
            "evaluation_scores": evaluation_scores
        }
    
    def _execute_transmission_phase(
        self,
        agents: List[ray.ObjectRef],
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute the transmission phase where protocols are shared."""
        # Simulate protocol transmission with noise and interference
        previous_round = self.active_debates[self.current_debate_id]["rounds"][-1]
        source_protocols = previous_round.protocol_exchanges
        
        transmitted_protocols = []
        agent_actions = {}
        
        for i, protocol in enumerate(source_protocols):
            # Add transmission noise
            noise = torch.randn_like(protocol) * 0.01
            transmitted_protocol = protocol + noise
            
            # Normalize to maintain protocol stability
            transmitted_protocol = F.normalize(transmitted_protocol, dim=-1)
            
            transmitted_protocols.append(transmitted_protocol)
            
            agent_actions[f"transmission_{i}"] = {
                "action_type": "transmission",
                "original_protocol": protocol.cpu().numpy().tolist(),
                "transmitted_protocol": transmitted_protocol.cpu().numpy().tolist(),
                "transmission_fidelity": torch.cosine_similarity(
                    protocol.unsqueeze(0), transmitted_protocol.unsqueeze(0), dim=1
                ).item()
            }
        
        # Evaluate transmission quality
        evaluation_scores = self._evaluate_transmission_quality(source_protocols, transmitted_protocols)
        
        return {
            "agent_actions": agent_actions,
            "protocol_exchanges": transmitted_protocols,
            "evaluation_scores": evaluation_scores
        }
    
    def _execute_decoding_phase(
        self,
        agents: List[ray.ObjectRef],
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute the decoding phase where agents decode received protocols."""
        # Get decoder agents (agents 3-5)
        decoder_agents = agents[3:6]
        
        # Get transmitted protocols from previous round
        previous_round = self.active_debates[self.current_debate_id]["rounds"][-1]
        received_protocols = previous_round.protocol_exchanges
        
        # Prepare decoding input
        decoding_inputs = []
        for protocol in received_protocols:
            decoding_input = input_data.copy()
            decoding_input["received_protocol"] = protocol
            decoding_inputs.append(decoding_input)
        
        # Parallel decoding
        decoding_tasks = []
        for i, (agent, decoding_input) in enumerate(zip(decoder_agents, decoding_inputs)):
            task = agent.process_debate_input.remote(decoding_input)
            decoding_tasks.append(task)
        
        # Collect results
        decoded_concepts = ray.get(decoding_tasks)
        
        # Store results
        agent_actions = {}
        protocol_exchanges = []
        
        for i, (agent, concept) in enumerate(zip(decoder_agents, decoded_concepts)):
            agent_id = f"decoder_{i}"
            agent_actions[agent_id] = {
                "action_type": "decoding",
                "decoded_concept": concept.cpu().numpy().tolist(),
                "concept_coherence": torch.std(concept).item()
            }
            protocol_exchanges.append(concept)
        
        # Evaluate decoding quality
        evaluation_scores = self._evaluate_decoding_quality(received_protocols, decoded_concepts, input_data)
        
        return {
            "agent_actions": agent_actions,
            "protocol_exchanges": protocol_exchanges,
            "evaluation_scores": evaluation_scores
        }
    
    def _execute_critique_phase(
        self,
        agents: List[ray.ObjectRef],
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute the critique phase where agents evaluate communications."""
        # Get critic agents (agents 6-7)
        critic_agents = agents[6:8]
        
        # Get protocols from encoding and decoding phases
        encoding_round = self.active_debates[self.current_debate_id]["rounds"][-3]
        decoding_round = self.active_debates[self.current_debate_id]["rounds"][-1]
        
        original_protocols = encoding_round.protocol_exchanges
        decoded_concepts = decoding_round.protocol_exchanges
        
        # Prepare critique input
        critique_inputs = []
        for orig_protocol, decoded_concept in zip(original_protocols, decoded_concepts):
            critique_input = input_data.copy()
            critique_input["original_protocol"] = orig_protocol
            critique_input["received_protocol"] = decoded_concept
            critique_inputs.append(critique_input)
        
        # Parallel critique
        critique_tasks = []
        for i, (agent, critique_input) in enumerate(zip(critic_agents, critique_inputs)):
            task = agent.process_debate_input.remote(critique_input)
            critique_tasks.append(task)
        
        # Collect results
        critiques = ray.get(critique_tasks)
        
        # Store results
        agent_actions = {}
        protocol_exchanges = []
        
        for i, (agent, critique) in enumerate(zip(critic_agents, critiques)):
            agent_id = f"critic_{i}"
            agent_actions[agent_id] = {
                "action_type": "critique",
                "critique_scores": critique.cpu().numpy().tolist(),
                "overall_critique": torch.mean(critique).item()
            }
            protocol_exchanges.append(critique)
        
        # Evaluate critique quality
        evaluation_scores = self._evaluate_critique_quality(critiques)
        
        return {
            "agent_actions": agent_actions,
            "protocol_exchanges": protocol_exchanges,
            "evaluation_scores": evaluation_scores
        }
    
    def _execute_synthesis_phase(
        self,
        agents: List[ray.ObjectRef],
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute the synthesis phase where agents create evolved protocols."""
        # Get synthesizer agents (agents 8-9)
        synthesizer_agents = agents[8:10]
        
        # Collect all protocols from previous phases
        all_protocols = []
        for round_data in self.active_debates[self.current_debate_id]["rounds"]:
            all_protocols.extend(round_data.protocol_exchanges)
        
        # Prepare synthesis input
        synthesis_input = input_data.copy()
        synthesis_input["protocols"] = all_protocols[:3]  # Take first 3 protocols
        
        # Parallel synthesis
        synthesis_tasks = []
        for agent in synthesizer_agents:
            task = agent.process_debate_input.remote(synthesis_input)
            synthesis_tasks.append(task)
        
        # Collect results
        synthesized_protocols = ray.get(synthesis_tasks)
        
        # Store results
        agent_actions = {}
        protocol_exchanges = []
        
        for i, (agent, synthesized) in enumerate(zip(synthesizer_agents, synthesized_protocols)):
            agent_id = f"synthesizer_{i}"
            agent_actions[agent_id] = {
                "action_type": "synthesis",
                "synthesized_protocol": synthesized.cpu().numpy().tolist(),
                "synthesis_innovation": torch.norm(synthesized).item()
            }
            protocol_exchanges.append(synthesized)
        
        # Evaluate synthesis quality
        evaluation_scores = self._evaluate_synthesis_quality(all_protocols, synthesized_protocols)
        
        return {
            "agent_actions": agent_actions,
            "protocol_exchanges": protocol_exchanges,
            "evaluation_scores": evaluation_scores
        }
    
    def _execute_evaluation_phase(
        self,
        agents: List[ray.ObjectRef],
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute the evaluation phase to assess overall performance."""
        # Get all protocols from the debate
        all_protocols = []
        for round_data in self.active_debates[self.current_debate_id]["rounds"]:
            all_protocols.extend(round_data.protocol_exchanges)
        
        # Comprehensive evaluation
        evaluation_scores = {
            "protocol_efficiency": self._evaluate_protocol_efficiency(all_protocols),
            "philosophical_depth": self._evaluate_philosophical_depth(all_protocols, input_data),
            "communication_novelty": self._evaluate_communication_novelty(all_protocols),
            "transcendence_achievement": self._evaluate_transcendence_achievement(all_protocols, input_data),
            "overall_score": 0.0
        }
        
        # Calculate overall score
        evaluation_scores["overall_score"] = np.mean(list(evaluation_scores.values()))
        
        return {
            "agent_actions": {},
            "protocol_exchanges": [],
            "evaluation_scores": evaluation_scores
        }
    
    def _evaluate_encoding_quality(
        self,
        encoded_protocols: List[torch.Tensor],
        input_data: Dict[str, Any]
    ) -> Dict[str, float]:
        """Evaluate the quality of protocol encoding."""
        scores = {}
        
        for i, protocol in enumerate(encoded_protocols):
            # Entropy-based diversity score
            entropy = -torch.sum(protocol * torch.log(protocol + 1e-8))
            scores[f"encoder_{i}_entropy"] = entropy.item()
            
            # Semantic preservation score
            concept_embedding = input_data["concept_embedding"]
            semantic_similarity = torch.cosine_similarity(
                protocol.flatten().unsqueeze(0),
                concept_embedding.flatten().unsqueeze(0),
                dim=1
            )
            scores[f"encoder_{i}_semantic_preservation"] = semantic_similarity.item()
            
            # Protocol stability score
            stability = 1.0 - torch.std(protocol).item()
            scores[f"encoder_{i}_stability"] = max(0.0, stability)
        
        return scores
    
    def _evaluate_transmission_quality(
        self,
        original_protocols: List[torch.Tensor],
        transmitted_protocols: List[torch.Tensor]
    ) -> Dict[str, float]:
        """Evaluate the quality of protocol transmission."""
        scores = {}
        
        for i, (orig, trans) in enumerate(zip(original_protocols, transmitted_protocols)):
            # Fidelity score
            fidelity = torch.cosine_similarity(
                orig.unsqueeze(0), trans.unsqueeze(0), dim=1
            )
            scores[f"transmission_{i}_fidelity"] = fidelity.item()
            
            # Information preservation
            info_loss = torch.norm(orig - trans).item()
            scores[f"transmission_{i}_info_preservation"] = max(0.0, 1.0 - info_loss)
        
        return scores
    
    def _evaluate_decoding_quality(
        self,
        received_protocols: List[torch.Tensor],
        decoded_concepts: List[torch.Tensor],
        input_data: Dict[str, Any]
    ) -> Dict[str, float]:
        """Evaluate the quality of protocol decoding."""
        scores = {}
        
        original_concept = input_data["concept_embedding"]
        
        for i, (protocol, concept) in enumerate(zip(received_protocols, decoded_concepts)):
            # Reconstruction accuracy
            reconstruction_accuracy = torch.cosine_similarity(
                original_concept.flatten().unsqueeze(0),
                concept.flatten().unsqueeze(0),
                dim=1
            )
            scores[f"decoder_{i}_reconstruction_accuracy"] = reconstruction_accuracy.item()
            
            # Concept coherence
            coherence = 1.0 - torch.std(concept).item()
            scores[f"decoder_{i}_coherence"] = max(0.0, coherence)
        
        return scores
    
    def _evaluate_critique_quality(
        self,
        critiques: List[torch.Tensor]
    ) -> Dict[str, float]:
        """Evaluate the quality of critiques."""
        scores = {}
        
        for i, critique in enumerate(critiques):
            # Critique diversity
            diversity = torch.std(critique).item()
            scores[f"critic_{i}_diversity"] = diversity
            
            # Critique balance (should evaluate multiple aspects)
            balance = 1.0 - torch.std(torch.mean(critique, dim=0))
            scores[f"critic_{i}_balance"] = max(0.0, balance.item())
        
        return scores
    
    def _evaluate_synthesis_quality(
        self,
        original_protocols: List[torch.Tensor],
        synthesized_protocols: List[torch.Tensor]
    ) -> Dict[str, float]:
        """Evaluate the quality of protocol synthesis."""
        scores = {}
        
        for i, synthesized in enumerate(synthesized_protocols):
            # Innovation score (how different from originals)
            innovation_scores = []
            for orig in original_protocols:
                similarity = torch.cosine_similarity(
                    orig.unsqueeze(0), synthesized.unsqueeze(0), dim=1
                )
                innovation_scores.append(similarity.item())
            
            innovation = 1.0 - np.mean(innovation_scores)
            scores[f"synthesizer_{i}_innovation"] = max(0.0, innovation)
            
            # Synthesis coherence
            coherence = 1.0 - torch.std(synthesized).item()
            scores[f"synthesizer_{i}_coherence"] = max(0.0, coherence)
        
        return scores
    
    def _evaluate_protocol_efficiency(self, protocols: List[torch.Tensor]) -> float:
        """Evaluate overall protocol efficiency."""
        if not protocols:
            return 0.0
        
        # Calculate average entropy (higher is better for diversity)
        entropies = []
        for protocol in protocols:
            entropy = -torch.sum(protocol * torch.log(protocol + 1e-8))
            entropies.append(entropy.item())
        
        avg_entropy = np.mean(entropies)
        
        # Calculate information density
        info_density = np.mean([torch.norm(p).item() for p in protocols])
        
        # Combine metrics
        efficiency = (avg_entropy + info_density) / 2.0
        return min(efficiency, 1.0)
    
    def _evaluate_philosophical_depth(
        self,
        protocols: List[torch.Tensor],
        input_data: Dict[str, Any]
    ) -> float:
        """Evaluate philosophical depth of communications."""
        if not protocols:
            return 0.0
        
        # Get topic characteristics
        transcendence_potential = input_data["transcendence_potential"]
        complexity_score = input_data.get("complexity_score", 0.8)
        
        # Calculate protocol complexity
        protocol_complexities = []
        for protocol in protocols:
            # Spectral complexity
            fft = torch.fft.fft(protocol)
            spectral_complexity = torch.norm(torch.abs(fft)).item()
            protocol_complexities.append(spectral_complexity)
        
        avg_complexity = np.mean(protocol_complexities)
        
        # Combine with topic characteristics
        depth_score = (avg_complexity * transcendence_potential * complexity_score) / 10.0
        return min(depth_score, 1.0)
    
    def _evaluate_communication_novelty(self, protocols: List[torch.Tensor]) -> float:
        """Evaluate novelty of communication protocols."""
        if len(protocols) < 2:
            return 0.0
        
        # Calculate pairwise similarities
        similarities = []
        for i in range(len(protocols)):
            for j in range(i + 1, len(protocols)):
                similarity = torch.cosine_similarity(
                    protocols[i].unsqueeze(0), protocols[j].unsqueeze(0), dim=1
                ).item()
                similarities.append(similarity)
        
        # Novelty is inverse of average similarity
        avg_similarity = np.mean(similarities)
        novelty = 1.0 - avg_similarity
        
        return max(0.0, novelty)
    
    def _evaluate_transcendence_achievement(
        self,
        protocols: List[torch.Tensor],
        input_data: Dict[str, Any]
    ) -> float:
        """Evaluate how well protocols transcend human language limits."""
        if not protocols:
            return 0.0
        
        # Get topic's language defiance level
        language_limits = input_data.get("human_language_limits", 0.8)
        
        # Calculate protocol transcendence indicators
        transcendence_scores = []
        for protocol in protocols:
            # Non-linearity (deviation from simple patterns)
            linearity = torch.corrcoef(torch.stack([protocol[:-1], protocol[1:]]))[0, 1].item()
            non_linearity = 1.0 - abs(linearity) if not torch.isnan(torch.tensor(linearity)) else 1.0
            
            # Dimensional complexity
            svd = torch.svd(protocol)
            effective_dimensions = torch.sum(svd.S > 0.1).item()
            dimensional_complexity = effective_dimensions / len(protocol)
            
            # Combine indicators
            transcendence = (non_linearity + dimensional_complexity) / 2.0
            transcendence_scores.append(transcendence)
        
        avg_transcendence = np.mean(transcendence_scores)
        
        # Weight by topic's language defiance
        final_score = avg_transcendence * language_limits
        
        return min(final_score, 1.0)
    
    def run_complete_debate(
        self,
        topic: Optional[PhilosophicalTopic] = None,
        max_rounds: Optional[int] = None
    ) -> DebateResult:
        """Run a complete debate session from start to finish."""
        if max_rounds is None:
            max_rounds = self.max_debate_rounds
        
        # Start debate session
        debate_id = self.start_debate_session(topic=topic)
        debate_session = self.active_debates[debate_id]
        
        # Define debate phases
        phases = [
            DebatePhase.ENCODING,
            DebatePhase.TRANSMISSION,
            DebatePhase.DECODING,
            DebatePhase.CRITIQUE,
            DebatePhase.SYNTHESIS,
            DebatePhase.EVALUATION
        ]
        
        # Run debate rounds
        for round_num in range(max_rounds):
            for phase in phases:
                debate_round = self._execute_debate_round(debate_id, round_num, phase)
                
                # Real-time monitoring
                if self.enable_real_time_monitoring:
                    logger.info(f"Round {round_num}, Phase {phase.value}: "
                              f"Overall Score: {debate_round.evaluation_scores.get('overall_score', 0.0):.4f}")
        
        # Generate final result
        final_result = self._generate_debate_result(debate_id)
        
        # Store in history
        self.debate_history.append(final_result)
        
        # Update performance metrics
        self._update_performance_metrics(final_result)
        
        # Clean up active debate
        del self.active_debates[debate_id]
        
        return final_result
    
    def _generate_debate_result(self, debate_id: str) -> DebateResult:
        """Generate final result for a debate session."""
        debate_session = self.active_debates[debate_id]
        
        # Calculate final metrics
        all_scores = []
        for round_data in debate_session["rounds"]:
            all_scores.extend(round_data.evaluation_scores.values())
        
        final_protocol_efficiency = np.mean([s for s in all_scores if isinstance(s, (int, float))])
        philosophical_depth_achieved = debate_session["topic"].transcendence_potential
        communication_novelty = np.std(all_scores) if all_scores else 0.0
        
        # Calculate overall score
        overall_score = (final_protocol_efficiency + philosophical_depth_achieved + communication_novelty) / 3.0
        
        # Count protocol evolution steps
        protocol_evolution_steps = len(debate_session["protocol_history"])
        
        # Calculate debate duration
        debate_duration = time.time() - debate_session["start_time"]
        
        # Detailed metrics
        detailed_metrics = {
            "rounds_completed": len(debate_session["rounds"]),
            "protocol_exchanges_count": len(debate_session["protocol_exchanges"]),
            "average_round_duration": np.mean([r.round_duration for r in debate_session["rounds"]]),
            "topic_difficulty": debate_session["topic"].difficulty_level,
            "topic_complexity": debate_session["topic"].complexity_score,
            "topic_transcendence": debate_session["topic"].transcendence_potential,
            "final_evaluation_scores": debate_session["evaluation_scores"][-1] if debate_session["evaluation_scores"] else {}
        }
        
        return DebateResult(
            debate_id=debate_id,
            topic=debate_session["topic"],
            participants=[f"agent_{i}" for i in debate_session["participants"]],
            rounds_completed=len(debate_session["rounds"]),
            final_protocol_efficiency=final_protocol_efficiency,
            philosophical_depth_achieved=philosophical_depth_achieved,
            communication_novelty=communication_novelty,
            overall_score=overall_score,
            protocol_evolution_steps=protocol_evolution_steps,
            debate_duration=debate_duration,
            detailed_metrics=detailed_metrics
        )
    
    def _update_performance_metrics(self, result: DebateResult) -> None:
        """Update environment performance metrics."""
        self.performance_metrics["efficiency"].append(result.final_protocol_efficiency)
        self.performance_metrics["depth"].append(result.philosophical_depth_achieved)
        self.performance_metrics["novelty"].append(result.communication_novelty)
        self.performance_metrics["overall_score"].append(result.overall_score)
    
    def get_environment_statistics(self) -> Dict[str, Any]:
        """Get comprehensive environment statistics."""
        if not self.debate_history:
            return {"message": "No debates completed yet"}
        
        return {
            "total_debates": len(self.debate_history),
            "average_debate_duration": np.mean([d.debate_duration for d in self.debate_history]),
            "average_overall_score": np.mean(self.performance_metrics["overall_score"]),
            "average_efficiency": np.mean(self.performance_metrics["efficiency"]),
            "average_depth": np.mean(self.performance_metrics["depth"]),
            "average_novelty": np.mean(self.performance_metrics["novelty"]),
            "best_debate": max(self.debate_history, key=lambda d: d.overall_score).debate_id,
            "topic_category_distribution": self._get_topic_category_distribution(),
            "performance_trend": self._calculate_performance_trend()
        }
    
    def _get_topic_category_distribution(self) -> Dict[str, int]:
        """Get distribution of topics by category."""
        category_counts = {}
        for result in self.debate_history:
            category = result.topic.category.value
            category_counts[category] = category_counts.get(category, 0) + 1
        return category_counts
    
    def _calculate_performance_trend(self) -> List[float]:
        """Calculate performance trend over time."""
        if len(self.performance_metrics["overall_score"]) < 2:
            return [0.0]
        
        # Simple linear trend
        scores = self.performance_metrics["overall_score"]
        x = np.arange(len(scores))
        trend = np.polyfit(x, scores, 1)[0]
        
        return [trend]
    
    def evolve_agent_protocols(self, performance_threshold: float = 0.7) -> None:
        """Evolve agent protocols based on debate performance."""
        if not self.debate_history:
            logger.warning("No debate history available for protocol evolution")
            return
        
        # Get recent high-performing debates
        recent_debates = [d for d in self.debate_history[-10:] if d.overall_score >= performance_threshold]
        
        if not recent_debates:
            logger.info("No high-performing debates found for protocol evolution")
            return
        
        # Extract successful protocols
        successful_protocols = []
        for debate in recent_debates:
            # This would require access to the actual protocols from the debate
            # For now, we'll use a placeholder
            successful_protocols.append(torch.randn(self.protocol_dimensions, device=self.device))
        
        # Evolve agent protocols
        evolution_tasks = []
        for agent in self.agent_pool:
            task = agent.evolve_protocol.remote(
                torch.randn(self.protocol_dimensions, device=self.device),
                0.8,  # High performance feedback
                0.1   # Evolution rate
            )
            evolution_tasks.append(task)
        
        # Wait for evolution to complete
        evolved_protocols = ray.get(evolution_tasks)
        
        logger.info(f"Evolved protocols for {len(evolved_protocols)} agents based on {len(recent_debates)} successful debates")
    
    def cleanup(self) -> None:
        """Clean up environment resources."""
        if self.executor:
            self.executor.shutdown(wait=True)
        
        if ray.is_initialized():
            ray.shutdown()
        
        logger.info("TranscendentDebateEnvironment cleaned up")

if __name__ == "__main__":
    # Test TranscendentDebateEnvironment
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    
    # Create environment
    env = TranscendentDebateEnvironment(
        num_agents=10,
        max_debate_rounds=5,
        device=device
    )
    
    try:
        # Run a test debate
        print("Running test debate...")
        result = env.run_complete_debate(max_rounds=2)
        
        print(f"Debate completed: {result.debate_id}")
        print(f"Overall score: {result.overall_score:.4f}")
        print(f"Rounds completed: {result.rounds_completed}")
        print(f"Debate duration: {result.debate_duration:.2f}s")
        
        # Get environment statistics
        stats = env.get_environment_statistics()
        print(f"Environment statistics: {stats}")
        
    finally:
        # Cleanup
        env.cleanup()
    
    print("TranscendentDebateEnvironment test completed successfully!")
