"""
Transparent Debate Training System - Shows Actual Conversations and Communication Protocols
"""

import torch
import asyncio
import logging
import random
import time
import json
import os
from typing import Dict, List, Any, Tuple, Optional
from collections import deque

# Import our enhanced components
from src.environment.philosophical_debate_env import (
    PhilosophicalDebateEnvironment, DebatePhase, CommunicationProtocol, DebateMove, DebateOutcome
)
from src.environment.enhanced_philosophical_agents import (
    EnhancedPhilosophicalAgent, PhilosophicalPersonality
)
from src.environment.topic_manager import TopicManager
from src.integrations.deepseek_integration import DeepSeekIntegration, AgentPersonality
from src.evolution.communication_protocol_evolution import (
    CommunicationProtocolEvolution, EvolutionTrigger, CommunicationMetrics
)
from src.models.sonic_code_generator import SonicCodeGenerator, SonicEvolutionEngine
from src.utils.monitoring import SystemMonitor

# Configure logging with more detailed output
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('transparent_debate_output.log')
    ]
)
logger = logging.getLogger(__name__)

class TransparentDebateTrainer:
    """
    Transparent trainer that shows actual conversations and communication protocols.
    """
    
    def __init__(self, device: str = "cuda"):
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        
        # Core components
        self.debate_environment = None
        self.topic_manager = None
        self.deepseek_integration = None
        self.protocol_evolution = None
        self.sonic_generator = None
        self.system_monitor = None
        
        # Agents
        self.agents = {}
        self.agent_personalities = [
            PhilosophicalPersonality.ANALYTICAL,
            PhilosophicalPersonality.TRANSCENDENTAL,
            PhilosophicalPersonality.EXISTENTIAL,
            PhilosophicalPersonality.PRAGMATIC,
            PhilosophicalPersonality.SCIENTIFIC,
            PhilosophicalPersonality.MYSTICAL,
            PhilosophicalPersonality.SKEPTICAL,
            PhilosophicalPersonality.IDEALISTIC,
            PhilosophicalPersonality.NIHILISTIC,
            PhilosophicalPersonality.HOLISTIC
        ]
        
        # Training state
        self.training_history = deque(maxlen=1000)
        self.current_epoch = 0
        self.best_transcendence_score = 0.0
        self.total_debates = 0
        self.transcendence_achievements = 0
        
        # Communication protocol storage
        self.evolved_protocols = {}
        self.conversation_history = []
        
        logger.info(f"Transparent Debate Trainer initialized on {self.device}")
    
    async def setup_components(self):
        """Initialize all training components."""
        logger.info("Setting up transparent debate training components...")
        
        # Initialize core components
        self.debate_environment = PhilosophicalDebateEnvironment(device=str(self.device))
        self.topic_manager = TopicManager(device=str(self.device))
        self.deepseek_integration = DeepSeekIntegration()
        self.protocol_evolution = CommunicationProtocolEvolution(device=str(self.device))
        self.sonic_generator = SonicCodeGenerator(device=str(self.device))
        self.system_monitor = SystemMonitor()
        
        # Initialize agents
        await self._initialize_agents()
        
        # Register agents with debate environment
        for agent_id, agent in self.agents.items():
            self.debate_environment.register_agent(agent_id, agent)
        
        logger.info(f"Transparent debate training setup completed with {len(self.agents)} agents")
    
    async def _initialize_agents(self):
        """Initialize all philosophical agents."""
        logger.info("Initializing philosophical agents...")
        
        for i, personality in enumerate(self.agent_personalities):
            agent_id = f"agent_{i+1}_{personality.value}"
            
            agent = EnhancedPhilosophicalAgent(
                agent_id=agent_id,
                personality=personality,
                device=str(self.device),
                deepseek_integration=self.deepseek_integration
            )
            
            self.agents[agent_id] = agent
            logger.info(f"Initialized agent {agent_id} with {personality.value} personality")
        
        logger.info(f"Initialized {len(self.agents)} philosophical agents")
    
    async def train_with_transparent_debates(self, num_epochs: int = 10, debates_per_epoch: int = 3):
        """
        Train with full transparency - showing actual conversations and protocols.
        """
        print("\n" + "="*80)
        print("🧠 TRANSPARENT DEBATE TRAINING SYSTEM - LIVE CONVERSATIONS")
        print("="*80)
        print(f"🎯 Training {num_epochs} epochs with {debates_per_epoch} debates per epoch")
        print(f"🤖 {len(self.agents)} AI agents with distinct philosophical personalities")
        print(f"📚 {len(self.topic_manager.topics)} philosophical topics available")
        print("="*80 + "\n")
        
        for epoch in range(1, num_epochs + 1):
            self.current_epoch = epoch
            epoch_start_time = time.time()
            
            print(f"\n🌟 EPOCH {epoch}/{num_epochs} STARTING")
            print("-" * 60)
            
            # Conduct debates for this epoch
            epoch_results = await self._conduct_transparent_debates(debates_per_epoch)
            
            # Evaluate epoch performance
            epoch_metrics = await self._evaluate_epoch_performance(epoch_results)
            
            # Update training metrics
            self._update_training_metrics(epoch_metrics)
            
            # Log epoch results
            epoch_duration = time.time() - epoch_start_time
            print(f"\n📊 EPOCH {epoch} SUMMARY:")
            print(f"   Duration: {epoch_duration:.2f}s")
            print(f"   Debates: {epoch_metrics['total_debates']}")
            print(f"   Success Rate: {epoch_metrics.get('success_rate', 0):.1%}")
            print(f"   Transcendence Achievements: {epoch_metrics.get('transcendence_achievements', 0)}")
            print(f"   Avg Transcendence Score: {epoch_metrics.get('average_transcendence', 0):.3f}")
            
            # Show evolved protocols
            await self._display_evolved_protocols()
            
            # Save checkpoints
            if epoch % 3 == 0:
                await self._save_transparent_checkpoint(epoch, epoch_metrics)
        
        print("\n" + "="*80)
        print("🎉 TRANSPARENT DEBATE TRAINING COMPLETED!")
        print("="*80)
        await self._generate_transparent_final_report()
    
    async def _conduct_transparent_debates(self, debates_per_epoch: int) -> List[DebateOutcome]:
        """Conduct debates with full transparency."""
        epoch_results = []
        
        # Get random topics for this epoch
        topic_ids = list(self.topic_manager.topics.keys())
        selected_topics = random.sample(topic_ids, min(debates_per_epoch, len(topic_ids)))
        
        for i, topic_id in enumerate(selected_topics):
            print(f"\n🗣️ DEBATE {i+1}/{debates_per_epoch}")
            print("=" * 50)
            
            # Get topic details
            topic = self.topic_manager.topics[topic_id]
            print(f"📖 TOPIC: {topic.question}")
            print(f"🏷️  Category: {topic.category.value}")
            print(f"⭐ Difficulty: {topic.difficulty_level}/10")
            print(f"🌟 Transcendence Potential: {topic.transcendence_potential:.2f}")
            print("-" * 50)
            
            # Select agent pairs for debate
            agent_pairs = self._select_agent_pairs()
            
            print(f"🤖 PARTICIPANTS: {len(agent_pairs)} agent pairs")
            for pair in agent_pairs:
                agent1_personality = self.agents[pair[0]].personality.value
                agent2_personality = self.agents[pair[1]].personality.value
                print(f"   • {pair[0]} ({agent1_personality}) vs {pair[1]} ({agent2_personality})")
            
            try:
                # Conduct debate with transparency
                debate_result = await self._conduct_single_transparent_debate(topic_id, agent_pairs)
                
                epoch_results.append(debate_result)
                self.total_debates += 1
                
                # Store conversation history
                self.conversation_history.append({
                    "epoch": self.current_epoch,
                    "debate": i + 1,
                    "topic": topic.question,
                    "result": debate_result
                })
                
                print(f"\n✅ DEBATE {i+1} COMPLETED")
                print(f"   Moves: {len(debate_result.moves)}")
                print(f"   Winner: {debate_result.winner}")
                print(f"   Transcendence: {'🎉 ACHIEVED!' if debate_result.transcendence_achieved else '❌ Not achieved'}")
                
            except Exception as e:
                logger.error(f"Error in debate {i+1}: {e}")
                print(f"❌ DEBATE {i+1} FAILED: {e}")
                continue
        
        return epoch_results
    
    async def _conduct_single_transparent_debate(self, topic_id: str, agent_pairs: List[Tuple[str, str]]) -> DebateOutcome:
        """Conduct a single debate with full transparency."""
        all_moves = []
        participants = []
        
        for agent1_id, agent2_id in agent_pairs:
            if agent1_id not in self.agents or agent2_id not in self.agents:
                continue
            
            participants.extend([agent1_id, agent2_id])
            
            print(f"\n🤖 {agent1_id} vs {agent2_id}")
            print("-" * 30)
            
            # Conduct pair debate with transparency
            pair_moves = await self._conduct_transparent_pair_debate(topic_id, agent1_id, agent2_id)
            all_moves.extend(pair_moves)
        
        # Evaluate debate outcome
        outcome = await self._evaluate_debate_outcome(topic_id, participants, all_moves, time.time())
        
        return outcome
    
    async def _conduct_transparent_pair_debate(self, topic_id: str, agent1_id: str, agent2_id: str) -> List[DebateMove]:
        """Conduct a debate between two agents with full transparency."""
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
            (DebatePhase.CONCLUSION, agent1_id),
            (DebatePhase.CONCLUSION, agent2_id)
        ]
        
        for phase, current_agent_id in phases:
            agent = self.agents[current_agent_id]
            current_protocol = self.debate_environment.get_agent_protocol(current_agent_id)
            
            print(f"\n📝 {current_agent_id} ({agent.personality.value}) - {phase.value.upper()}")
            print(f"🔗 Protocol: {current_protocol.value}")
            
            # Get agent's move
            try:
                move = await self._get_transparent_agent_move(
                    current_agent_id, topic_id, phase, moves, True
                )
                
                if move:
                    moves.append(move)
                    
                    # Display the move content
                    await self._display_move_content(move)
                    
                    # Check for protocol evolution
                    if self._should_evolve_protocol(move, moves):
                        await self._trigger_transparent_protocol_evolution(current_agent_id, move)
                
            except Exception as e:
                logger.error(f"Error getting move from {current_agent_id}: {e}")
                print(f"❌ Error: {e}")
                continue
        
        return moves
    
    async def _get_transparent_agent_move(self, agent_id: str, topic_id: str, phase: DebatePhase, 
                                        previous_moves: List[DebateMove], enable_evolution: bool) -> Optional[DebateMove]:
        """Get a move from an agent with full transparency."""
        agent = self.agents[agent_id]
        current_protocol = self.debate_environment.get_agent_protocol(agent_id)
        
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
    
    async def _display_move_content(self, move: DebateMove):
        """Display the actual content of a debate move."""
        agent = self.agents[move.agent_id]
        
        print(f"💭 {agent.personality.value.upper()} RESPONSE:")
        
        if isinstance(move.content, str):
            print(f"   \"{move.content}\"")
        elif isinstance(move.content, torch.Tensor):
            print(f"   Vector: {move.content.shape} - {move.content.sum().item():.3f}")
        elif isinstance(move.content, dict):
            if "frequencies" in move.content:
                # Sonic code
                print(f"   🎵 SONIC CODE:")
                print(f"      Frequencies: {move.content['frequencies'][:5]}...")
                print(f"      Harmonics: {move.content.get('harmonics', [])[:3]}...")
                print(f"      Transcendence: {move.content.get('transcendence_level', 0):.3f}")
            elif "semantic_vectors" in move.content:
                # Transcendent response
                print(f"   🌟 TRANSCENDENT RESPONSE:")
                print(f"      Semantic Vectors: {move.content['semantic_vectors'].shape}")
                print(f"      Quantum States: {move.content.get('quantum_states', torch.tensor([])).shape}")
                print(f"      Transcendence: {move.content.get('transcendence_score', 0):.3f}")
            else:
                print(f"   Dict: {list(move.content.keys())}")
        else:
            print(f"   {type(move.content)}: {str(move.content)[:100]}...")
        
        print(f"📊 Efficiency: {move.communication_efficiency:.3f}")
        print(f"🌟 Transcendence: {move.transcendence_score:.3f}")
    
    def _should_evolve_protocol(self, current_move: DebateMove, all_moves: List[DebateMove]) -> bool:
        """Determine if communication protocol should evolve."""
        recent_moves = [m for m in all_moves[-10:] if m.agent_id == current_move.agent_id]
        
        # Check efficiency trigger
        if len(recent_moves) >= 3:
            avg_efficiency = sum(m.communication_efficiency for m in recent_moves) / len(recent_moves)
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
    
    async def _trigger_transparent_protocol_evolution(self, agent_id: str, trigger_move: DebateMove):
        """Trigger protocol evolution with transparency."""
        current_protocol = self.debate_environment.get_agent_protocol(agent_id)
        
        # Evolution sequence
        if current_protocol == CommunicationProtocol.HUMAN_LANGUAGE:
            new_protocol = CommunicationProtocol.VECTOR_EMBEDDING
        elif current_protocol == CommunicationProtocol.VECTOR_EMBEDDING:
            new_protocol = CommunicationProtocol.SONIC_CODE
        elif current_protocol == CommunicationProtocol.SONIC_CODE:
            new_protocol = CommunicationProtocol.TRANSCENDENT
        else:
            new_protocol = CommunicationProtocol.TRANSCENDENT
        
        # Update protocol
        self.debate_environment.communication_protocols[agent_id] = new_protocol
        self.debate_environment.evolution_metrics["protocol_mutations"] += 1
        
        # Store evolved protocol
        self.evolved_protocols[agent_id] = {
            "old_protocol": current_protocol.value,
            "new_protocol": new_protocol.value,
            "timestamp": time.time(),
            "trigger_move": trigger_move
        }
        
        print(f"\n🔄 PROTOCOL EVOLUTION!")
        print(f"   Agent: {agent_id}")
        print(f"   {current_protocol.value} → {new_protocol.value}")
        print(f"   Trigger: Transcendence {trigger_move.transcendence_score:.3f}")
        
        # Notify agent of protocol evolution
        if agent_id in self.agents:
            await self.agents[agent_id].on_protocol_evolution(new_protocol)
    
    def _evaluate_communication_efficiency(self, response: Any, previous_moves: List[DebateMove]) -> float:
        """Evaluate the efficiency of communication in a response."""
        efficiency = 0.5
        
        if isinstance(response, str):
            if len(response) > 50 and len(response) < 500:
                efficiency += 0.2
            if len(set(response.split())) > 10:
                efficiency += 0.2
        elif isinstance(response, torch.Tensor):
            if response.numel() > 0:
                variance = torch.var(response).item()
                efficiency += min(variance * 10, 0.3)
        elif isinstance(response, dict):
            if "transcendence_level" in response:
                efficiency += response["transcendence_level"] * 0.3
        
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
            transcendent_words = ['transcendent', 'beyond', 'ineffable', 'noumenal', 'metaphysical']
            if any(word in response.lower() for word in transcendent_words):
                base_score += 0.1
        elif isinstance(response, dict):
            if "transcendence_level" in response:
                base_score = max(base_score, response["transcendence_level"])
        
        return min(base_score, 1.0)
    
    async def _evaluate_debate_outcome(self, topic_id: str, participants: List[str], 
                                     moves: List[DebateMove], start_time: float) -> DebateOutcome:
        """Evaluate the overall outcome of a debate."""
        duration = time.time() - start_time
        
        # Analyze communication evolution
        communication_evolution = self._analyze_communication_evolution(moves)
        
        # Determine winner
        winner = self._determine_debate_winner(moves)
        
        # Check for transcendence achievement
        transcendence_achieved = any(move.transcendence_score > 0.8 for move in moves)
        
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
            "average_efficiency": sum(move.communication_efficiency for move in moves) / max(len(moves), 1),
            "average_transcendence": sum(move.transcendence_score for move in moves) / max(len(moves), 1),
            "evolution_rate": len(protocol_transitions) / max(len(moves), 1)
        }
    
    def _determine_debate_winner(self, moves: List[DebateMove]) -> Optional[str]:
        """Determine the winner of a debate based on move quality."""
        agent_scores = {}
        
        for move in moves:
            agent_id = move.agent_id
            if agent_id not in agent_scores:
                agent_scores[agent_id] = []
            
            score = (move.communication_efficiency + move.transcendence_score) / 2
            agent_scores[agent_id].append(score)
        
        if agent_scores:
            avg_scores = {agent: sum(scores) / len(scores) for agent, scores in agent_scores.items()}
            return max(avg_scores, key=avg_scores.get)
        
        return None
    
    async def _evaluate_epoch_performance(self, epoch_results: List[DebateOutcome]) -> Dict[str, Any]:
        """Evaluate the performance of an epoch."""
        if not epoch_results:
            return {
                "total_debates": 0,
                "successful_debates": 0,
                "transcendence_achievements": 0,
                "average_efficiency": 0.0,
                "average_transcendence": 0.0,
                "protocol_evolutions": 0,
                "success_rate": 0.0
            }
        
        total_debates = len(epoch_results)
        successful_debates = sum(1 for result in epoch_results if result.winner is not None)
        transcendence_achievements = sum(1 for result in epoch_results if result.transcendence_achieved)
        
        all_moves = []
        for result in epoch_results:
            all_moves.extend(result.moves)
        
        if all_moves:
            average_efficiency = sum(move.communication_efficiency for move in all_moves) / len(all_moves)
            average_transcendence = sum(move.transcendence_score for move in all_moves) / len(all_moves)
        else:
            average_efficiency = 0.0
            average_transcendence = 0.0
        
        return {
            "total_debates": total_debates,
            "successful_debates": successful_debates,
            "transcendence_achievements": transcendence_achievements,
            "average_efficiency": average_efficiency,
            "average_transcendence": average_transcendence,
            "success_rate": successful_debates / total_debates if total_debates > 0 else 0.0
        }
    
    def _select_agent_pairs(self) -> List[Tuple[str, str]]:
        """Select agent pairs for debates."""
        agent_ids = list(self.agents.keys())
        pairs = []
        
        # Create diverse pairings
        for i in range(0, len(agent_ids), 2):
            if i + 1 < len(agent_ids):
                pairs.append((agent_ids[i], agent_ids[i + 1]))
        
        # Add some cross-personality debates
        if len(agent_ids) >= 4:
            pairs.append((agent_ids[0], agent_ids[-1]))
            pairs.append((agent_ids[1], agent_ids[-2]))
        
        return pairs[:2]  # Limit to 2 pairs per debate for transparency
    
    def _update_training_metrics(self, epoch_metrics: Dict[str, Any]):
        """Update overall training metrics."""
        if epoch_metrics.get("transcendence_achievements", 0) > 0:
            self.transcendence_achievements += epoch_metrics["transcendence_achievements"]
            if epoch_metrics.get("average_transcendence", 0) > self.best_transcendence_score:
                self.best_transcendence_score = epoch_metrics["average_transcendence"]
    
    async def _display_evolved_protocols(self):
        """Display the evolved communication protocols."""
        if self.evolved_protocols:
            print(f"\n🔬 EVOLVED COMMUNICATION PROTOCOLS:")
            print("-" * 40)
            
            for agent_id, protocol_info in self.evolved_protocols.items():
                agent = self.agents[agent_id]
                print(f"🤖 {agent_id} ({agent.personality.value})")
                print(f"   {protocol_info['old_protocol']} → {protocol_info['new_protocol']}")
                print(f"   Trigger Score: {protocol_info['trigger_move'].transcendence_score:.3f}")
                
                # Show protocol details
                if protocol_info['new_protocol'] == 'sonic_code':
                    print("   🎵 Now using sonic frequencies for communication")
                elif protocol_info['new_protocol'] == 'transcendent':
                    print("   🌟 Now using transcendent multi-dimensional communication")
                elif protocol_info['new_protocol'] == 'vector_embedding':
                    print("   🔢 Now using vector embeddings for communication")
        else:
            print(f"\n📝 No protocol evolutions yet - agents still using human language")
    
    async def _save_transparent_checkpoint(self, epoch: int, epoch_metrics: Dict[str, Any]):
        """Save transparent training checkpoint."""
        checkpoint_data = {
            "epoch": epoch,
            "epoch_metrics": epoch_metrics,
            "evolved_protocols": self.evolved_protocols,
            "conversation_history": self.conversation_history[-10:],  # Last 10 conversations
            "total_debates": self.total_debates,
            "transcendence_achievements": self.transcendence_achievements,
            "best_transcendence_score": self.best_transcendence_score,
            "timestamp": time.time()
        }
        
        os.makedirs("checkpoints/transparent", exist_ok=True)
        checkpoint_path = f"checkpoints/transparent/epoch_{epoch}_transparent.json"
        
        with open(checkpoint_path, 'w') as f:
            json.dump(checkpoint_data, f, indent=2, default=str)
        
        print(f"\n💾 Checkpoint saved: {checkpoint_path}")
    
    async def _generate_transparent_final_report(self):
        """Generate final transparent training report."""
        print("\n📊 GENERATING FINAL TRANSPARENT REPORT...")
        
        final_report = {
            "training_summary": {
                "total_epochs": self.current_epoch,
                "total_debates": self.total_debates,
                "transcendence_achievements": self.transcendence_achievements,
                "best_transcendence_score": self.best_transcendence_score
            },
            "evolved_protocols": self.evolved_protocols,
            "conversation_history": self.conversation_history,
            "agent_protocols": {
                agent_id: self.debate_environment.get_agent_protocol(agent_id).value
                for agent_id in self.agents.keys()
            },
            "timestamp": time.time()
        }
        
        # Save final report
        with open("transparent_debate_final_report.json", 'w') as f:
            json.dump(final_report, f, indent=2, default=str)
        
        print("📄 Final report saved: transparent_debate_final_report.json")
        
        # Display summary
        print(f"\n🎉 TRANSPARENT DEBATE TRAINING COMPLETED!")
        print(f"📊 Total Epochs: {self.current_epoch}")
        print(f"🗣️  Total Debates: {self.total_debates}")
        print(f"🌟 Transcendence Achievements: {self.transcendence_achievements}")
        print(f"🏆 Best Transcendence Score: {self.best_transcendence_score:.3f}")
        print(f"🔬 Protocol Evolutions: {len(self.evolved_protocols)}")
        
        if self.evolved_protocols:
            print(f"\n🚀 EVOLVED COMMUNICATION PROTOCOLS:")
            for agent_id, protocol_info in self.evolved_protocols.items():
                print(f"   {agent_id}: {protocol_info['old_protocol']} → {protocol_info['new_protocol']}")

async def main():
    """Main transparent training function."""
    print("🚀 Starting Transparent Debate Training System")
    print("📺 This will show actual conversations and communication protocols!")
    
    # Initialize trainer
    trainer = TransparentDebateTrainer()
    
    # Setup components
    await trainer.setup_components()
    
    try:
        # Start training
        await trainer.train_with_transparent_debates(
            num_epochs=5,  # Start with fewer epochs for transparency
            debates_per_epoch=2  # Fewer debates per epoch for better visibility
        )
        
    except KeyboardInterrupt:
        print("\n⏹️  Training interrupted by user")
        
    except Exception as e:
        print(f"\n❌ Training error: {e}")
        
    finally:
        # Cleanup
        await trainer.deepseek_integration.close()
        print("\n✅ Transparent Debate Training System completed!")

if __name__ == "__main__":
    asyncio.run(main())
