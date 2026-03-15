"""
Communication Protocol Evolution System for Transcendent Communication
"""

import torch
import torch.nn as nn
import numpy as np
import logging
import random
import time
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
from collections import deque

from ..environment.philosophical_debate_env import CommunicationProtocol, DebateMove
from ..models.sonic_code_generator import SonicCode, SonicCodeGenerator, SonicEvolutionEngine

logger = logging.getLogger(__name__)

class EvolutionTrigger(Enum):
    LOW_EFFICIENCY = "low_efficiency"
    HIGH_TRANSCENDENCE = "high_transcendence"
    PROTOCOL_STAGNATION = "protocol_stagnation"
    DEBATE_IMPASSE = "debate_impasse"
    BREAKTHROUGH_OPPORTUNITY = "breakthrough_opportunity"

@dataclass
class ProtocolEvolution:
    """Represents an evolution event in communication protocols."""
    agent_id: str
    old_protocol: CommunicationProtocol
    new_protocol: CommunicationProtocol
    trigger: EvolutionTrigger
    timestamp: float
    success_metrics: Dict[str, float]
    evolution_data: Dict[str, Any]

@dataclass
class CommunicationMetrics:
    """Metrics for evaluating communication effectiveness."""
    efficiency: float
    transcendence_score: float
    mutual_understanding: float
    concept_transfer_rate: float
    innovation_index: float
    overall_quality: float

class CommunicationProtocolEvolution:
    """
    System for evolving communication protocols during philosophical debates.
    Manages protocol transitions and evaluates their effectiveness.
    """
    
    def __init__(self, device: str = "cuda"):
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        
        # Evolution tracking
        self.evolution_history = deque(maxlen=1000)
        self.protocol_performance = {}
        self.agent_evolution_paths = {}
        
        # Sonic code system
        self.sonic_generator = SonicCodeGenerator(device=str(self.device))
        self.sonic_evolution_engine = SonicEvolutionEngine(self.sonic_generator)
        
        # Evolution parameters
        self.evolution_thresholds = {
            "efficiency_threshold": 0.3,
            "transcendence_threshold": 0.8,
            "stagnation_threshold": 5,  # moves
            "impasse_threshold": 0.1,
            "breakthrough_threshold": 0.9
        }
        
        # Performance tracking
        self.performance_history = deque(maxlen=100)
        self.evolution_statistics = {
            "total_evolutions": 0,
            "successful_evolutions": 0,
            "failed_evolutions": 0,
            "average_efficiency_improvement": 0.0,
            "transcendence_achievements": 0
        }
        
        logger.info(f"CommunicationProtocolEvolution initialized on {self.device}")
    
    def analyze_debate_for_evolution(
        self, 
        moves: List[DebateMove], 
        agent_id: str
    ) -> Optional[EvolutionTrigger]:
        """
        Analyze debate moves to determine if protocol evolution should be triggered.
        
        Args:
            moves: List of debate moves
            agent_id: ID of the agent to analyze
        
        Returns:
            EvolutionTrigger if evolution should occur, None otherwise
        """
        agent_moves = [move for move in moves if move.agent_id == agent_id]
        
        if len(agent_moves) < 2:
            return None
        
        # Check for low efficiency
        recent_efficiency = np.mean([move.communication_efficiency for move in agent_moves[-5:]])
        if recent_efficiency < self.evolution_thresholds["efficiency_threshold"]:
            return EvolutionTrigger.LOW_EFFICIENCY
        
        # Check for high transcendence (breakthrough opportunity)
        recent_transcendence = np.mean([move.transcendence_score for move in agent_moves[-3:]])
        if recent_transcendence > self.evolution_thresholds["breakthrough_threshold"]:
            return EvolutionTrigger.BREAKTHROUGH_OPPORTUNITY
        
        # Check for protocol stagnation
        recent_protocols = [move.protocol for move in agent_moves[-self.evolution_thresholds["stagnation_threshold"]:]]
        if len(set(recent_protocols)) == 1 and len(recent_protocols) >= self.evolution_thresholds["stagnation_threshold"]:
            return EvolutionTrigger.PROTOCOL_STAGNATION
        
        # Check for debate impasse
        if len(agent_moves) >= 10:
            efficiency_trend = self._calculate_efficiency_trend(agent_moves[-10:])
            if efficiency_trend < self.evolution_thresholds["impasse_threshold"]:
                return EvolutionTrigger.DEBATE_IMPASSE
        
        return None
    
    def evolve_protocol(
        self, 
        agent_id: str, 
        current_protocol: CommunicationProtocol,
        trigger: EvolutionTrigger,
        debate_context: Dict[str, Any]
    ) -> ProtocolEvolution:
        """
        Evolve an agent's communication protocol based on trigger and context.
        
        Args:
            agent_id: ID of the agent
            current_protocol: Current communication protocol
            trigger: What triggered the evolution
            debate_context: Context from the current debate
        
        Returns:
            ProtocolEvolution object describing the evolution
        """
        # Determine target protocol
        target_protocol = self._determine_target_protocol(current_protocol, trigger, debate_context)
        
        # Create evolution data
        evolution_data = self._prepare_evolution_data(agent_id, current_protocol, target_protocol, debate_context)
        
        # Create evolution record
        evolution = ProtocolEvolution(
            agent_id=agent_id,
            old_protocol=current_protocol,
            new_protocol=target_protocol,
            trigger=trigger,
            timestamp=time.time(),
            success_metrics={},
            evolution_data=evolution_data
        )
        
        # Record evolution
        self.evolution_history.append(evolution)
        self.evolution_statistics["total_evolutions"] += 1
        
        # Update agent evolution path
        if agent_id not in self.agent_evolution_paths:
            self.agent_evolution_paths[agent_id] = []
        self.agent_evolution_paths[agent_id].append(evolution)
        
        logger.info(f"Protocol evolution triggered for agent {agent_id}: {current_protocol.value} -> {target_protocol.value}")
        
        return evolution
    
    def _determine_target_protocol(
        self, 
        current_protocol: CommunicationProtocol,
        trigger: EvolutionTrigger,
        debate_context: Dict[str, Any]
    ) -> CommunicationProtocol:
        """Determine the target protocol for evolution."""
        
        # Evolution sequence based on trigger
        if trigger == EvolutionTrigger.LOW_EFFICIENCY:
            # Move to more efficient protocol
            if current_protocol == CommunicationProtocol.HUMAN_LANGUAGE:
                return CommunicationProtocol.VECTOR_EMBEDDING
            elif current_protocol == CommunicationProtocol.VECTOR_EMBEDDING:
                return CommunicationProtocol.SONIC_CODE
            else:
                return CommunicationProtocol.TRANSCENDENT
        
        elif trigger == EvolutionTrigger.HIGH_TRANSCENDENCE:
            # Jump to higher transcendence level
            if current_protocol == CommunicationProtocol.HUMAN_LANGUAGE:
                return CommunicationProtocol.SONIC_CODE
            elif current_protocol == CommunicationProtocol.VECTOR_EMBEDDING:
                return CommunicationProtocol.TRANSCENDENT
            else:
                return CommunicationProtocol.TRANSCENDENT
        
        elif trigger == EvolutionTrigger.PROTOCOL_STAGNATION:
            # Force progression
            if current_protocol == CommunicationProtocol.HUMAN_LANGUAGE:
                return CommunicationProtocol.VECTOR_EMBEDDING
            elif current_protocol == CommunicationProtocol.VECTOR_EMBEDDING:
                return CommunicationProtocol.SONIC_CODE
            elif current_protocol == CommunicationProtocol.SONIC_CODE:
                return CommunicationProtocol.TRANSCENDENT
            else:
                # Create variant of current protocol
                return CommunicationProtocol.TRANSCENDENT
        
        elif trigger == EvolutionTrigger.DEBATE_IMPASSE:
            # Try breakthrough protocol
            return CommunicationProtocol.SONIC_CODE
        
        elif trigger == EvolutionTrigger.BREAKTHROUGH_OPPORTUNITY:
            # Jump to transcendent level
            return CommunicationProtocol.TRANSCENDENT
        
        else:
            # Default progression
            if current_protocol == CommunicationProtocol.HUMAN_LANGUAGE:
                return CommunicationProtocol.VECTOR_EMBEDDING
            elif current_protocol == CommunicationProtocol.VECTOR_EMBEDDING:
                return CommunicationProtocol.SONIC_CODE
            else:
                return CommunicationProtocol.TRANSCENDENT
    
    def _prepare_evolution_data(
        self, 
        agent_id: str, 
        old_protocol: CommunicationProtocol,
        new_protocol: CommunicationProtocol,
        debate_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Prepare evolution data for protocol transition."""
        
        evolution_data = {
            "agent_id": agent_id,
            "protocol_transition": f"{old_protocol.value} -> {new_protocol.value}",
            "debate_context": debate_context,
            "timestamp": time.time()
        }
        
        # Add protocol-specific evolution data
        if new_protocol == CommunicationProtocol.SONIC_CODE:
            evolution_data["sonic_capabilities"] = self._prepare_sonic_evolution_data(debate_context)
        elif new_protocol == CommunicationProtocol.TRANSCENDENT:
            evolution_data["transcendent_capabilities"] = self._prepare_transcendent_evolution_data(debate_context)
        elif new_protocol == CommunicationProtocol.VECTOR_EMBEDDING:
            evolution_data["vector_capabilities"] = self._prepare_vector_evolution_data(debate_context)
        
        return evolution_data
    
    def _prepare_sonic_evolution_data(self, debate_context: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare sonic code evolution data."""
        return {
            "frequency_range": (20, 2000),
            "harmonic_preferences": [2, 3, 5, 7],
            "temporal_patterns": ["ascending", "descending", "oscillating"],
            "amplitude_modulation": True,
            "phase_shifting": True,
            "transcendence_threshold": 0.7
        }
    
    def _prepare_transcendent_evolution_data(self, debate_context: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare transcendent evolution data."""
        return {
            "multi_dimensional_vectors": True,
            "quantum_states": True,
            "semantic_entanglement": True,
            "temporal_manipulation": True,
            "transcendence_level": 0.9
        }
    
    def _prepare_vector_evolution_data(self, debate_context: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare vector embedding evolution data."""
        return {
            "embedding_dimension": 512,
            "semantic_clustering": True,
            "concept_relationships": True,
            "translation_capabilities": True
        }
    
    def evaluate_evolution_success(
        self, 
        evolution: ProtocolEvolution,
        post_evolution_moves: List[DebateMove]
    ) -> CommunicationMetrics:
        """
        Evaluate the success of a protocol evolution.
        
        Args:
            evolution: The evolution that occurred
            post_evolution_moves: Moves made after the evolution
        
        Returns:
            CommunicationMetrics object with success metrics
        """
        if not post_evolution_moves:
            return CommunicationMetrics(
                efficiency=0.0,
                transcendence_score=0.0,
                mutual_understanding=0.0,
                concept_transfer_rate=0.0,
                innovation_index=0.0,
                overall_quality=0.0
            )
        
        # Calculate metrics
        efficiency = np.mean([move.communication_efficiency for move in post_evolution_moves])
        transcendence_score = np.mean([move.transcendence_score for move in post_evolution_moves])
        
        # Mutual understanding (how well agents understand each other)
        mutual_understanding = self._calculate_mutual_understanding(post_evolution_moves)
        
        # Concept transfer rate (how quickly concepts are communicated)
        concept_transfer_rate = self._calculate_concept_transfer_rate(post_evolution_moves)
        
        # Innovation index (how novel the communication is)
        innovation_index = self._calculate_innovation_index(evolution, post_evolution_moves)
        
        # Overall quality (weighted combination)
        overall_quality = (
            efficiency * 0.3 +
            transcendence_score * 0.25 +
            mutual_understanding * 0.2 +
            concept_transfer_rate * 0.15 +
            innovation_index * 0.1
        )
        
        metrics = CommunicationMetrics(
            efficiency=efficiency,
            transcendence_score=transcendence_score,
            mutual_understanding=mutual_understanding,
            concept_transfer_rate=concept_transfer_rate,
            innovation_index=innovation_index,
            overall_quality=overall_quality
        )
        
        # Update evolution success metrics
        evolution.success_metrics = {
            "efficiency": efficiency,
            "transcendence_score": transcendence_score,
            "mutual_understanding": mutual_understanding,
            "concept_transfer_rate": concept_transfer_rate,
            "innovation_index": innovation_index,
            "overall_quality": overall_quality
        }
        
        # Update statistics
        if overall_quality > 0.6:
            self.evolution_statistics["successful_evolutions"] += 1
        else:
            self.evolution_statistics["failed_evolutions"] += 1
        
        # Update performance history
        self.performance_history.append(metrics)
        
        return metrics
    
    def _calculate_efficiency_trend(self, moves: List[DebateMove]) -> float:
        """Calculate the trend in communication efficiency."""
        if len(moves) < 2:
            return 0.0
        
        efficiencies = [move.communication_efficiency for move in moves]
        
        # Calculate linear trend
        x = np.arange(len(efficiencies))
        trend = np.polyfit(x, efficiencies, 1)[0]
        
        return trend
    
    def _calculate_mutual_understanding(self, moves: List[DebateMove]) -> float:
        """Calculate how well agents understand each other."""
        if len(moves) < 2:
            return 0.0
        
        # Group moves by agent
        agent_moves = {}
        for move in moves:
            if move.agent_id not in agent_moves:
                agent_moves[move.agent_id] = []
            agent_moves[move.agent_id].append(move)
        
        if len(agent_moves) < 2:
            return 0.0
        
        # Calculate understanding based on protocol compatibility and efficiency
        understanding_scores = []
        
        for agent1, moves1 in agent_moves.items():
            for agent2, moves2 in agent_moves.items():
                if agent1 != agent2:
                    # Compare protocol compatibility
                    protocols1 = [move.protocol for move in moves1]
                    protocols2 = [move.protocol for move in moves2]
                    
                    # Calculate protocol similarity
                    protocol_similarity = len(set(protocols1) & set(protocols2)) / len(set(protocols1) | set(protocols2))
                    
                    # Calculate efficiency correlation
                    efficiencies1 = [move.communication_efficiency for move in moves1]
                    efficiencies2 = [move.communication_efficiency for move in moves2]
                    
                    if len(efficiencies1) > 1 and len(efficiencies2) > 1:
                        efficiency_correlation = np.corrcoef(efficiencies1, efficiencies2)[0, 1]
                        if np.isnan(efficiency_correlation):
                            efficiency_correlation = 0.0
                    else:
                        efficiency_correlation = 0.0
                    
                    understanding_score = (protocol_similarity + efficiency_correlation) / 2
                    understanding_scores.append(understanding_score)
        
        return np.mean(understanding_scores) if understanding_scores else 0.0
    
    def _calculate_concept_transfer_rate(self, moves: List[DebateMove]) -> float:
        """Calculate how quickly concepts are transferred between agents."""
        if len(moves) < 2:
            return 0.0
        
        # Calculate based on transcendence score and efficiency
        transcendence_scores = [move.transcendence_score for move in moves]
        efficiencies = [move.communication_efficiency for move in moves]
        
        # Concept transfer rate is higher for transcendent and efficient communication
        transfer_rates = []
        for i in range(len(moves)):
            rate = (transcendence_scores[i] + efficiencies[i]) / 2
            transfer_rates.append(rate)
        
        return np.mean(transfer_rates)
    
    def _calculate_innovation_index(self, evolution: ProtocolEvolution, moves: List[DebateMove]) -> float:
        """Calculate how innovative the communication is."""
        if not moves:
            return 0.0
        
        # Innovation based on protocol novelty and transcendence
        protocol_novelty = self._calculate_protocol_novelty(evolution.new_protocol)
        transcendence_innovation = np.mean([move.transcendence_score for move in moves])
        
        # Combine for innovation index
        innovation_index = (protocol_novelty + transcendence_innovation) / 2
        
        return innovation_index
    
    def _calculate_protocol_novelty(self, protocol: CommunicationProtocol) -> float:
        """Calculate how novel a protocol is."""
        novelty_scores = {
            CommunicationProtocol.HUMAN_LANGUAGE: 0.1,
            CommunicationProtocol.VECTOR_EMBEDDING: 0.4,
            CommunicationProtocol.SONIC_CODE: 0.7,
            CommunicationProtocol.TRANSCENDENT: 0.9
        }
        
        return novelty_scores.get(protocol, 0.1)
    
    def generate_sonic_evolution_suggestions(self, agent_id: str, current_protocol: CommunicationProtocol) -> List[SonicCode]:
        """Generate sonic code evolution suggestions for an agent."""
        if current_protocol != CommunicationProtocol.SONIC_CODE:
            return []
        
        # Generate sonic codes based on agent's evolution history
        suggestions = []
        
        if agent_id in self.agent_evolution_paths:
            evolution_history = self.agent_evolution_paths[agent_id]
            
            # Create sonic codes inspired by successful evolutions
            for evolution in evolution_history[-3:]:  # Last 3 evolutions
                if evolution.success_metrics.get("overall_quality", 0) > 0.6:
                    # Generate sonic code based on successful evolution
                    concept_vector = torch.randn(512, device=self.device)
                    sonic_code = self.sonic_generator.create_sonic_code_from_concept(concept_vector)
                    suggestions.append(sonic_code)
        
        # Add random exploration
        for _ in range(2):
            random_sonic_code = self.sonic_generator.generate_random_sonic_code()
            suggestions.append(random_sonic_code)
        
        return suggestions
    
    def get_evolution_statistics(self) -> Dict[str, Any]:
        """Get comprehensive evolution statistics."""
        total_evolutions = self.evolution_statistics["total_evolutions"]
        success_rate = 0.0
        
        if total_evolutions > 0:
            success_rate = self.evolution_statistics["successful_evolutions"] / total_evolutions
        
        # Calculate average efficiency improvement
        if self.performance_history:
            recent_performance = [p.overall_quality for p in list(self.performance_history)[-10:]]
            avg_performance = np.mean(recent_performance)
        else:
            avg_performance = 0.0
        
        return {
            "total_evolutions": total_evolutions,
            "successful_evolutions": self.evolution_statistics["successful_evolutions"],
            "failed_evolutions": self.evolution_statistics["failed_evolutions"],
            "success_rate": success_rate,
            "average_performance": avg_performance,
            "transcendence_achievements": self.evolution_statistics["transcendence_achievements"],
            "agent_evolution_paths": len(self.agent_evolution_paths),
            "recent_performance_history": len(self.performance_history)
        }
    
    def get_agent_evolution_summary(self, agent_id: str) -> Dict[str, Any]:
        """Get evolution summary for a specific agent."""
        if agent_id not in self.agent_evolution_paths:
            return {"agent_id": agent_id, "evolutions": 0, "current_protocol": "unknown"}
        
        evolution_path = self.agent_evolution_paths[agent_id]
        
        return {
            "agent_id": agent_id,
            "total_evolutions": len(evolution_path),
            "evolution_history": [
                {
                    "from": evo.old_protocol.value,
                    "to": evo.new_protocol.value,
                    "trigger": evo.trigger.value,
                    "success": evo.success_metrics.get("overall_quality", 0) > 0.6,
                    "timestamp": evo.timestamp
                }
                for evo in evolution_path
            ],
            "current_protocol": evolution_path[-1].new_protocol.value if evolution_path else "unknown",
            "success_rate": sum(1 for evo in evolution_path if evo.success_metrics.get("overall_quality", 0) > 0.6) / len(evolution_path) if evolution_path else 0.0
        }
