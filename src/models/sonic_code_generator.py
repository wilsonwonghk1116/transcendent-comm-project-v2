"""
Sonic Code Generator for Transcendent Communication Evolution
"""

import torch
import torch.nn as nn
import numpy as np
import logging
import random
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json

logger = logging.getLogger(__name__)

class SonicPatternType(Enum):
    HARMONIC = "harmonic"
    CHAOTIC = "chaotic"
    FRACTAL = "fractal"
    QUANTUM = "quantum"
    TRANSCENDENT = "transcendent"

@dataclass
class SonicCode:
    """Representation of a sonic code communication pattern."""
    frequencies: List[float]
    harmonics: List[float]
    temporal_patterns: List[float]
    amplitude_modulation: List[float]
    phase_shifts: List[float]
    semantic_encoding: torch.Tensor
    transcendence_level: float
    pattern_type: SonicPatternType

@dataclass
class SonicEvolution:
    """Represents evolution of sonic communication patterns."""
    parent_codes: List[SonicCode]
    mutation_rate: float
    crossover_points: List[int]
    fitness_score: float
    evolution_generation: int

class SonicCodeGenerator(nn.Module):
    """
    Neural network for generating and evolving sonic communication codes.
    Transforms semantic concepts into sonic frequency patterns.
    """
    
    def __init__(
        self,
        input_dim: int = 512,
        frequency_dim: int = 128,
        temporal_dim: int = 64,
        semantic_dim: int = 256,
        device: str = "cuda",
        max_frequency: float = 2000.0,
        min_frequency: float = 20.0
    ):
        super().__init__()
        
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        self.input_dim = input_dim
        self.frequency_dim = frequency_dim
        self.temporal_dim = temporal_dim
        self.semantic_dim = semantic_dim
        self.max_frequency = max_frequency
        self.min_frequency = min_frequency
        
        # Neural networks for different aspects of sonic generation
        self.semantic_encoder = nn.Sequential(
            nn.Linear(input_dim, 512),
            nn.ReLU(),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Linear(256, semantic_dim),
            nn.Tanh()
        )
        
        self.frequency_generator = nn.Sequential(
            nn.Linear(semantic_dim, 256),
            nn.ReLU(),
            nn.Linear(256, frequency_dim),
            nn.Sigmoid()
        )
        
        self.harmonic_generator = nn.Sequential(
            nn.Linear(semantic_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.Sigmoid()
        )
        
        self.temporal_generator = nn.Sequential(
            nn.Linear(semantic_dim, 128),
            nn.ReLU(),
            nn.Linear(128, temporal_dim),
            nn.Tanh()
        )
        
        self.amplitude_modulator = nn.Sequential(
            nn.Linear(semantic_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.Sigmoid()
        )
        
        self.phase_shift_generator = nn.Sequential(
            nn.Linear(semantic_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.Tanh()
        )
        
        # Transcendence level predictor
        self.transcendence_predictor = nn.Sequential(
            nn.Linear(semantic_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 1),
            nn.Sigmoid()
        )
        
        # Pattern type classifier
        self.pattern_classifier = nn.Sequential(
            nn.Linear(semantic_dim, 128),
            nn.ReLU(),
            nn.Linear(128, len(SonicPatternType)),
            nn.Softmax(dim=-1)
        )
        
        self.to(self.device)
        logger.info(f"SonicCodeGenerator initialized on {self.device}")
    
    def forward(self, semantic_input: torch.Tensor) -> SonicCode:
        """
        Generate a sonic code from semantic input.
        
        Args:
            semantic_input: Tensor of shape (batch_size, input_dim) or (input_dim,)
        
        Returns:
            SonicCode object containing generated sonic patterns
        """
        if semantic_input.dim() == 1:
            semantic_input = semantic_input.unsqueeze(0)
        
        # Encode semantic meaning
        semantic_encoding = self.semantic_encoder(semantic_input)
        
        # Generate frequency patterns
        frequency_patterns = self.frequency_generator(semantic_encoding)
        frequencies = self._convert_to_frequencies(frequency_patterns[0])
        
        # Generate harmonic patterns
        harmonic_patterns = self.harmonic_generator(semantic_encoding)
        harmonics = self._generate_harmonics(harmonic_patterns[0])
        
        # Generate temporal patterns
        temporal_patterns = self.temporal_generator(semantic_encoding)
        temporal = temporal_patterns[0].detach().cpu().numpy().tolist()
        
        # Generate amplitude modulation
        amplitude_patterns = self.amplitude_modulator(semantic_encoding)
        amplitude = amplitude_patterns[0].detach().cpu().numpy().tolist()
        
        # Generate phase shifts
        phase_patterns = self.phase_shift_generator(semantic_encoding)
        phase_shifts = phase_patterns[0].detach().cpu().numpy().tolist()
        
        # Predict transcendence level
        transcendence_level = self.transcendence_predictor(semantic_encoding)[0, 0].item()
        
        # Classify pattern type
        pattern_logits = self.pattern_classifier(semantic_encoding)[0]
        pattern_type_idx = torch.argmax(pattern_logits).item()
        pattern_type = list(SonicPatternType)[pattern_type_idx]
        
        return SonicCode(
            frequencies=frequencies,
            harmonics=harmonics,
            temporal_patterns=temporal,
            amplitude_modulation=amplitude,
            phase_shifts=phase_shifts,
            semantic_encoding=semantic_encoding[0],
            transcendence_level=transcendence_level,
            pattern_type=pattern_type
        )
    
    def _convert_to_frequencies(self, frequency_patterns: torch.Tensor) -> List[float]:
        """Convert normalized patterns to actual frequencies."""
        frequencies = []
        for i, pattern in enumerate(frequency_patterns):
            # Convert to frequency range
            freq = self.min_frequency + pattern.item() * (self.max_frequency - self.min_frequency)
            frequencies.append(freq)
        return frequencies
    
    def _generate_harmonics(self, harmonic_patterns: torch.Tensor) -> List[float]:
        """Generate harmonic frequencies based on patterns."""
        harmonics = []
        base_freq = 440.0  # A4 note
        
        for i, pattern in enumerate(harmonic_patterns):
            if pattern.item() > 0.5:  # Only include significant harmonics
                harmonic_freq = base_freq * (i + 2) + pattern.item() * 100
                harmonics.append(harmonic_freq)
        
        return harmonics
    
    def evolve_sonic_code(self, parent_codes: List[SonicCode], mutation_rate: float = 0.1) -> SonicCode:
        """
        Evolve a new sonic code through genetic operations on parent codes.
        
        Args:
            parent_codes: List of parent SonicCode objects
            mutation_rate: Rate of random mutations
        
        Returns:
            Evolved SonicCode object
        """
        if not parent_codes:
            # Generate random code if no parents
            random_input = torch.randn(self.input_dim, device=self.device)
            return self.forward(random_input)
        
        # Crossover: Combine semantic encodings
        combined_encoding = torch.zeros_like(parent_codes[0].semantic_encoding)
        
        for i, parent in enumerate(parent_codes):
            weight = 1.0 / len(parent_codes)
            combined_encoding += weight * parent.semantic_encoding
        
        # Mutation: Add random noise
        if mutation_rate > 0:
            mutation_noise = torch.randn_like(combined_encoding) * mutation_rate
            combined_encoding += mutation_noise
        
        # Generate new code from evolved encoding
        semantic_input = combined_encoding.unsqueeze(0)
        
        # Reconstruct through decoder-like process
        evolved_code = self._reconstruct_from_encoding(semantic_input)
        
        return evolved_code
    
    def _reconstruct_from_encoding(self, semantic_encoding: torch.Tensor) -> SonicCode:
        """Reconstruct sonic code from semantic encoding."""
        # Generate frequency patterns
        frequency_patterns = self.frequency_generator(semantic_encoding)
        frequencies = self._convert_to_frequencies(frequency_patterns[0])
        
        # Generate harmonic patterns
        harmonic_patterns = self.harmonic_generator(semantic_encoding)
        harmonics = self._generate_harmonics(harmonic_patterns[0])
        
        # Generate temporal patterns
        temporal_patterns = self.temporal_generator(semantic_encoding)
        temporal = temporal_patterns[0].detach().cpu().numpy().tolist()
        
        # Generate amplitude modulation
        amplitude_patterns = self.amplitude_modulator(semantic_encoding)
        amplitude = amplitude_patterns[0].detach().cpu().numpy().tolist()
        
        # Generate phase shifts
        phase_patterns = self.phase_shift_generator(semantic_encoding)
        phase_shifts = phase_patterns[0].detach().cpu().numpy().tolist()
        
        # Predict transcendence level
        transcendence_level = self.transcendence_predictor(semantic_encoding)[0, 0].item()
        
        # Classify pattern type
        pattern_logits = self.pattern_classifier(semantic_encoding)[0]
        pattern_type_idx = torch.argmax(pattern_logits).item()
        pattern_type = list(SonicPatternType)[pattern_type_idx]
        
        return SonicCode(
            frequencies=frequencies,
            harmonics=harmonics,
            temporal_patterns=temporal,
            amplitude_modulation=amplitude,
            phase_shifts=phase_shifts,
            semantic_encoding=semantic_encoding[0],
            transcendence_level=transcendence_level,
            pattern_type=pattern_type
        )
    
    def decode_sonic_code(self, sonic_code: SonicCode) -> torch.Tensor:
        """
        Decode a sonic code back to semantic representation.
        This is useful for understanding what concepts the sonic code represents.
        """
        # Use the semantic encoding directly if available
        if hasattr(sonic_code, 'semantic_encoding') and sonic_code.semantic_encoding is not None:
            return sonic_code.semantic_encoding
        
        # Otherwise, reconstruct from sonic features
        # This is a simplified reconstruction - in practice, you'd want a proper decoder
        features = []
        
        # Add frequency information
        freq_features = torch.tensor(sonic_code.frequencies[:32], device=self.device)
        if len(freq_features) < 32:
            freq_features = torch.cat([freq_features, torch.zeros(32 - len(freq_features), device=self.device)])
        features.append(freq_features)
        
        # Add harmonic information
        harmonic_features = torch.tensor(sonic_code.harmonics[:32], device=self.device)
        if len(harmonic_features) < 32:
            harmonic_features = torch.cat([harmonic_features, torch.zeros(32 - len(harmonic_features), device=self.device)])
        features.append(harmonic_features)
        
        # Add temporal information
        temporal_features = torch.tensor(sonic_code.temporal_patterns[:32], device=self.device)
        if len(temporal_features) < 32:
            temporal_features = torch.cat([temporal_features, torch.zeros(32 - len(temporal_features), device=self.device)])
        features.append(temporal_features)
        
        # Combine features
        combined_features = torch.cat(features)
        
        # Pad or truncate to semantic_dim
        if len(combined_features) < self.semantic_dim:
            combined_features = torch.cat([combined_features, torch.zeros(self.semantic_dim - len(combined_features), device=self.device)])
        else:
            combined_features = combined_features[:self.semantic_dim]
        
        return combined_features
    
    def evaluate_sonic_code(self, sonic_code: SonicCode) -> Dict[str, float]:
        """
        Evaluate the quality and effectiveness of a sonic code.
        
        Returns:
            Dictionary with evaluation metrics
        """
        metrics = {}
        
        # Frequency diversity
        freq_std = np.std(sonic_code.frequencies) if sonic_code.frequencies else 0
        metrics["frequency_diversity"] = min(freq_std / 500, 1.0)
        
        # Harmonic richness
        harmonic_count = len(sonic_code.harmonics)
        metrics["harmonic_richness"] = min(harmonic_count / 20, 1.0)
        
        # Temporal complexity
        temporal_std = np.std(sonic_code.temporal_patterns) if sonic_code.temporal_patterns else 0
        metrics["temporal_complexity"] = min(temporal_std, 1.0)
        
        # Amplitude modulation
        amplitude_std = np.std(sonic_code.amplitude_modulation) if sonic_code.amplitude_modulation else 0
        metrics["amplitude_variation"] = min(amplitude_std, 1.0)
        
        # Phase shift diversity
        phase_std = np.std(sonic_code.phase_shifts) if sonic_code.phase_shifts else 0
        metrics["phase_diversity"] = min(phase_std, 1.0)
        
        # Transcendence level
        metrics["transcendence_level"] = sonic_code.transcendence_level
        
        # Overall effectiveness (weighted combination)
        weights = {
            "frequency_diversity": 0.2,
            "harmonic_richness": 0.2,
            "temporal_complexity": 0.2,
            "amplitude_variation": 0.1,
            "phase_diversity": 0.1,
            "transcendence_level": 0.2
        }
        
        overall_score = sum(metrics[key] * weights[key] for key in weights.keys())
        metrics["overall_effectiveness"] = overall_score
        
        return metrics
    
    def generate_random_sonic_code(self) -> SonicCode:
        """Generate a random sonic code for exploration."""
        random_input = torch.randn(self.input_dim, device=self.device)
        return self.forward(random_input)
    
    def create_sonic_code_from_concept(self, concept_vector: torch.Tensor) -> SonicCode:
        """Create a sonic code from a philosophical concept vector."""
        if concept_vector.dim() == 1:
            concept_vector = concept_vector.unsqueeze(0)
        
        return self.forward(concept_vector)
    
    def get_sonic_code_statistics(self) -> Dict[str, Any]:
        """Get statistics about the sonic code generator."""
        total_params = sum(p.numel() for p in self.parameters())
        trainable_params = sum(p.numel() for p in self.parameters() if p.requires_grad)
        
        return {
            "total_parameters": total_params,
            "trainable_parameters": trainable_params,
            "device": str(self.device),
            "input_dim": self.input_dim,
            "frequency_dim": self.frequency_dim,
            "temporal_dim": self.temporal_dim,
            "semantic_dim": self.semantic_dim,
            "frequency_range": (self.min_frequency, self.max_frequency),
            "pattern_types": [pt.value for pt in SonicPatternType]
        }

class SonicEvolutionEngine:
    """
    Engine for evolving sonic codes through genetic algorithms and neural evolution.
    """
    
    def __init__(self, sonic_generator: SonicCodeGenerator, population_size: int = 50):
        self.sonic_generator = sonic_generator
        self.population_size = population_size
        self.population = []
        self.evolution_history = []
        self.generation = 0
        
        logger.info(f"SonicEvolutionEngine initialized with population size {population_size}")
    
    def initialize_population(self) -> None:
        """Initialize a random population of sonic codes."""
        self.population = []
        for _ in range(self.population_size):
            sonic_code = self.sonic_generator.generate_random_sonic_code()
            self.population.append(sonic_code)
        
        self.generation = 0
        logger.info(f"Initialized population of {len(self.population)} sonic codes")
    
    def evaluate_population(self, fitness_function: callable) -> List[Tuple[SonicCode, float]]:
        """Evaluate the entire population using a fitness function."""
        evaluated_population = []
        
        for sonic_code in self.population:
            fitness_score = fitness_function(sonic_code)
            evaluated_population.append((sonic_code, fitness_score))
        
        # Sort by fitness (descending)
        evaluated_population.sort(key=lambda x: x[1], reverse=True)
        
        return evaluated_population
    
    def evolve_generation(self, evaluated_population: List[Tuple[SonicCode, float]], 
                         elite_ratio: float = 0.2, mutation_rate: float = 0.1) -> List[SonicCode]:
        """
        Evolve the population to the next generation.
        
        Args:
            evaluated_population: Population with fitness scores
            elite_ratio: Fraction of population to keep as elite
            mutation_rate: Rate of mutations
        
        Returns:
            New evolved population
        """
        elite_size = int(len(evaluated_population) * elite_ratio)
        elite_codes = [code for code, _ in evaluated_population[:elite_size]]
        
        new_population = elite_codes.copy()
        
        # Generate offspring
        while len(new_population) < self.population_size:
            # Select parents (tournament selection)
            parent1 = self._tournament_selection(evaluated_population)
            parent2 = self._tournament_selection(evaluated_population)
            
            # Create offspring through crossover and mutation
            offspring = self.sonic_generator.evolve_sonic_code(
                [parent1, parent2], mutation_rate=mutation_rate
            )
            
            new_population.append(offspring)
        
        self.population = new_population[:self.population_size]
        self.generation += 1
        
        # Record evolution history
        best_fitness = evaluated_population[0][1] if evaluated_population else 0
        self.evolution_history.append({
            "generation": self.generation,
            "best_fitness": best_fitness,
            "average_fitness": np.mean([score for _, score in evaluated_population]),
            "population_size": len(self.population)
        })
        
        logger.info(f"Evolved to generation {self.generation}, best fitness: {best_fitness:.4f}")
        
        return self.population
    
    def _tournament_selection(self, evaluated_population: List[Tuple[SonicCode, float]], 
                             tournament_size: int = 3) -> SonicCode:
        """Select a parent using tournament selection."""
        tournament = random.sample(evaluated_population, min(tournament_size, len(evaluated_population)))
        winner = max(tournament, key=lambda x: x[1])
        return winner[0]
    
    def get_evolution_statistics(self) -> Dict[str, Any]:
        """Get comprehensive evolution statistics."""
        if not self.evolution_history:
            return {"generation": 0, "best_fitness": 0, "average_fitness": 0}
        
        latest = self.evolution_history[-1]
        
        return {
            "current_generation": latest["generation"],
            "best_fitness": latest["best_fitness"],
            "average_fitness": latest["average_fitness"],
            "population_size": latest["population_size"],
            "total_generations": len(self.evolution_history),
            "fitness_improvement": latest["best_fitness"] - self.evolution_history[0]["best_fitness"] if len(self.evolution_history) > 1 else 0
        }

