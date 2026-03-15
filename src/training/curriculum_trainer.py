"""
Curriculum Learning System for Transcendent Communication Evolution
Implements adaptive difficulty progression for philosophical debate training.
"""

import torch
import numpy as np
import logging
from typing import Dict, List, Tuple, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import random
import time
from collections import deque
import threading

from ..environment.topic_manager import TopicManager, PhilosophicalTopic, TopicCategory
from ..environment.transcendent_debate_env import TranscendentDebateEnvironment, DebateResult
from ..utils.monitoring import RealTimeMonitor, MetricType

logger = logging.getLogger(__name__)

class CurriculumStage(Enum):
    """Stages of curriculum learning."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"
    TRANSCENDENT = "transcendent"

class DifficultyAdjustment(Enum):
    """Methods for adjusting difficulty."""
    LINEAR = "linear"
    EXPONENTIAL = "exponential"
    ADAPTIVE = "adaptive"
    PERFORMANCE_BASED = "performance_based"

@dataclass
class CurriculumConfig:
    """Configuration for curriculum learning."""
    # Stage parameters
    max_stage_duration: int = 100  # epochs per stage
    performance_threshold: float = 0.8  # threshold to advance stage
    regression_threshold: float = 0.3  # threshold to regress stage
    
    # Difficulty parameters
    difficulty_adjustment: DifficultyAdjustment = DifficultyAdjustment.ADAPTIVE
    difficulty_increment: float = 0.1
    max_difficulty: float = 1.0
    min_difficulty: float = 0.1
    
    # Topic selection parameters
    topics_per_epoch: int = 10
    category_balance: bool = True
    diversity_weight: float = 0.3
    
    # Performance tracking
    performance_window: int = 10  # epochs to consider for performance
    convergence_threshold: float = 0.05
    
    # Hardware optimization
    device: str = "cuda:0"
    num_workers: int = 20

@dataclass
class CurriculumStage:
    """Represents a curriculum learning stage."""
    stage_id: str
    stage_type: CurriculumStage
    difficulty_level: float
    topic_categories: List[TopicCategory]
    min_transcendence: float
    max_transcendence: float
    performance_target: float
    completion_criteria: Dict[str, float]
    current_epoch: int
    best_performance: float
    performance_history: List[float]

class CurriculumTrainer:
    """
    Curriculum learning trainer for transcendent communication evolution.
    Implements adaptive difficulty progression and topic selection.
    """
    
    def __init__(
        self,
        config: CurriculumConfig,
        topic_manager: TopicManager,
        debate_environment: TranscendentDebateEnvironment,
        monitor: Optional[RealTimeMonitor] = None
    ):
        self.config = config
        self.topic_manager = topic_manager
        self.debate_environment = debate_environment
        self.monitor = monitor
        
        # Curriculum stages
        self.stages = self._initialize_curriculum_stages()
        self.current_stage_index = 0
        self.current_stage = self.stages[0]
        
        # Performance tracking
        self.performance_history: deque = deque(maxlen=config.performance_window)
        self.stage_transitions: List[Dict[str, Any]] = []
        
        # Topic selection
        self.topic_selection_history: List[PhilosophicalTopic] = []
        self.category_usage_count: Dict[TopicCategory, int] = {cat: 0 for cat in TopicCategory}
        
        # Threading
        self.lock = threading.Lock()
        
        logger.info(f"CurriculumTrainer initialized with {len(self.stages)} stages")
    
    def _initialize_curriculum_stages(self) -> List[CurriculumStage]:
        """Initialize curriculum learning stages."""
        stages = [
            CurriculumStage(
                stage_id="beginner_1",
                stage_type=CurriculumStage.BEGINNER,
                difficulty_level=0.2,
                topic_categories=[TopicCategory.COGNITION_LANGUAGE, TopicCategory.ETHICS_MORALITY],
                min_transcendence=0.3,
                max_transcendence=0.5,
                performance_target=0.6,
                completion_criteria={"avg_score": 0.6, "consistency": 0.7},
                current_epoch=0,
                best_performance=0.0,
                performance_history=[]
            ),
            CurriculumStage(
                stage_id="beginner_2",
                stage_type=CurriculumStage.BEGINNER,
                difficulty_level=0.4,
                topic_categories=[TopicCategory.CONSCIOUSNESS, TopicCategory.AI_TECHNOLOGY],
                min_transcendence=0.4,
                max_transcendence=0.6,
                performance_target=0.7,
                completion_criteria={"avg_score": 0.7, "consistency": 0.75},
                current_epoch=0,
                best_performance=0.0,
                performance_history=[]
            ),
            CurriculumStage(
                stage_id="intermediate_1",
                stage_type=CurriculumStage.INTERMEDIATE,
                difficulty_level=0.6,
                topic_categories=[TopicCategory.QUANTUM_PHYSICS, TopicCategory.TIME_SPACE],
                min_transcendence=0.5,
                max_transcendence=0.7,
                performance_target=0.75,
                completion_criteria={"avg_score": 0.75, "consistency": 0.8},
                current_epoch=0,
                best_performance=0.0,
                performance_history=[]
            ),
            CurriculumStage(
                stage_id="intermediate_2",
                stage_type=CurriculumStage.INTERMEDIATE,
                difficulty_level=0.7,
                topic_categories=[TopicCategory.METAPHYSICS, TopicCategory.REALITY_EXISTENCE],
                min_transcendence=0.6,
                max_transcendence=0.8,
                performance_target=0.8,
                completion_criteria={"avg_score": 0.8, "consistency": 0.85},
                current_epoch=0,
                best_performance=0.0,
                performance_history=[]
            ),
            CurriculumStage(
                stage_id="advanced_1",
                stage_type=CurriculumStage.ADVANCED,
                difficulty_level=0.8,
                topic_categories=[TopicCategory.COSMOLOGY, TopicCategory.DIMENSIONS_DIMENSIONS],
                min_transcendence=0.7,
                max_transcendence=0.9,
                performance_target=0.85,
                completion_criteria={"avg_score": 0.85, "consistency": 0.9},
                current_epoch=0,
                best_performance=0.0,
                performance_history=[]
            ),
            CurriculumStage(
                stage_id="advanced_2",
                stage_type=CurriculumStage.ADVANCED,
                difficulty_level=0.9,
                topic_categories=list(TopicCategory),  # All categories
                min_transcendence=0.8,
                max_transcendence=0.95,
                performance_target=0.9,
                completion_criteria={"avg_score": 0.9, "consistency": 0.95},
                current_epoch=0,
                best_performance=0.0,
                performance_history=[]
            ),
            CurriculumStage(
                stage_id="expert",
                stage_type=CurriculumStage.EXPERT,
                difficulty_level=0.95,
                topic_categories=list(TopicCategory),  # All categories
                min_transcendence=0.9,
                max_transcendence=1.0,
                performance_target=0.95,
                completion_criteria={"avg_score": 0.95, "consistency": 0.98},
                current_epoch=0,
                best_performance=0.0,
                performance_history=[]
            ),
            CurriculumStage(
                stage_id="transcendent",
                stage_type=CurriculumStage.TRANSCENDENT,
                difficulty_level=1.0,
                topic_categories=list(TopicCategory),  # All categories
                min_transcendence=0.95,
                max_transcendence=1.0,
                performance_target=0.98,
                completion_criteria={"avg_score": 0.98, "consistency": 0.99},
                current_epoch=0,
                best_performance=0.0,
                performance_history=[]
            )
        ]
        
        return stages
    
    def select_topics_for_epoch(self) -> List[PhilosophicalTopic]:
        """Select topics for current epoch based on curriculum stage."""
        selected_topics = []
        
        # Get topics based on current stage
        for _ in range(self.config.topics_per_epoch):
            topic = self._select_topic_for_stage()
            if topic:
                selected_topics.append(topic)
        
        # Update selection history
        self.topic_selection_history.extend(selected_topics)
        
        return selected_topics
    
    def _select_topic_for_stage(self) -> Optional[PhilosophicalTopic]:
        """Select a single topic for the current stage."""
        stage = self.current_stage
        
        # Filter topics by stage criteria
        candidate_topics = []
        
        for topic_id, topic in self.topic_manager.topics.items():
            # Check category match
            if stage.topic_categories and topic.category not in stage.topic_categories:
                continue
            
            # Check transcendence range
            if not (stage.min_transcendence <= topic.transcendence_potential <= stage.max_transcendence):
                continue
            
            # Check difficulty level
            difficulty_score = (topic.difficulty_level / 10.0) * stage.difficulty_level
            if difficulty_score < stage.difficulty_level * 0.8:
                continue
            
            candidate_topics.append(topic)
        
        if not candidate_topics:
            # Fallback to any topic if no candidates
            return self.topic_manager.get_random_topic(
                difficulty_range=(int(stage.difficulty_level * 10), 10),
                min_transcendence=stage.min_transcendence
            )
        
        # Apply diversity selection
        if self.config.category_balance:
            topic = self._select_with_diversity(candidate_topics)
        else:
            topic = random.choice(candidate_topics)
        
        # Update category usage
        if topic:
            self.category_usage_count[topic.category] += 1
        
        return topic
    
    def _select_with_diversity(self, candidate_topics: List[PhilosophicalTopic]) -> PhilosophicalTopic:
        """Select topic with diversity consideration."""
        # Calculate category diversity scores
        category_scores = {}
        
        for topic in candidate_topics:
            category = topic.category
            
            # Lower usage count = higher diversity score
            usage_count = self.category_usage_count[category]
            diversity_score = 1.0 / (1.0 + usage_count)
            
            # Combine with topic quality
            quality_score = topic.transcendence_potential * topic.complexity_score
            
            category_scores[topic] = diversity_score * self.config.diversity_weight + quality_score * (1 - self.config.diversity_weight)
        
        # Select topic with highest combined score
        best_topic = max(candidate_topics, key=lambda t: category_scores[t])
        
        return best_topic
    
    def run_curriculum_epoch(self) -> Dict[str, Any]:
        """Run one epoch of curriculum learning."""
        epoch_start_time = time.time()
        
        # Select topics for this epoch
        selected_topics = self.select_topics_for_epoch()
        
        # Run debates on selected topics
        debate_results = []
        epoch_scores = []
        
        for topic in selected_topics:
            try:
                # Run debate
                debate_result = self.debate_environment.run_complete_debate(
                    topic=topic,
                    max_rounds=5
                )
                
                debate_results.append(debate_result)
                epoch_scores.append(debate_result.overall_score)
                
                logger.info(f"Debate completed on topic {topic.id}: Score {debate_result.overall_score:.4f}")
                
            except Exception as e:
                logger.error(f"Error in debate for topic {topic.id}: {e}")
                continue
        
        # Calculate epoch metrics
        avg_score = np.mean(epoch_scores) if epoch_scores else 0.0
        best_score = max(epoch_scores) if epoch_scores else 0.0
        score_consistency = 1.0 - np.std(epoch_scores) if len(epoch_scores) > 1 else 1.0
        
        # Update performance history
        self.performance_history.append(avg_score)
        
        # Update current stage
        self._update_current_stage(avg_score, score_consistency)
        
        # Log metrics
        if self.monitor:
            self.monitor.log_metric("curriculum/avg_score", avg_score, MetricType.TRAINING)
            self.monitor.log_metric("curriculum/best_score", best_score, MetricType.TRAINING)
            self.monitor.log_metric("curriculum/score_consistency", score_consistency, MetricType.TRAINING)
            self.monitor.log_metric("curriculum/current_stage_difficulty", self.current_stage.difficulty_level, MetricType.TRAINING)
            self.monitor.log_metric("curriculum/stage_progress", self.current_stage.current_epoch / self.config.max_stage_duration, MetricType.TRAINING)
        
        epoch_duration = time.time() - epoch_start_time
        
        epoch_metrics = {
            "epoch": self.current_stage.current_epoch,
            "stage": self.current_stage.stage_id,
            "avg_score": avg_score,
            "best_score": best_score,
            "score_consistency": score_consistency,
            "num_debates": len(debate_results),
            "selected_topics": [t.id for t in selected_topics],
            "epoch_duration": epoch_duration,
            "stage_completion": self._calculate_stage_completion()
        }
        
        return epoch_metrics
    
    def _update_current_stage(self, avg_score: float, consistency: float) -> None:
        """Update current stage based on performance."""
        stage = self.current_stage
        
        # Update stage metrics
        stage.performance_history.append(avg_score)
        stage.current_epoch += 1
        
        if avg_score > stage.best_performance:
            stage.best_performance = avg_score
        
        # Check for stage advancement
        if self._should_advance_stage(stage, avg_score, consistency):
            self._advance_to_next_stage()
        
        # Check for stage regression
        elif self._should_regress_stage(stage, avg_score, consistency):
            self._regress_to_previous_stage()
    
    def _should_advance_stage(self, stage: CurriculumStage, avg_score: float, consistency: float) -> bool:
        """Check if should advance to next stage."""
        # Check completion criteria
        for criterion, target in stage.completion_criteria.items():
            if criterion == "avg_score" and avg_score < target:
                return False
            elif criterion == "consistency" and consistency < target:
                return False
        
        # Check if performance is consistently good
        if len(stage.performance_history) >= 5:
            recent_performance = stage.performance_history[-5:]
            if all(score >= target for score in recent_performance):
                return True
        
        # Check if max duration reached with good performance
        if stage.current_epoch >= self.config.max_stage_duration and avg_score >= stage.performance_target:
            return True
        
        return False
    
    def _should_regress_stage(self, stage: CurriculumStage, avg_score: float, consistency: float) -> bool:
        """Check if should regress to previous stage."""
        # Check if performance is too low
        if avg_score < self.config.regression_threshold:
            return True
        
        # Check if performance is consistently declining
        if len(stage.performance_history) >= 10:
            recent_performance = stage.performance_history[-10:]
            if np.mean(recent_performance[-5:]) < np.mean(recent_performance[:5]) - 0.1:
                return True
        
        return False
    
    def _advance_to_next_stage(self) -> None:
        """Advance to the next curriculum stage."""
        if self.current_stage_index < len(self.stages) - 1:
            old_stage = self.current_stage
            self.current_stage_index += 1
            self.current_stage = self.stages[self.current_stage_index]
            
            # Record transition
            transition = {
                "timestamp": time.time(),
                "from_stage": old_stage.stage_id,
                "to_stage": self.current_stage.stage_id,
                "reason": "advancement",
                "performance": old_stage.best_performance,
                "epochs_in_stage": old_stage.current_epoch
            }
            self.stage_transitions.append(transition)
            
            logger.info(f"Advanced to stage {self.current_stage.stage_id} (difficulty: {self.current_stage.difficulty_level:.2f})")
            
            # Log transition
            if self.monitor:
                self.monitor.log_metric("curriculum/stage_transition", self.current_stage_index, MetricType.TRAINING)
    
    def _regress_to_previous_stage(self) -> None:
        """Regress to the previous curriculum stage."""
        if self.current_stage_index > 0:
            old_stage = self.current_stage
            self.current_stage_index -= 1
            self.current_stage = self.stages[self.current_stage_index]
            
            # Record transition
            transition = {
                "timestamp": time.time(),
                "from_stage": old_stage.stage_id,
                "to_stage": self.current_stage.stage_id,
                "reason": "regression",
                "performance": old_stage.performance_history[-1] if old_stage.performance_history else 0.0,
                "epochs_in_stage": old_stage.current_epoch
            }
            self.stage_transitions.append(transition)
            
            logger.info(f"Regressed to stage {self.current_stage.stage_id} (difficulty: {self.current_stage.difficulty_level:.2f})")
            
            # Log transition
            if self.monitor:
                self.monitor.log_metric("curriculum/stage_transition", self.current_stage_index, MetricType.TRAINING)
    
    def _calculate_stage_completion(self) -> float:
        """Calculate completion percentage of current stage."""
        stage = self.current_stage
        completion = min(stage.current_epoch / self.config.max_stage_duration, 1.0)
        
        # Adjust based on performance
        if stage.performance_history:
            recent_performance = stage.performance_history[-5:] if len(stage.performance_history) >= 5 else stage.performance_history
            avg_recent = np.mean(recent_performance)
            
            # If performing well, accelerate completion
            if avg_recent >= stage.performance_target:
                completion = min(completion * 1.2, 1.0)
        
        return completion
    
    def train_curriculum(
        self,
        max_epochs: Optional[int] = None,
        early_stopping: bool = True
    ) -> List[Dict[str, Any]]:
        """Train using curriculum learning approach."""
        if max_epochs is None:
            max_epochs = len(self.stages) * self.config.max_stage_duration
        
        logger.info(f"Starting curriculum training for {max_epochs} epochs")
        
        training_results = []
        consecutive_no_improvement = 0
        best_overall_performance = 0.0
        
        for epoch in range(max_epochs):
            try:
                # Run curriculum epoch
                epoch_metrics = self.run_curriculum_epoch()
                training_results.append(epoch_metrics)
                
                # Check for improvement
                current_performance = epoch_metrics["avg_score"]
                if current_performance > best_overall_performance:
                    best_overall_performance = current_performance
                    consecutive_no_improvement = 0
                else:
                    consecutive_no_improvement += 1
                
                # Log progress
                logger.info(
                    f"Epoch {epoch+1}/{max_epochs}: "
                    f"Stage {epoch_metrics['stage']} "
                    f"(Difficulty: {self.current_stage.difficulty_level:.2f}), "
                    f"Score: {current_performance:.4f}, "
                    f"Completion: {epoch_metrics['stage_completion']:.2f}"
                )
                
                # Early stopping
                if early_stopping and consecutive_no_improvement >= 50:
                    logger.info("Early stopping triggered due to no improvement")
                    break
                
                # Check if reached transcendent stage
                if self.current_stage_index == len(self.stages) - 1:
                    logger.info("Reached transcendent stage - curriculum training complete")
                    break
                
            except Exception as e:
                logger.error(f"Error in epoch {epoch}: {e}")
                continue
        
        logger.info(f"Curriculum training completed. Best performance: {best_overall_performance:.4f}")
        
        return training_results
    
    def get_curriculum_statistics(self) -> Dict[str, Any]:
        """Get comprehensive curriculum learning statistics."""
        return {
            "current_stage": {
                "stage_id": self.current_stage.stage_id,
                "stage_type": self.current_stage.stage_type.value,
                "difficulty_level": self.current_stage.difficulty_level,
                "current_epoch": self.current_stage.current_epoch,
                "best_performance": self.current_stage.best_performance,
                "completion_percentage": self._calculate_stage_completion()
            },
            "overall_progress": {
                "stage_index": self.current_stage_index,
                "total_stages": len(self.stages),
                "overall_completion": (self.current_stage_index + 1) / len(self.stages)
            },
            "performance_trends": {
                "recent_avg_performance": np.mean(list(self.performance_history)[-10:]) if self.performance_history else 0.0,
                "performance_consistency": 1.0 - np.std(list(self.performance_history)) if len(self.performance_history) > 1 else 1.0,
                "performance_trend": self._calculate_performance_trend()
            },
            "stage_transitions": self.stage_transitions,
            "topic_diversity": {
                "total_topics_used": len(self.topic_selection_history),
                "category_distribution": dict(self.category_usage_count),
                "transcendence_range": self._get_transcendence_range()
            }
        }
    
    def _calculate_performance_trend(self) -> float:
        """Calculate performance trend over recent epochs."""
        if len(self.performance_history) < 10:
            return 0.0
        
        recent_performance = list(self.performance_history)[-10:]
        x = np.arange(len(recent_performance))
        trend = np.polyfit(x, recent_performance, 1)[0]
        
        return trend
    
    def _get_transcendence_range(self) -> Dict[str, float]:
        """Get transcendence range of topics used."""
        if not self.topic_selection_history:
            return {"min": 0.0, "max": 0.0, "avg": 0.0}
        
        transcendence_values = [topic.transcendence_potential for topic in self.topic_selection_history]
        
        return {
            "min": np.min(transcendence_values),
            "max": np.max(transcendence_values),
            "avg": np.mean(transcendence_values)
        }
    
    def save_curriculum_state(self, filepath: str) -> None:
        """Save curriculum learning state."""
        import json
        
        state = {
            "config": self.config.__dict__,
            "current_stage_index": self.current_stage_index,
            "performance_history": list(self.performance_history),
            "stage_transitions": self.stage_transitions,
            "topic_selection_history": [t.id for t in self.topic_selection_history],
            "category_usage_count": {cat.value: count for cat, count in self.category_usage_count.items()},
            "stages": []
        }
        
        # Save stage information
        for stage in self.stages:
            stage_data = {
                "stage_id": stage.stage_id,
                "stage_type": stage.stage_type.value,
                "difficulty_level": stage.difficulty_level,
                "topic_categories": [cat.value for cat in stage.topic_categories],
                "min_transcendence": stage.min_transcendence,
                "max_transcendence": stage.max_transcendence,
                "performance_target": stage.performance_target,
                "completion_criteria": stage.completion_criteria,
                "current_epoch": stage.current_epoch,
                "best_performance": stage.best_performance,
                "performance_history": stage.performance_history
            }
            state["stages"].append(stage_data)
        
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2)
        
        logger.info(f"Curriculum state saved to {filepath}")
    
    def load_curriculum_state(self, filepath: str) -> None:
        """Load curriculum learning state."""
        import json
        
        with open(filepath, 'r') as f:
            state = json.load(f)
        
        # Restore state
        self.current_stage_index = state["current_stage_index"]
        self.current_stage = self.stages[self.current_stage_index]
        
        self.performance_history = deque(state["performance_history"], maxlen=self.config.performance_window)
        self.stage_transitions = state["stage_transitions"]
        
        # Restore topic selection history
        self.topic_selection_history = []
        for topic_id in state["topic_selection_history"]:
            topic = self.topic_manager.get_topic(int(topic_id))
            if topic:
                self.topic_selection_history.append(topic)
        
        # Restore category usage count
        for cat_name, count in state["category_usage_count"].items():
            category = TopicCategory(cat_name)
            self.category_usage_count[category] = count
        
        logger.info(f"Curriculum state loaded from {filepath}")

if __name__ == "__main__":
    # Test curriculum learning system
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    
    # Create components
    topic_manager = TopicManager(device=device)
    debate_env = TranscendentDebateEnvironment(
        num_agents=10,
        device=device
    )
    monitor = RealTimeMonitor(enable_wandb=False, enable_tensorboard=False)
    
    # Create curriculum config
    config = CurriculumConfig(
        topics_per_epoch=3,
        max_stage_duration=5,
        device=device
    )
    
    # Create curriculum trainer
    trainer = CurriculumTrainer(config, topic_manager, debate_env, monitor)
    
    try:
        # Run curriculum training
        print("Starting curriculum training test...")
        results = trainer.train_curriculum(max_epochs=15, early_stopping=False)
        
        # Print results
        for result in results:
            print(f"Epoch {result['epoch']}: Stage {result['stage']}, "
                  f"Score {result['avg_score']:.4f}, "
                  f"Completion {result['stage_completion']:.2f}")
        
        # Get statistics
        stats = trainer.get_curriculum_statistics()
        print(f"Curriculum statistics: {stats}")
        
    finally:
        # Cleanup
        debate_env.cleanup()
        monitor.cleanup()
    
    print("Curriculum learning test completed successfully!")
