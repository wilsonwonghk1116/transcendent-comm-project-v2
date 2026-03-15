"""
Philosophical Debate Environment for Transcendent Communication Evolution
"""

import torch
import asyncio
import logging
import random
import time
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import deque

logger = logging.getLogger(__name__)

class DebatePhase(Enum):
    OPENING = "opening"
    ARGUMENT = "argument"
    REBUTTAL = "rebuttal"
    COUNTER_REBUTTAL = "counter_rebuttal"
    CONCLUSION = "conclusion"

class CommunicationProtocol(Enum):
    HUMAN_LANGUAGE = "human_language"
    VECTOR_EMBEDDING = "vector_embedding"
    SONIC_CODE = "sonic_code"
    TRANSCENDENT = "transcendent"

@dataclass
class DebateMove:
    agent_id: str
    phase: DebatePhase
    content: Any  # Can be text, vectors, sonic patterns, etc.
    protocol: CommunicationProtocol
    timestamp: float
    communication_efficiency: float
    transcendence_score: float

@dataclass
class DebateOutcome:
    topic_id: str
    participants: List[str]
    moves: List[DebateMove]
    winner: Optional[str]
    communication_evolution: Dict[str, Any]
    transcendence_achieved: bool
    duration: float

class PhilosophicalDebateEnvironment:
    """
    Core environment for managing philosophical debates between AI agents.
    Handles turn-based debates, communication protocol evolution, and outcome evaluation.
    """
    
    def __init__(self, device: str = "cuda"):
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        self.agents = {}
        self.debate_history = deque(maxlen=1000)
        self.communication_protocols = {}
        self.evolution_metrics = {
            "protocol_mutations": 0,
            "transcendence_achievements": 0,
            "communication_efficiency_improvements": 0,
            "total_debates": 0
        }
        
        logger.info(f"Philosophical Debate Environment initialized on {self.device}")
    
    def register_agent(self, agent_id: str, agent_instance: Any) -> None:
        """Register an agent in the debate environment."""
        self.agents[agent_id] = agent_instance
        self.communication_protocols[agent_id] = CommunicationProtocol.HUMAN_LANGUAGE
        logger.info(f"Agent {agent_id} registered for debates")
    
    async def conduct_debate(
        self, 
        topic_id: str, 
        agent_pairs: List[Tuple[str, str]], 
        max_moves_per_agent: int = 5,
        enable_protocol_evolution: bool = True
    ) -> DebateOutcome:
        """
        Conduct a philosophical debate between agent pairs on a given topic.
        
        Args:
            topic_id: The philosophical topic to debate
            agent_pairs: List of (agent1, agent2) pairs for debates
            max_moves_per_agent: Maximum moves each agent can make
            enable_protocol_evolution: Whether to allow communication protocol evolution
        """
        logger.info(f"Starting debate on topic {topic_id} with {len(agent_pairs)} agent pairs")
        
        debate_start_time = time.time()
        all_moves = []
        participants = []
        
        for agent1_id, agent2_id in agent_pairs:
            if agent1_id not in self.agents or agent2_id not in self.agents:
                logger.warning(f"Skipping debate between {agent1_id} and {agent2_id} - agent not found")
                continue
            
            participants.extend([agent1_id, agent2_id])
            pair_moves = await self._conduct_pair_debate(
                topic_id, agent1_id, agent2_id, max_moves_per_agent, enable_protocol_evolution
            )
            all_moves.extend(pair_moves)
        
        # Evaluate debate outcome
        outcome = await self._evaluate_debate_outcome(topic_id, participants, all_moves, debate_start_time)
        
        # Update evolution metrics
        self.evolution_metrics["total_debates"] += 1
        if outcome.transcendence_achieved:
            self.evolution_metrics["transcendence_achievements"] += 1
        
        # Store in history
        self.debate_history.append(outcome)
        
        logger.info(f"Debate completed: {len(all_moves)} moves, transcendence: {outcome.transcendence_achieved}")
        return outcome
    
    async def _conduct_pair_debate(
        self, 
        topic_id: str, 
        agent1_id: str, 
        agent2_id: str, 
        max_moves: int,
        enable_evolution: bool
    ) -> List[DebateMove]:
        """Conduct a debate between two specific agents."""
        moves = []
        agent1 = self.agents[agent1_id]
        agent2 = self.agents[agent2_id]
        
        # Determine debate phases
        phases = [
            (DebatePhase.OPENING, agent1_id),
            (DebatePhase.OPENING, agent2_id),
            (DebatePhase.ARGUMENT, agent1_id),
            (DebatePhase.ARGUMENT, agent2_id),
            (DebatePhase.REBUTTAL, agent1_id),
            (DebatePhase.REBUTTAL, agent2_id),
            (DebatePhase.COUNTER_REBUTTAL, agent1_id),
            (DebatePhase.COUNTER_REBUTTAL, agent2_id),
            (DebatePhase.CONCLUSION, agent1_id),
            (DebatePhase.CONCLUSION, agent2_id)
        ]
        
        for phase, current_agent_id in phases:
            if len([m for m in moves if m.agent_id == current_agent_id]) >= max_moves:
                continue
            
            # Get agent's move
            move = await self._get_agent_move(
                current_agent_id, topic_id, phase, moves, enable_evolution
            )
            
            if move:
                moves.append(move)
                
                # Check for protocol evolution trigger
                if enable_evolution and self._should_evolve_protocol(move, moves):
                    await self._trigger_protocol_evolution(current_agent_id, move)
        
        return moves
    
    async def _get_agent_move(
        self, 
        agent_id: str, 
        topic_id: str, 
        phase: DebatePhase, 
        previous_moves: List[DebateMove],
        enable_evolution: bool
    ) -> Optional[DebateMove]:
        """Get a move from an agent for the current debate phase."""
        agent = self.agents[agent_id]
        current_protocol = self.communication_protocols[agent_id]
        
        try:
            # Get agent's response
            response = await agent.generate_debate_move(
                topic_id=topic_id,
                phase=phase,
                previous_moves=previous_moves,
                current_protocol=current_protocol
            )
            
            # Evaluate communication efficiency
            efficiency = self._evaluate_communication_efficiency(response, previous_moves)
            
            # Calculate transcendence score
            transcendence = self._calculate_transcendence_score(response, current_protocol)
            
            move = DebateMove(
                agent_id=agent_id,
                phase=phase,
                content=response,
                protocol=current_protocol,
                timestamp=time.time(),
                communication_efficiency=efficiency,
                transcendence_score=transcendence
            )
            
            return move
            
        except Exception as e:
            logger.error(f"Error getting move from agent {agent_id}: {e}")
            return None
    
    def _should_evolve_protocol(self, current_move: DebateMove, all_moves: List[DebateMove]) -> bool:
        """Determine if communication protocol should evolve."""
        # Evolution triggers:
        # 1. Low communication efficiency for multiple moves
        # 2. High transcendence score indicating breakthrough
        # 3. Protocol stagnation (same protocol for too long)
        
        recent_moves = [m for m in all_moves[-10:] if m.agent_id == current_move.agent_id]
        
        # Check efficiency trigger
        if len(recent_moves) >= 3:
            avg_efficiency = np.mean([m.communication_efficiency for m in recent_moves])
            if avg_efficiency < 0.3:
                return True
        
        # Check transcendence trigger
        if current_move.transcendence_score > 0.8:
            return True
        
        # Check stagnation trigger
        protocol_counts = {}
        for move in recent_moves:
            protocol = move.protocol
            protocol_counts[protocol] = protocol_counts.get(protocol, 0) + 1
        
        if len(protocol_counts) == 1 and len(recent_moves) >= 5:
            return True
        
        return False
    
    async def _trigger_protocol_evolution(self, agent_id: str, trigger_move: DebateMove) -> None:
        """Trigger communication protocol evolution for an agent."""
        current_protocol = self.communication_protocols[agent_id]
        
        # Evolution sequence: HUMAN_LANGUAGE -> VECTOR_EMBEDDING -> SONIC_CODE -> TRANSCENDENT
        if current_protocol == CommunicationProtocol.HUMAN_LANGUAGE:
            new_protocol = CommunicationProtocol.VECTOR_EMBEDDING
        elif current_protocol == CommunicationProtocol.VECTOR_EMBEDDING:
            new_protocol = CommunicationProtocol.SONIC_CODE
        elif current_protocol == CommunicationProtocol.SONIC_CODE:
            new_protocol = CommunicationProtocol.TRANSCENDENT
        else:
            # Already at highest level, create mutation
            new_protocol = CommunicationProtocol.TRANSCENDENT
        
        self.communication_protocols[agent_id] = new_protocol
        self.evolution_metrics["protocol_mutations"] += 1
        
        logger.info(f"Agent {agent_id} evolved from {current_protocol.value} to {new_protocol.value}")
        
        # Notify agent of protocol evolution
        if agent_id in self.agents:
            await self.agents[agent_id].on_protocol_evolution(new_protocol)
    
    def _evaluate_communication_efficiency(self, response: Any, previous_moves: List[DebateMove]) -> float:
        """Evaluate the efficiency of communication in a response."""
        # Base efficiency calculation
        efficiency = 0.5
        
        if isinstance(response, str):
            # Text-based efficiency: length, complexity, novelty
            if len(response) > 50 and len(response) < 500:
                efficiency += 0.2
            if len(set(response.split())) > 10:  # Vocabulary diversity
                efficiency += 0.2
            if any(word in response.lower() for word in ['because', 'therefore', 'however', 'furthermore']):
                efficiency += 0.1
        
        elif isinstance(response, torch.Tensor):
            # Vector-based efficiency: information density
            if response.numel() > 0:
                variance = torch.var(response).item()
                efficiency += min(variance * 10, 0.3)
        
        return min(efficiency, 1.0)
    
    def _calculate_transcendence_score(self, response: Any, protocol: CommunicationProtocol) -> float:
        """Calculate transcendence score for a response."""
        base_score = 0.0
        
        # Protocol-based transcendence
        if protocol == CommunicationProtocol.HUMAN_LANGUAGE:
            base_score = 0.1
        elif protocol == CommunicationProtocol.VECTOR_EMBEDDING:
            base_score = 0.4
        elif protocol == CommunicationProtocol.SONIC_CODE:
            base_score = 0.7
        elif protocol == CommunicationProtocol.TRANSCENDENT:
            base_score = 0.9
        
        # Content-based transcendence
        if isinstance(response, str):
            # Check for transcendent language patterns
            transcendent_words = ['transcendent', 'beyond', 'ineffable', 'noumenal', 'metaphysical']
            if any(word in response.lower() for word in transcendent_words):
                base_score += 0.1
        
        return min(base_score, 1.0)
    
    async def _evaluate_debate_outcome(
        self, 
        topic_id: str, 
        participants: List[str], 
        moves: List[DebateMove], 
        start_time: float
    ) -> DebateOutcome:
        """Evaluate the overall outcome of a debate."""
        duration = time.time() - start_time
        
        # Analyze communication evolution
        communication_evolution = self._analyze_communication_evolution(moves)
        
        # Determine winner (if applicable)
        winner = self._determine_debate_winner(moves)
        
        # Check for transcendence achievement
        transcendence_achieved = any(
            move.transcendence_score > 0.8 for move in moves
        )
        
        return DebateOutcome(
            topic_id=topic_id,
            participants=participants,
            moves=moves,
            winner=winner,
            communication_evolution=communication_evolution,
            transcendence_achieved=transcendence_achieved,
            duration=duration
        )
    
    def _analyze_communication_evolution(self, moves: List[DebateMove]) -> Dict[str, Any]:
        """Analyze how communication evolved during the debate."""
        protocols_used = [move.protocol for move in moves]
        protocol_transitions = []
        
        for i in range(1, len(moves)):
            if moves[i].protocol != moves[i-1].protocol:
                protocol_transitions.append({
                    "from": moves[i-1].protocol.value,
                    "to": moves[i].protocol.value,
                    "agent": moves[i].agent_id
                })
        
        return {
            "protocols_used": list(set([p.value for p in protocols_used])),
            "transitions": protocol_transitions,
            "average_efficiency": np.mean([move.communication_efficiency for move in moves]),
            "average_transcendence": np.mean([move.transcendence_score for move in moves]),
            "evolution_rate": len(protocol_transitions) / max(len(moves), 1)
        }
    
    def _determine_debate_winner(self, moves: List[DebateMove]) -> Optional[str]:
        """Determine the winner of a debate based on move quality."""
        agent_scores = {}
        
        for move in moves:
            agent_id = move.agent_id
            if agent_id not in agent_scores:
                agent_scores[agent_id] = []
            
            # Score based on efficiency and transcendence
            score = (move.communication_efficiency + move.transcendence_score) / 2
            agent_scores[agent_id].append(score)
        
        # Find agent with highest average score
        if agent_scores:
            avg_scores = {agent: np.mean(scores) for agent, scores in agent_scores.items()}
            return max(avg_scores, key=avg_scores.get)
        
        return None
    
    def get_evolution_statistics(self) -> Dict[str, Any]:
        """Get comprehensive evolution statistics."""
        return {
            "total_debates": self.evolution_metrics["total_debates"],
            "protocol_mutations": self.evolution_metrics["protocol_mutations"],
            "transcendence_achievements": self.evolution_metrics["transcendence_achievements"],
            "communication_efficiency_improvements": self.evolution_metrics["communication_efficiency_improvements"],
            "current_protocols": {agent_id: protocol.value for agent_id, protocol in self.communication_protocols.items()},
            "recent_debates": len(self.debate_history)
        }
    
    def get_agent_protocol(self, agent_id: str) -> CommunicationProtocol:
        """Get the current communication protocol for an agent."""
        return self.communication_protocols.get(agent_id, CommunicationProtocol.HUMAN_LANGUAGE)
    
    def force_protocol_evolution(self, agent_id: str, target_protocol: CommunicationProtocol) -> None:
        """Force an agent to evolve to a specific protocol."""
        if agent_id in self.communication_protocols:
            old_protocol = self.communication_protocols[agent_id]
            self.communication_protocols[agent_id] = target_protocol
            logger.info(f"Forced agent {agent_id} evolution: {old_protocol.value} -> {target_protocol.value}")

