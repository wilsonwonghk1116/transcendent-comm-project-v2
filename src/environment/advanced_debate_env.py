"""
Advanced Multi-Agent Debate Environment with 10 AI agents.
Implements sophisticated debate dynamics, protocol evolution, and transcendence measurement.
"""

import torch
import ray
import numpy as np
import logging
import time
import json
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass
from enum import Enum
import random
from collections import defaultdict

from src.environment.advanced_agent import AdvancedTranscendentAgent, AgentPersonality, CommunicationProtocol
from src.environment.topic_manager import TopicManager
from src.utils.monitoring import SystemMonitor

logger = logging.getLogger(__name__)

class DebatePhase(Enum):
    """Different phases of a debate."""
    OPENING = "opening"          # Initial concept presentation
    DEVELOPMENT = "development"   # Concept development and exploration
    SYNTHESIS = "synthesis"       # Synthesis of different perspectives
    TRANSCENDENCE = "transcendence"  # Attempt at transcendent communication
    CONCLUSION = "conclusion"     # Final synthesis and conclusions

@dataclass
class DebateRound:
    """Represents a single round in a debate."""
    round_id: int
    phase: DebatePhase
    topic_id: str
    agent_responses: Dict[str, Dict[str, Any]]
    protocol_exchanges: List[torch.Tensor]
    transcendence_scores: Dict[str, float]
    timestamp: float

@dataclass
class DebateSession:
    """Represents a complete debate session."""
    session_id: str
    topic_id: str
    rounds: List[DebateRound]
    final_transcendence_score: float
    protocol_evolution: Dict[str, List[str]]
    duration: float
    participants: List[str]

class AdvancedDebateEnvironment:
    """
    Advanced debate environment managing 10 AI agents in philosophical debates.
    """
    
    def __init__(self, num_agents: int = 10, device: str = "cuda"):
        self.num_agents = num_agents
        self.device = device
        
        # Initialize topic manager
        self.topic_manager = TopicManager(device=device)
        
        # Initialize agents with different personalities
        self.agents = self._initialize_agents()
        
        # Debate state
        self.current_session = None
        self.session_history = []
        
        # Performance tracking
        self.global_metrics = {
            'total_debates': 0,
            'total_transcendence': 0.0,
            'protocol_evolutions': 0,
            'successful_communications': 0
        }
        
        # System monitoring
        self.monitor = SystemMonitor()
        
        logger.info(f"Advanced Debate Environment initialized with {num_agents} agents")
    
    def _initialize_agents(self) -> List[Any]:
        """Initialize agents with diverse personalities."""
        personalities = list(AgentPersonality)
        agents = []
        
        for i in range(self.num_agents):
            personality = personalities[i % len(personalities)]
            agent_id = f"agent_{i:02d}_{personality.value}"
            
            # Create Ray remote agent
            agent = AdvancedTranscendentAgent.remote(
                agent_id=agent_id,
                personality=personality,
                topic_manager=self.topic_manager,
                device=self.device
            )
            
            agents.append(agent)
            logger.info(f"Initialized {agent_id} with {personality.value} personality")
        
        return agents
    
    def start_debate_session(self, topic_id: str, num_rounds: int = 10) -> str:
        """Start a new debate session on a specific topic."""
        session_id = f"debate_{int(time.time())}_{topic_id}"
        
        # Initialize session
        self.current_session = DebateSession(
            session_id=session_id,
            topic_id=topic_id,
            rounds=[],
            final_transcendence_score=0.0,
            protocol_evolution={},
            duration=0.0,
            participants=[agent._actor_id for agent in self.agents]
        )
        
        logger.info(f"Started debate session {session_id} on topic {topic_id}")
        return session_id
    
    def run_debate_round(self, phase: DebatePhase, round_id: int) -> DebateRound:
        """Run a single debate round."""
        if not self.current_session:
            raise ValueError("No active debate session")
        
        topic_id = self.current_session.topic_id
        
        # Prepare debate context
        debate_context = {
            'topic_id': topic_id,
            'phase': phase.value,
            'round_id': round_id,
            'other_inputs': []  # Will be populated with other agents' responses
        }
        
        # Collect responses from all agents
        agent_responses = {}
        protocol_exchanges = []
        transcendence_scores = {}
        
        # First pass: collect initial responses
        initial_responses = []
        for agent in self.agents:
            response = ray.get(agent.generate_response.remote(debate_context))
            agent_responses[response['agent_id']] = response
            initial_responses.append(response)
        
        # Second pass: agents respond to each other
        for i, agent in enumerate(self.agents):
            # Prepare context with other agents' inputs
            other_inputs = [
                torch.tensor(resp['protocol']) 
                for j, resp in enumerate(initial_responses) 
                if j != i
            ]
            
            debate_context['other_inputs'] = other_inputs
            response = ray.get(agent.generate_response.remote(debate_context))
            
            # Update response with interaction
            agent_responses[response['agent_id']] = response
            
            # Collect protocols for analysis
            protocol_exchanges.append(torch.tensor(response['protocol']))
            
            # Calculate transcendence score
            transcendence_scores[response['agent_id']] = response['transcendence_potential']
        
        # Create debate round
        round_data = DebateRound(
            round_id=round_id,
            phase=phase,
            topic_id=topic_id,
            agent_responses=agent_responses,
            protocol_exchanges=protocol_exchanges,
            transcendence_scores=transcendence_scores,
            timestamp=time.time()
        )
        
        self.current_session.rounds.append(round_data)
        
        logger.info(f"Completed debate round {round_id} in {phase.value} phase")
        return round_data
    
    def run_complete_debate(self, topic_id: str, num_rounds: int = 10) -> DebateSession:
        """Run a complete debate session with all phases."""
        session_id = self.start_debate_session(topic_id, num_rounds)
        start_time = time.time()
        
        # Define debate phases
        phases = [
            DebatePhase.OPENING,
            DebatePhase.DEVELOPMENT,
            DebatePhase.DEVELOPMENT,
            DebatePhase.SYNTHESIS,
            DebatePhase.SYNTHESIS,
            DebatePhase.TRANSCENDENCE,
            DebatePhase.TRANSCENDENCE,
            DebatePhase.TRANSCENDENCE,
            DebatePhase.CONCLUSION,
            DebatePhase.CONCLUSION
        ]
        
        # Run debate rounds
        for round_id in range(num_rounds):
            phase = phases[round_id % len(phases)]
            self.run_debate_round(phase, round_id)
            
            # Brief pause between rounds
            time.sleep(0.1)
        
        # Calculate final metrics
        self.current_session.duration = time.time() - start_time
        self.current_session.final_transcendence_score = self._calculate_final_transcendence()
        
        # Update global metrics
        self.global_metrics['total_debates'] += 1
        self.global_metrics['total_transcendence'] += self.current_session.final_transcendence_score
        
        # Store session
        self.session_history.append(self.current_session)
        
        logger.info(f"Completed debate session {session_id} with transcendence score {self.current_session.final_transcendence_score:.4f}")
        
        return self.current_session
    
    def _calculate_final_transcendence(self) -> float:
        """Calculate final transcendence score for the debate session."""
        if not self.current_session or not self.current_session.rounds:
            return 0.0
        
        # Collect all transcendence scores from all rounds
        all_scores = []
        for round_data in self.current_session.rounds:
            all_scores.extend(round_data.transcendence_scores.values())
        
        if not all_scores:
            return 0.0
        
        # Calculate weighted average (later rounds have more weight)
        weights = np.linspace(0.5, 1.0, len(all_scores))
        weighted_scores = np.average(all_scores, weights=weights)
        
        return float(weighted_scores)
    
    def evolve_agent_protocols(self, performance_threshold: float = 0.7):
        """Evolve communication protocols based on performance."""
        evolution_count = 0
        
        for agent in self.agents:
            # Get agent stats
            stats = ray.get(agent.get_agent_stats.remote())
            
            # Check if agent should evolve
            if stats['communication_efficiency'] > performance_threshold:
                # Calculate performance metrics
                metrics = {
                    'overall_score': stats['communication_efficiency'],
                    'transcendence': stats['transcendence_achieved'],
                    'success_rate': stats['successful_communications'] / max(stats['total_debates'], 1)
                }
                
                # Trigger protocol evolution
                ray.get(agent.evolve_protocol.remote(metrics))
                evolution_count += 1
        
        self.global_metrics['protocol_evolutions'] += evolution_count
        logger.info(f"Evolved {evolution_count} agent protocols")
    
    def run_curriculum_training(self, num_sessions: int = 50, topics_per_session: int = 5):
        """Run curriculum training with progressive difficulty."""
        logger.info(f"Starting curriculum training with {num_sessions} sessions")
        
        # Get topics ordered by difficulty
        topics_by_difficulty = self._get_topics_by_difficulty()
        
        for session_idx in range(num_sessions):
            # Select topics based on curriculum
            topic_selection = self._select_curriculum_topics(
                topics_by_difficulty, 
                session_idx, 
                num_sessions, 
                topics_per_session
            )
            
            session_transcendence_scores = []
            
            # Run debates on selected topics
            for topic_id in topic_selection:
                debate_session = self.run_complete_debate(topic_id)
                session_transcendence_scores.append(debate_session.final_transcendence_score)
                
                # Evolve protocols based on performance
                if session_idx % 5 == 0:  # Evolve every 5 sessions
                    self.evolve_agent_protocols()
            
            # Log session progress
            avg_transcendence = np.mean(session_transcendence_scores)
            logger.info(f"Session {session_idx + 1}/{num_sessions} completed. "
                       f"Average transcendence: {avg_transcendence:.4f}")
            
            # Save checkpoint
            if (session_idx + 1) % 10 == 0:
                self.save_debate_checkpoint(session_idx + 1)
        
        logger.info("Curriculum training completed!")
    
    def _get_topics_by_difficulty(self) -> List[str]:
        """Get topics ordered by difficulty level."""
        topics_with_difficulty = []
        for topic_id, topic in self.topic_manager.topics.items():
            topics_with_difficulty.append((topic_id, topic.difficulty_level))
        
        # Sort by difficulty
        topics_with_difficulty.sort(key=lambda x: x[1])
        return [topic_id for topic_id, _ in topics_with_difficulty]
    
    def _select_curriculum_topics(
        self, 
        topics_by_difficulty: List[str], 
        session_idx: int, 
        total_sessions: int, 
        topics_per_session: int
    ) -> List[str]:
        """Select topics for curriculum learning."""
        # Progressive difficulty: start with easy, gradually increase
        progress = session_idx / total_sessions
        max_difficulty_idx = int(progress * len(topics_by_difficulty))
        
        # Select topics within current difficulty range
        available_topics = topics_by_difficulty[:max_difficulty_idx + 1]
        
        # Randomly select topics from available range
        selected = random.sample(
            available_topics, 
            min(topics_per_session, len(available_topics))
        )
        
        return selected
    
    def save_debate_checkpoint(self, session_num: int):
        """Save debate environment checkpoint."""
        checkpoint_dir = "checkpoints/multi_agent_debates"
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        checkpoint = {
            'session_num': session_num,
            'global_metrics': self.global_metrics,
            'session_history': [
                {
                    'session_id': session.session_id,
                    'topic_id': session.topic_id,
                    'final_transcendence_score': session.final_transcendence_score,
                    'duration': session.duration,
                    'num_rounds': len(session.rounds)
                }
                for session in self.session_history[-10:]  # Last 10 sessions
            ],
            'agent_stats': [
                ray.get(agent.get_agent_stats.remote()) 
                for agent in self.agents
            ],
            'timestamp': time.time()
        }
        
        checkpoint_path = os.path.join(checkpoint_dir, f"debate_checkpoint_{session_num}.json")
        with open(checkpoint_path, 'w') as f:
            json.dump(checkpoint, f, indent=2)
        
        logger.info(f"Debate checkpoint saved: {checkpoint_path}")
    
    def get_environment_stats(self) -> Dict[str, Any]:
        """Get comprehensive environment statistics."""
        agent_stats = [ray.get(agent.get_agent_stats.remote()) for agent in self.agents]
        
        return {
            'global_metrics': self.global_metrics,
            'num_active_sessions': len(self.session_history),
            'agent_stats': agent_stats,
            'protocol_distribution': self._get_protocol_distribution(agent_stats),
            'transcendence_trends': self._get_transcendence_trends(),
            'system_stats': self.monitor.get_system_stats()
        }
    
    def _get_protocol_distribution(self, agent_stats: List[Dict]) -> Dict[str, int]:
        """Get distribution of communication protocols."""
        distribution = defaultdict(int)
        for stats in agent_stats:
            protocol = stats['current_protocol']
            distribution[protocol] += 1
        return dict(distribution)
    
    def _get_transcendence_trends(self) -> List[float]:
        """Get transcendence score trends over recent sessions."""
        if not self.session_history:
            return []
        
        recent_sessions = self.session_history[-20:]  # Last 20 sessions
        return [session.final_transcendence_score for session in recent_sessions]
