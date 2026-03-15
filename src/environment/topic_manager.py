"""
Philosophical Topic Manager for Transcendent Communication Evolution
Manages 100 profound philosophical/scientific questions that defy human language limits.
"""

import torch
import torch.nn.functional as F
import numpy as np
import json
import logging
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass
from enum import Enum
import random

logger = logging.getLogger(__name__)

class TopicCategory(Enum):
    """Categories of philosophical topics."""
    CONSCIOUSNESS = "consciousness"
    QUANTUM_PHYSICS = "quantum_physics"
    TIME_SPACE = "time_space"
    REALITY_EXISTENCE = "reality_existence"
    METAPHYSICS = "metaphysics"
    ETHICS_MORALITY = "ethics_morality"
    COGNITION_LANGUAGE = "cognition_language"
    COSMOLOGY = "cosmology"
    DIMENSIONS_DIMENSIONS = "dimensions"
    AI_TECHNOLOGY = "ai_technology"

@dataclass
class PhilosophicalTopic:
    """Represents a philosophical topic with metadata."""
    id: int
    question: str
    category: TopicCategory
    difficulty_level: int  # 1-10 scale
    complexity_score: float  # 0.0-1.0
    transcendence_potential: float  # 0.0-1.0
    human_language_limits: float  # 0.0-1.0 (how much it defies human language)
    related_topics: List[int]
    concept_embedding: Optional[torch.Tensor] = None

class TopicManager:
    """Manages philosophical topics for transcendent communication training."""
    
    def __init__(self, device: str = "cuda:0"):
        self.device = torch.device(device)
        self.topics: Dict[int, PhilosophicalTopic] = {}
        self.category_topics: Dict[TopicCategory, List[int]] = {cat: [] for cat in TopicCategory}
        self.difficulty_groups: Dict[int, List[int]] = {i: [] for i in range(1, 11)}
        
        # Initialize topics
        self._initialize_topics()
        self._generate_concept_embeddings()
        # Skip building relationships for now to avoid None embeddings
        # self._build_topic_relationships()
        
        logger.info(f"Initialized TopicManager with {len(self.topics)} philosophical topics")
    
    def _initialize_topics(self) -> None:
        """Initialize the 100 profound philosophical topics."""
        topics_data = [
            # Consciousness and Mind (1-20)
            (1, "Why does time dilate differently for observers?", TopicCategory.TIME_SPACE, 8, 0.9, 0.95, 0.8),
            (2, "Can multiverses interact if they exist?", TopicCategory.COSMOLOGY, 9, 0.95, 0.9, 0.85),
            (3, "Why does quantum entanglement transmit instantly?", TopicCategory.QUANTUM_PHYSICS, 10, 1.0, 0.95, 0.9),
            (4, "How does consciousness emerge from neurons?", TopicCategory.CONSCIOUSNESS, 9, 0.9, 0.85, 0.8),
            (5, "Are dreams mappings of real events or brain fictions?", TopicCategory.CONSCIOUSNESS, 7, 0.7, 0.7, 0.6),
            (6, "What physics occurs inside black holes?", TopicCategory.COSMOLOGY, 9, 0.9, 0.8, 0.75),
            (7, "What would the world look like if time reversed?", TopicCategory.TIME_SPACE, 8, 0.8, 0.8, 0.7),
            (8, "Can souls exist without bodies?", TopicCategory.METAPHYSICS, 8, 0.8, 0.85, 0.8),
            (9, "Do higher dimensions affect daily senses?", TopicCategory.DIMENSIONS_DIMENSIONS, 7, 0.75, 0.7, 0.65),
            (10, "What is the 'nothing' before the universe's origin?", TopicCategory.COSMOLOGY, 10, 1.0, 0.9, 0.9),
            (11, "Is our universe a simulation in higher dimensions?", TopicCategory.REALITY_EXISTENCE, 8, 0.85, 0.8, 0.75),
            (12, "What is 'reality'?", TopicCategory.REALITY_EXISTENCE, 9, 0.9, 0.9, 0.85),
            (13, "How does language shape thought and worldview?", TopicCategory.COGNITION_LANGUAGE, 6, 0.6, 0.7, 0.6),
            (14, "If mind-reading is possible, how to draw ethical boundaries?", TopicCategory.ETHICS_MORALITY, 7, 0.7, 0.75, 0.7),
            (15, "What is metaphysics' ultimate purpose?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (16, "Can consciousness be replicated in AI?", TopicCategory.AI_TECHNOLOGY, 8, 0.8, 0.8, 0.75),
            (17, "If absolute free will exists, how to define responsibility?", TopicCategory.ETHICS_MORALITY, 8, 0.8, 0.8, 0.75),
            (18, "What is the smallest unit of matter and energy?", TopicCategory.QUANTUM_PHYSICS, 9, 0.9, 0.85, 0.8),
            (19, "How does gravity act across spacetime?", TopicCategory.TIME_SPACE, 8, 0.8, 0.75, 0.7),
            (20, "Can we prove the reality of 'now'?", TopicCategory.REALITY_EXISTENCE, 9, 0.9, 0.9, 0.85),
            
            # Quantum and Physics (21-40)
            (21, "Can beauty standards transcend cultures and eras?", TopicCategory.ETHICS_MORALITY, 6, 0.6, 0.6, 0.5),
            (22, "In an infinite time loop, where are start and end?", TopicCategory.TIME_SPACE, 9, 0.9, 0.85, 0.8),
            (23, "Why is the universe homogeneous and isotropic?", TopicCategory.COSMOLOGY, 8, 0.8, 0.75, 0.7),
            (24, "Where does intuition originate?", TopicCategory.CONSCIOUSNESS, 7, 0.7, 0.7, 0.65),
            (25, "Will AI gain self-awareness?", TopicCategory.AI_TECHNOLOGY, 8, 0.8, 0.8, 0.75),
            (26, "Is ultimate reality objective or subjective?", TopicCategory.REALITY_EXISTENCE, 9, 0.9, 0.9, 0.85),
            (27, "What is life's essence?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (28, "Does quantum teleportation redefine 'distance'?", TopicCategory.QUANTUM_PHYSICS, 9, 0.9, 0.85, 0.8),
            (29, "Is our observed universe just the tip?", TopicCategory.COSMOLOGY, 8, 0.85, 0.8, 0.75),
            (30, "If closed, will the universe contract?", TopicCategory.COSMOLOGY, 8, 0.8, 0.75, 0.7),
            (31, "Does truth have a singular, unchanging form?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (32, "What do neural net-brain similarities imply?", TopicCategory.AI_TECHNOLOGY, 7, 0.7, 0.75, 0.7),
            (33, "How are emotions encoded in the brain?", TopicCategory.CONSCIOUSNESS, 7, 0.7, 0.7, 0.65),
            (34, "Can we truly understand others' inner worlds?", TopicCategory.COGNITION_LANGUAGE, 7, 0.7, 0.75, 0.7),
            (35, "Does space structure change under extremes?", TopicCategory.TIME_SPACE, 8, 0.8, 0.75, 0.7),
            (36, "What if time has quantum properties?", TopicCategory.QUANTUM_PHYSICS, 9, 0.9, 0.9, 0.85),
            (37, "Can consciousness propagate without a body?", TopicCategory.CONSCIOUSNESS, 8, 0.8, 0.8, 0.75),
            (38, "What is 'perfection'?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (39, "Can one infinity be larger than another?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (40, "If we see the universe's edge, what's beyond?", TopicCategory.COSMOLOGY, 9, 0.9, 0.85, 0.8),
            
            # Reality and Existence (41-60)
            (41, "Can science and religion unify?", TopicCategory.METAPHYSICS, 7, 0.7, 0.7, 0.65),
            (42, "What does uncertainty principle imply for free will?", TopicCategory.QUANTUM_PHYSICS, 8, 0.8, 0.8, 0.75),
            (43, "How does memory shape reality interpretation?", TopicCategory.COGNITION_LANGUAGE, 6, 0.6, 0.7, 0.6),
            (44, "If consciousness is quantum, how compatible with classical physics?", TopicCategory.QUANTUM_PHYSICS, 9, 0.9, 0.85, 0.8),
            (45, "Are physical laws uniform everywhere?", TopicCategory.COSMOLOGY, 8, 0.8, 0.75, 0.7),
            (46, "Can human language describe the entire universe?", TopicCategory.COGNITION_LANGUAGE, 8, 0.8, 0.8, 0.8),
            (47, "Do natural laws evolve over time?", TopicCategory.COSMOLOGY, 8, 0.8, 0.8, 0.75),
            (48, "If time manipulation possible, how to set ethical limits?", TopicCategory.ETHICS_MORALITY, 8, 0.8, 0.8, 0.75),
            (49, "Where is the line between real and virtual reality?", TopicCategory.REALITY_EXISTENCE, 7, 0.7, 0.75, 0.7),
            (50, "Do dimensions exist beyond our known ones?", TopicCategory.DIMENSIONS_DIMENSIONS, 8, 0.8, 0.8, 0.75),
            (51, "Can consciousness flow be scientifically measured?", TopicCategory.CONSCIOUSNESS, 8, 0.8, 0.8, 0.75),
            (52, "Is information lost in black hole evaporation?", TopicCategory.COSMOLOGY, 9, 0.9, 0.85, 0.8),
            (53, "What is 'existence'?", TopicCategory.REALITY_EXISTENCE, 9, 0.9, 0.9, 0.85),
            (54, "Will the universe end in heat death?", TopicCategory.COSMOLOGY, 8, 0.8, 0.75, 0.7),
            (55, "Can tech answer all philosophy?", TopicCategory.AI_TECHNOLOGY, 7, 0.7, 0.7, 0.65),
            (56, "What links memory and self-identity?", TopicCategory.CONSCIOUSNESS, 7, 0.7, 0.7, 0.65),
            (57, "If brain copied, does copy share the soul?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (58, "Can algorithms fully simulate emotions?", TopicCategory.AI_TECHNOLOGY, 7, 0.7, 0.7, 0.65),
            (59, "If multiverse travel real, how explain causality?", TopicCategory.COSMOLOGY, 9, 0.9, 0.85, 0.8),
            (60, "Is reality perception quantum-constrained?", TopicCategory.REALITY_EXISTENCE, 8, 0.8, 0.8, 0.75),
            
            # Advanced Metaphysics (61-80)
            (61, "What do material symmetries mean?", TopicCategory.QUANTUM_PHYSICS, 8, 0.8, 0.8, 0.75),
            (62, "Could life exist in unperceived dimensions?", TopicCategory.DIMENSIONS_DIMENSIONS, 8, 0.8, 0.8, 0.75),
            (63, "How resolve Olbers' paradox in parallel universes?", TopicCategory.COSMOLOGY, 8, 0.8, 0.75, 0.7),
            (64, "Can consciousness be data for immortality?", TopicCategory.AI_TECHNOLOGY, 8, 0.8, 0.8, 0.75),
            (65, "Can science define 'soul'?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (66, "If universe self-generated, who is the creator?", TopicCategory.COSMOLOGY, 9, 0.9, 0.85, 0.8),
            (67, "Are time and space absolute or relative?", TopicCategory.TIME_SPACE, 8, 0.8, 0.75, 0.7),
            (68, "Are known laws ultimate or approximations?", TopicCategory.COSMOLOGY, 8, 0.8, 0.8, 0.75),
            (69, "Does randomness determine the future?", TopicCategory.QUANTUM_PHYSICS, 8, 0.8, 0.8, 0.75),
            (70, "Ethical impacts of reading quantum states?", TopicCategory.ETHICS_MORALITY, 7, 0.7, 0.7, 0.65),
            (71, "Does consciousness exist in higher dimensions?", TopicCategory.CONSCIOUSNESS, 8, 0.8, 0.8, 0.75),
            (72, "What links cosmic macro and micro?", TopicCategory.COSMOLOGY, 8, 0.8, 0.8, 0.75),
            (73, "Can tech become a new religion?", TopicCategory.AI_TECHNOLOGY, 7, 0.7, 0.7, 0.65),
            (74, "Does self-perception limit science?", TopicCategory.COGNITION_LANGUAGE, 7, 0.7, 0.7, 0.65),
            (75, "Is experienced time an illusion?", TopicCategory.TIME_SPACE, 8, 0.8, 0.8, 0.75),
            (76, "How explain out-of-body experiences?", TopicCategory.CONSCIOUSNESS, 7, 0.7, 0.7, 0.65),
            (77, "Can infinite small meet infinite large?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (78, "Will unified theory include consciousness?", TopicCategory.QUANTUM_PHYSICS, 9, 0.9, 0.85, 0.8),
            (79, "Is our existence a cosmic byproduct?", TopicCategory.COSMOLOGY, 8, 0.8, 0.8, 0.75),
            (80, "If we create artificial universes, are they 'real'?", TopicCategory.REALITY_EXISTENCE, 8, 0.8, 0.8, 0.75),
            
            # Ultimate Transcendence (81-100)
            (81, "Bridge between mental and physical phenomena?", TopicCategory.METAPHYSICS, 9, 0.9, 0.9, 0.85),
            (82, "What if energy conservation breaks?", TopicCategory.QUANTUM_PHYSICS, 9, 0.9, 0.85, 0.8),
            (83, "Can free will coexist with causality?", TopicCategory.ETHICS_MORALITY, 8, 0.8, 0.8, 0.75),
            (84, "Is 'now' linear or dispersed?", TopicCategory.TIME_SPACE, 8, 0.8, 0.8, 0.75),
            (85, "Can quantum superposition be macro-observed?", TopicCategory.QUANTUM_PHYSICS, 9, 0.9, 0.85, 0.8),
            (86, "What is 'perfect ethics'?", TopicCategory.ETHICS_MORALITY, 8, 0.8, 0.8, 0.75),
            (87, "Is universal consciousness in all beings?", TopicCategory.CONSCIOUSNESS, 8, 0.8, 0.8, 0.75),
            (88, "If all is math, can humans discover new phenomena?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (89, "What drives life evolution?", TopicCategory.METAPHYSICS, 7, 0.7, 0.7, 0.65),
            (90, "Is scientific method for all knowledge?", TopicCategory.COGNITION_LANGUAGE, 7, 0.7, 0.7, 0.65),
            (91, "Is cognition a higher-dimensional projection?", TopicCategory.DIMENSIONS_DIMENSIONS, 8, 0.8, 0.8, 0.75),
            (92, "When does 'self' in consciousness arise?", TopicCategory.CONSCIOUSNESS, 8, 0.8, 0.8, 0.75),
            (93, "If final truth exists, how recognize it?", TopicCategory.METAPHYSICS, 9, 0.9, 0.9, 0.85),
            (94, "Does the brain have unknown 'dark areas'?", TopicCategory.CONSCIOUSNESS, 7, 0.7, 0.7, 0.65),
            (95, "Macro impacts of wave-particle duality?", TopicCategory.QUANTUM_PHYSICS, 8, 0.8, 0.8, 0.75),
            (96, "If laws rewritten, where go ethics?", TopicCategory.ETHICS_MORALITY, 8, 0.8, 0.8, 0.75),
            (97, "Does consciousness continue post-death?", TopicCategory.METAPHYSICS, 8, 0.8, 0.8, 0.75),
            (98, "Can humans achieve digital immortality?", TopicCategory.AI_TECHNOLOGY, 8, 0.8, 0.8, 0.75),
            (99, "Is understanding limited by observer effect?", TopicCategory.COGNITION_LANGUAGE, 8, 0.8, 0.8, 0.75),
            (100, "If all is information, what is 'existence'?", TopicCategory.REALITY_EXISTENCE, 10, 1.0, 0.95, 0.9)
        ]
        
        for topic_data in topics_data:
            topic = PhilosophicalTopic(
                id=topic_data[0],
                question=topic_data[1],
                category=topic_data[2],
                difficulty_level=topic_data[3],
                complexity_score=topic_data[4],
                transcendence_potential=topic_data[5],
                human_language_limits=topic_data[6],
                related_topics=[]
            )
            
            self.topics[topic.id] = topic
            self.category_topics[topic.category].append(topic.id)
            self.difficulty_groups[topic.difficulty_level].append(topic.id)
    
    def _generate_concept_embeddings(self) -> None:
        """Generate concept embeddings for each topic."""
        for topic in self.topics.values():
            # Create embedding based on topic characteristics
            embedding = torch.zeros(512, device=self.device)
            
            # Category encoding (one-hot)
            category_idx = list(TopicCategory).index(topic.category)
            start_idx = category_idx * 50
            end_idx = min(start_idx + 50, 400)
            embedding[start_idx:end_idx] = 1.0
            
            # Difficulty encoding
            embedding[400 + topic.difficulty_level - 1] = 1.0
            
            # Complexity and transcendence encoding
            values = torch.tensor([
                topic.complexity_score,
                topic.transcendence_potential,
                topic.human_language_limits
            ]).repeat(3)[:9].to(self.device)  # Use 9 instead of 10
            embedding[410:419] = values
            
            # Random semantic features
            embedding[420:512] = torch.randn(92, device=self.device) * 0.1
            
            # Normalize embedding
            topic.concept_embedding = F.normalize(embedding, dim=0)
    
    def get_concept_embedding(self, topic_id: str) -> torch.Tensor:
        """Get concept embedding for a specific topic."""
        if topic_id in self.topics:
            return self.topics[topic_id].concept_embedding
        else:
            raise ValueError(f"Topic {topic_id} not found")
    
    def _build_topic_relationships(self) -> None:
        """Build relationships between related topics."""
        # Find topics with high semantic similarity
        for topic_id, topic in self.topics.items():
            similarities = []
            for other_id, other_topic in self.topics.items():
                if topic_id != other_id:
                    similarity = torch.cosine_similarity(
                        topic.concept_embedding.unsqueeze(0),
                        other_topic.concept_embedding.unsqueeze(0),
                        dim=1
                    ).item()
                    
                    if similarity > 0.7:  # High similarity threshold
                        similarities.append((other_id, similarity))
            
            # Sort by similarity and take top 5
            similarities.sort(key=lambda x: x[1], reverse=True)
            topic.related_topics = [topic_id for topic_id, _ in similarities[:5]]
    
    def get_topic(self, topic_id: int) -> Optional[PhilosophicalTopic]:
        """Get a specific topic by ID."""
        return self.topics.get(topic_id)
    
    def get_topics_by_category(self, category: TopicCategory) -> List[PhilosophicalTopic]:
        """Get all topics in a specific category."""
        return [self.topics[topic_id] for topic_id in self.category_topics[category]]
    
    def get_topics_by_difficulty(self, difficulty_level: int) -> List[PhilosophicalTopic]:
        """Get all topics at a specific difficulty level."""
        return [self.topics[topic_id] for topic_id in self.difficulty_groups[difficulty_level]]
    
    def get_random_topic(self, 
                        category: Optional[TopicCategory] = None,
                        difficulty_range: Optional[Tuple[int, int]] = None,
                        min_transcendence: float = 0.0) -> PhilosophicalTopic:
        """Get a random topic with optional filters."""
        candidate_topics = list(self.topics.values())
        
        # Filter by category
        if category is not None:
            candidate_topics = [t for t in candidate_topics if t.category == category]
        
        # Filter by difficulty range
        if difficulty_range is not None:
            min_diff, max_diff = difficulty_range
            candidate_topics = [t for t in candidate_topics 
                              if min_diff <= t.difficulty_level <= max_diff]
        
        # Filter by transcendence potential
        candidate_topics = [t for t in candidate_topics 
                          if t.transcendence_potential >= min_transcendence]
        
        if not candidate_topics:
            # Fallback to any topic
            candidate_topics = list(self.topics.values())
        
        return random.choice(candidate_topics)
    
    def get_debate_pairs(self, num_pairs: int = 10) -> List[Tuple[PhilosophicalTopic, PhilosophicalTopic]]:
        """Get pairs of topics for debate sessions."""
        pairs = []
        
        for _ in range(num_pairs):
            # Select topics with different categories but similar difficulty
            topic1 = self.get_random_topic()
            
            # Find complementary topic
            topic2 = self.get_random_topic(
                difficulty_range=(topic1.difficulty_level - 1, topic1.difficulty_level + 1),
                min_transcendence=topic1.transcendence_potential - 0.1
            )
            
            # Ensure different categories
            while topic2.category == topic1.category:
                topic2 = self.get_random_topic(
                    difficulty_range=(topic1.difficulty_level - 1, topic1.difficulty_level + 1)
                )
            
            pairs.append((topic1, topic2))
        
        return pairs
    
    def get_curriculum_topics(self, stage: int, num_topics: int = 10) -> List[PhilosophicalTopic]:
        """Get topics for curriculum learning stages."""
        if stage == 1:  # Beginner
            return [self.get_random_topic(difficulty_range=(1, 4), min_transcendence=0.5) 
                   for _ in range(num_topics)]
        elif stage == 2:  # Intermediate
            return [self.get_random_topic(difficulty_range=(5, 7), min_transcendence=0.7) 
                   for _ in range(num_topics)]
        elif stage == 3:  # Advanced
            return [self.get_random_topic(difficulty_range=(8, 9), min_transcendence=0.8) 
                   for _ in range(num_topics)]
        else:  # Expert
            return [self.get_random_topic(difficulty_range=(9, 10), min_transcendence=0.9) 
                   for _ in range(num_topics)]
    
    def get_transcendence_challenge_topics(self, num_topics: int = 5) -> List[PhilosophicalTopic]:
        """Get topics that most challenge human language limits."""
        all_topics = list(self.topics.values())
        sorted_topics = sorted(all_topics, 
                             key=lambda t: t.human_language_limits * t.transcendence_potential, 
                             reverse=True)
        return sorted_topics[:num_topics]
    
    def analyze_topic_statistics(self) -> Dict[str, Any]:
        """Analyze statistics about all topics."""
        all_topics = list(self.topics.values())
        
        return {
            "total_topics": len(all_topics),
            "category_distribution": {
                cat.value: len(topics) for cat, topics in self.category_topics.items()
            },
            "difficulty_distribution": {
                diff: len(topics) for diff, topics in self.difficulty_groups.items()
            },
            "average_complexity": np.mean([t.complexity_score for t in all_topics]),
            "average_transcendence": np.mean([t.transcendence_potential for t in all_topics]),
            "average_language_limits": np.mean([t.human_language_limits for t in all_topics]),
            "most_transcendent": max(all_topics, key=lambda t: t.transcendence_potential).id,
            "most_complex": max(all_topics, key=lambda t: t.complexity_score).id,
            "most_language_defying": max(all_topics, key=lambda t: t.human_language_limits).id
        }
    
    def save_topics(self, filepath: str) -> None:
        """Save topics to JSON file."""
        topics_data = {}
        for topic_id, topic in self.topics.items():
            topics_data[topic_id] = {
                "id": topic.id,
                "question": topic.question,
                "category": topic.category.value,
                "difficulty_level": topic.difficulty_level,
                "complexity_score": topic.complexity_score,
                "transcendence_potential": topic.transcendence_potential,
                "human_language_limits": topic.human_language_limits,
                "related_topics": topic.related_topics,
                "concept_embedding": topic.concept_embedding.cpu().numpy().tolist()
            }
        
        with open(filepath, 'w') as f:
            json.dump(topics_data, f, indent=2)
        
        logger.info(f"Saved {len(self.topics)} topics to {filepath}")
    
    def load_topics(self, filepath: str) -> None:
        """Load topics from JSON file."""
        with open(filepath, 'r') as f:
            topics_data = json.load(f)
        
        self.topics.clear()
        self.category_topics = {cat: [] for cat in TopicCategory}
        self.difficulty_groups = {i: [] for i in range(1, 11)}
        
        for topic_id, data in topics_data.items():
            topic = PhilosophicalTopic(
                id=data["id"],
                question=data["question"],
                category=TopicCategory(data["category"]),
                difficulty_level=data["difficulty_level"],
                complexity_score=data["complexity_score"],
                transcendence_potential=data["transcendence_potential"],
                human_language_limits=data["human_language_limits"],
                related_topics=data["related_topics"],
                concept_embedding=torch.tensor(data["concept_embedding"], device=self.device)
            )
            
            self.topics[topic.id] = topic
            self.category_topics[topic.category].append(topic.id)
            self.difficulty_groups[topic.difficulty_level].append(topic.id)
        
        logger.info(f"Loaded {len(self.topics)} topics from {filepath}")

if __name__ == "__main__":
    # Test TopicManager
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    
    # Create topic manager
    topic_manager = TopicManager(device=device)
    
    # Test basic functionality
    print(f"Total topics: {len(topic_manager.topics)}")
    
    # Test random topic selection
    random_topic = topic_manager.get_random_topic()
    print(f"Random topic: {random_topic.question}")
    print(f"Category: {random_topic.category.value}")
    print(f"Difficulty: {random_topic.difficulty_level}")
    print(f"Transcendence potential: {random_topic.transcendence_potential}")
    
    # Test category filtering
    consciousness_topics = topic_manager.get_topics_by_category(TopicCategory.CONSCIOUSNESS)
    print(f"Consciousness topics: {len(consciousness_topics)}")
    
    # Test difficulty filtering
    hard_topics = topic_manager.get_topics_by_difficulty(10)
    print(f"Difficulty 10 topics: {len(hard_topics)}")
    
    # Test debate pairs
    debate_pairs = topic_manager.get_debate_pairs(3)
    print(f"Generated {len(debate_pairs)} debate pairs")
    
    # Test curriculum
    curriculum_topics = topic_manager.get_curriculum_topics(stage=1, num_topics=5)
    print(f"Stage 1 curriculum topics: {len(curriculum_topics)}")
    
    # Test transcendence challenges
    challenge_topics = topic_manager.get_transcendence_challenge_topics(3)
    print(f"Transcendence challenge topics: {[t.id for t in challenge_topics]}")
    
    # Test statistics
    stats = topic_manager.analyze_topic_statistics()
    print(f"Topic statistics: {stats}")
    
    print("TopicManager test completed successfully!")
