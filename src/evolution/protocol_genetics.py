"""
Genetic Algorithm for Protocol Evolution in Transcendent Communication
Implements evolutionary optimization of communication protocols.
"""

import torch
import torch.nn.functional as F
import numpy as np
import random
import logging
from typing import Dict, List, Tuple, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import copy
import time
from concurrent.futures import ThreadPoolExecutor
import threading

logger = logging.getLogger(__name__)

class SelectionMethod(Enum):
    """Selection methods for genetic algorithm."""
    ROULETTE = "roulette"
    TOURNAMENT = "tournament"
    RANK = "rank"
    ELITE = "elite"

class MutationType(Enum):
    """Types of mutations for protocol evolution."""
    GAUSSIAN = "gaussian"
    UNIFORM = "uniform"
    QUANTUM = "quantum"
    ADAPTIVE = "adaptive"

@dataclass
class ProtocolGenome:
    """Represents a protocol genome for genetic evolution."""
    id: str
    protocol_vector: torch.Tensor
    fitness_score: float
    generation: int
    parent_ids: List[str]
    mutation_history: List[str]
    performance_metrics: Dict[str, float]
    birth_time: float

@dataclass
class EvolutionConfig:
    """Configuration for genetic algorithm evolution."""
    # Population parameters
    population_size: int = 200
    elite_size: int = 20
    tournament_size: int = 5
    
    # Evolution parameters
    mutation_rate: float = 0.1
    crossover_rate: float = 0.8
    selection_pressure: float = 0.2
    
    # Protocol parameters
    protocol_dimensions: int = 32
    max_protocol_dimensions: int = 1024
    
    # Fitness evaluation
    efficiency_weight: float = 0.3
    novelty_weight: float = 0.3
    stability_weight: float = 0.2
    transcendence_weight: float = 0.2
    
    # Hardware optimization
    device: str = "cuda:0"
    num_workers: int = 20
    
    # Evolution control
    max_generations: int = 1000
    convergence_threshold: float = 0.01
    diversity_threshold: float = 0.1

class ProtocolGeneticAlgorithm:
    """
    Genetic algorithm for evolving transcendent communication protocols.
    Optimizes protocols for efficiency, novelty, stability, and transcendence.
    """
    
    def __init__(self, config: EvolutionConfig):
        self.config = config
        self.device = torch.device(config.device)
        
        # Population management
        self.population: List[ProtocolGenome] = []
        self.generation = 0
        self.evolution_history: List[Dict[str, Any]] = []
        
        # Performance tracking
        self.best_genome: Optional[ProtocolGenome] = None
        self.fitness_history: List[float] = []
        self.diversity_history: List[float] = []
        
        # Threading for parallel evaluation
        self.executor = ThreadPoolExecutor(max_workers=config.num_workers)
        self.lock = threading.Lock()
        
        # Initialize population
        self._initialize_population()
        
        logger.info(f"Initialized ProtocolGeneticAlgorithm with population size {config.population_size}")
    
    def _initialize_population(self) -> None:
        """Initialize the initial population of protocol genomes."""
        self.population = []
        
        for i in range(self.config.population_size):
            # Create random protocol vector
            protocol_vector = torch.randn(self.config.protocol_dimensions, device=self.device)
            protocol_vector = F.normalize(protocol_vector, dim=0)
            
            # Create genome
            genome = ProtocolGenome(
                id=f"genome_{i}_{self.generation}",
                protocol_vector=protocol_vector,
                fitness_score=0.0,
                generation=self.generation,
                parent_ids=[],
                mutation_history=[],
                performance_metrics={},
                birth_time=time.time()
            )
            
            self.population.append(genome)
        
        logger.info(f"Initialized population with {len(self.population)} genomes")
    
    def _evaluate_fitness(
        self,
        genome: ProtocolGenome,
        evaluation_context: Dict[str, Any]
    ) -> float:
        """Evaluate fitness of a protocol genome."""
        protocol = genome.protocol_vector
        
        # Calculate efficiency (information density)
        efficiency = torch.norm(protocol).item()
        
        # Calculate novelty (uniqueness compared to population)
        novelty = self._calculate_novelty(protocol)
        
        # Calculate stability (consistency across dimensions)
        stability = 1.0 - torch.std(protocol).item()
        stability = max(0.0, stability)
        
        # Calculate transcendence (quantum-inspired properties)
        transcendence = self._calculate_transcendence(protocol)
        
        # Weighted fitness score
        fitness = (
            efficiency * self.config.efficiency_weight +
            novelty * self.config.novelty_weight +
            stability * self.config.stability_weight +
            transcendence * self.config.transcendence_weight
        )
        
        # Update genome metrics
        genome.performance_metrics = {
            "efficiency": efficiency,
            "novelty": novelty,
            "stability": stability,
            "transcendence": transcendence
        }
        
        return fitness
    
    def _calculate_novelty(self, protocol: torch.Tensor) -> float:
        """Calculate novelty of protocol compared to population."""
        if len(self.population) <= 1:
            return 1.0
        
        # Calculate similarity to other protocols in population
        similarities = []
        for other_genome in self.population:
            if other_genome.protocol_vector.shape == protocol.shape:
                similarity = torch.cosine_similarity(
                    protocol.unsqueeze(0),
                    other_genome.protocol_vector.unsqueeze(0),
                    dim=1
                ).item()
                similarities.append(similarity)
        
        if not similarities:
            return 1.0
        
        # Novelty is inverse of average similarity
        avg_similarity = np.mean(similarities)
        novelty = 1.0 - avg_similarity
        
        return max(0.0, novelty)
    
    def _calculate_transcendence(self, protocol: torch.Tensor) -> float:
        """Calculate transcendence score using quantum-inspired metrics."""
        # Spectral analysis
        fft = torch.fft.fft(protocol)
        spectral_energy = torch.norm(torch.abs(fft)).item()
        
        # Entropy-based complexity
        entropy = -torch.sum(protocol * torch.log(protocol + 1e-8)).item()
        
        # Dimensional complexity
        if protocol.dim() > 1:
            svd = torch.svd(protocol)
            effective_dimensions = torch.sum(svd.S > 0.1).item()
            dimensional_complexity = effective_dimensions / len(protocol)
        else:
            # For 1D protocols, use simple complexity measure
            dimensional_complexity = torch.norm(protocol).item() / len(protocol)
        
        # Quantum-inspired entanglement simulation
        entanglement_score = self._simulate_quantum_entanglement(protocol)
        
        # Combine metrics
        transcendence = (
            spectral_energy * 0.3 +
            entropy * 0.3 +
            dimensional_complexity * 0.2 +
            entanglement_score * 0.2
        ) / 10.0  # Normalize
        
        return min(transcendence, 1.0)
    
    def _simulate_quantum_entanglement(self, protocol: torch.Tensor) -> float:
        """Simulate quantum entanglement properties of protocol."""
        # Create entangled pairs
        num_pairs = len(protocol) // 2
        entanglement_scores = []
        
        for i in range(num_pairs):
            idx1, idx2 = i * 2, i * 2 + 1
            
            if idx2 < len(protocol):
                # Calculate correlation
                correlation = abs(protocol[idx1].item() - protocol[idx2].item())
                
                # Quantum-inspired phase relationship
                phase_diff = torch.angle(torch.complex(protocol[idx1], protocol[idx2]))
                phase_score = abs(torch.sin(phase_diff).item())
                
                # Combine correlation and phase
                entanglement = correlation * phase_score
                entanglement_scores.append(entanglement)
        
        return np.mean(entanglement_scores) if entanglement_scores else 0.0
    
    def _selection_roulette(self, population: List[ProtocolGenome]) -> List[ProtocolGenome]:
        """Roulette wheel selection."""
        # Calculate total fitness
        total_fitness = sum(genome.fitness_score for genome in population)
        
        if total_fitness == 0:
            return random.choices(population, k=len(population))
        
        # Calculate selection probabilities
        probabilities = [genome.fitness_score / total_fitness for genome in population]
        
        # Select parents
        selected = []
        for _ in range(len(population)):
            selected_genome = np.random.choice(population, p=probabilities)
            selected.append(selected_genome)
        
        return selected
    
    def _selection_tournament(self, population: List[ProtocolGenome]) -> List[ProtocolGenome]:
        """Tournament selection."""
        selected = []
        
        for _ in range(len(population)):
            # Random tournament
            tournament = random.sample(population, min(self.config.tournament_size, len(population)))
            
            # Select best from tournament
            winner = max(tournament, key=lambda g: g.fitness_score)
            selected.append(winner)
        
        return selected
    
    def _selection_rank(self, population: List[ProtocolGenome]) -> List[ProtocolGenome]:
        """Rank-based selection."""
        # Sort population by fitness
        sorted_population = sorted(population, key=lambda g: g.fitness_score)
        
        # Assign ranks
        ranks = list(range(1, len(sorted_population) + 1))
        
        # Calculate selection probabilities (linear rank)
        max_rank = max(ranks)
        probabilities = [rank / max_rank for rank in ranks]
        
        # Normalize probabilities
        total_prob = sum(probabilities)
        probabilities = [p / total_prob for p in probabilities]
        
        # Select parents
        selected = []
        for _ in range(len(population)):
            selected_genome = np.random.choice(sorted_population, p=probabilities)
            selected.append(selected_genome)
        
        return selected
    
    def _crossover_uniform(
        self,
        parent1: ProtocolGenome,
        parent2: ProtocolGenome
    ) -> Tuple[ProtocolGenome, ProtocolGenome]:
        """Uniform crossover between two parents."""
        p1_protocol = parent1.protocol_vector
        p2_protocol = parent2.protocol_vector
        
        # Ensure same dimensions
        min_dim = min(len(p1_protocol), len(p2_protocol))
        p1_protocol = p1_protocol[:min_dim]
        p2_protocol = p2_protocol[:min_dim]
        
        # Create crossover mask
        mask = torch.rand(min_dim, device=self.device) < 0.5
        
        # Create offspring
        offspring1_protocol = torch.where(mask, p1_protocol, p2_protocol)
        offspring2_protocol = torch.where(mask, p2_protocol, p1_protocol)
        
        # Normalize protocols
        offspring1_protocol = F.normalize(offspring1_protocol, dim=0)
        offspring2_protocol = F.normalize(offspring2_protocol, dim=0)
        
        # Create offspring genomes
        offspring1 = ProtocolGenome(
            id=f"offspring_{len(self.population)}_{self.generation}",
            protocol_vector=offspring1_protocol,
            fitness_score=0.0,
            generation=self.generation,
            parent_ids=[parent1.id, parent2.id],
            mutation_history=[],
            performance_metrics={},
            birth_time=time.time()
        )
        
        offspring2 = ProtocolGenome(
            id=f"offspring_{len(self.population)+1}_{self.generation}",
            protocol_vector=offspring2_protocol,
            fitness_score=0.0,
            generation=self.generation,
            parent_ids=[parent1.id, parent2.id],
            mutation_history=[],
            performance_metrics={},
            birth_time=time.time()
        )
        
        return offspring1, offspring2
    
    def _crossover_arithmetic(
        self,
        parent1: ProtocolGenome,
        parent2: ProtocolGenome
    ) -> Tuple[ProtocolGenome, ProtocolGenome]:
        """Arithmetic crossover between two parents."""
        p1_protocol = parent1.protocol_vector
        p2_protocol = parent2.protocol_vector
        
        # Ensure same dimensions
        min_dim = min(len(p1_protocol), len(p2_protocol))
        p1_protocol = p1_protocol[:min_dim]
        p2_protocol = p2_protocol[:min_dim]
        
        # Generate random weights
        alpha = torch.rand(min_dim, device=self.device)
        
        # Create offspring
        offspring1_protocol = alpha * p1_protocol + (1 - alpha) * p2_protocol
        offspring2_protocol = (1 - alpha) * p1_protocol + alpha * p2_protocol
        
        # Normalize protocols
        offspring1_protocol = F.normalize(offspring1_protocol, dim=0)
        offspring2_protocol = F.normalize(offspring2_protocol, dim=0)
        
        # Create offspring genomes
        offspring1 = ProtocolGenome(
            id=f"offspring_{len(self.population)}_{self.generation}",
            protocol_vector=offspring1_protocol,
            fitness_score=0.0,
            generation=self.generation,
            parent_ids=[parent1.id, parent2.id],
            mutation_history=[],
            performance_metrics={},
            birth_time=time.time()
        )
        
        offspring2 = ProtocolGenome(
            id=f"offspring_{len(self.population)+1}_{self.generation}",
            protocol_vector=offspring2_protocol,
            fitness_score=0.0,
            generation=self.generation,
            parent_ids=[parent1.id, parent2.id],
            mutation_history=[],
            performance_metrics={},
            birth_time=time.time()
        )
        
        return offspring1, offspring2
    
    def _mutate_gaussian(self, genome: ProtocolGenome) -> ProtocolGenome:
        """Gaussian mutation."""
        mutated_protocol = genome.protocol_vector.clone()
        
        # Add Gaussian noise
        noise = torch.randn_like(mutated_protocol) * 0.1
        mutated_protocol += noise
        
        # Normalize
        mutated_protocol = F.normalize(mutated_protocol, dim=0)
        
        # Create mutated genome
        mutated_genome = ProtocolGenome(
            id=f"mutated_{genome.id}_{self.generation}",
            protocol_vector=mutated_protocol,
            fitness_score=0.0,
            generation=self.generation,
            parent_ids=genome.parent_ids.copy(),
            mutation_history=genome.mutation_history + ["gaussian"],
            performance_metrics={},
            birth_time=time.time()
        )
        
        return mutated_genome
    
    def _mutate_uniform(self, genome: ProtocolGenome) -> ProtocolGenome:
        """Uniform mutation."""
        mutated_protocol = genome.protocol_vector.clone()
        
        # Random uniform changes
        mask = torch.rand_like(mutated_protocol) < 0.1
        random_values = torch.randn_like(mutated_protocol) * 0.2
        mutated_protocol = torch.where(mask, random_values, mutated_protocol)
        
        # Normalize
        mutated_protocol = F.normalize(mutated_protocol, dim=0)
        
        # Create mutated genome
        mutated_genome = ProtocolGenome(
            id=f"mutated_{genome.id}_{self.generation}",
            protocol_vector=mutated_protocol,
            fitness_score=0.0,
            generation=self.generation,
            parent_ids=genome.parent_ids.copy(),
            mutation_history=genome.mutation_history + ["uniform"],
            performance_metrics={},
            birth_time=time.time()
        )
        
        return mutated_genome
    
    def _mutate_quantum(self, genome: ProtocolGenome) -> ProtocolGenome:
        """Quantum-inspired mutation."""
        mutated_protocol = genome.protocol_vector.clone()
        
        # Quantum superposition mutation
        for i in range(0, len(mutated_protocol) - 1, 2):
            if i + 1 < len(mutated_protocol):
                # Create quantum superposition
                alpha = torch.rand(1, device=self.device).item()
                beta = torch.sqrt(1 - alpha**2)
                
                # Apply quantum rotation
                old_val1, old_val2 = mutated_protocol[i], mutated_protocol[i + 1]
                mutated_protocol[i] = alpha * old_val1 - beta * old_val2
                mutated_protocol[i + 1] = beta * old_val1 + alpha * old_val2
        
        # Normalize
        mutated_protocol = F.normalize(mutated_protocol, dim=0)
        
        # Create mutated genome
        mutated_genome = ProtocolGenome(
            id=f"mutated_{genome.id}_{self.generation}",
            protocol_vector=mutated_protocol,
            fitness_score=0.0,
            generation=self.generation,
            parent_ids=genome.parent_ids.copy(),
            mutation_history=genome.mutation_history + ["quantum"],
            performance_metrics={},
            birth_time=time.time()
        )
        
        return mutated_genome
    
    def _mutate_adaptive(self, genome: ProtocolGenome) -> ProtocolGenome:
        """Adaptive mutation based on performance."""
        mutated_protocol = genome.protocol_vector.clone()
        
        # Adaptive mutation rate based on fitness
        fitness = genome.fitness_score
        if fitness > 0.8:
            mutation_strength = 0.01  # Fine tuning
        elif fitness > 0.5:
            mutation_strength = 0.05  # Moderate changes
        else:
            mutation_strength = 0.1   # Significant changes
        
        # Apply adaptive mutation
        noise = torch.randn_like(mutated_protocol) * mutation_strength
        mutated_protocol += noise
        
        # Normalize
        mutated_protocol = F.normalize(mutated_protocol, dim=0)
        
        # Create mutated genome
        mutated_genome = ProtocolGenome(
            id=f"mutated_{genome.id}_{self.generation}",
            protocol_vector=mutated_protocol,
            fitness_score=0.0,
            generation=self.generation,
            parent_ids=genome.parent_ids.copy(),
            mutation_history=genome.mutation_history + ["adaptive"],
            performance_metrics={},
            birth_time=time.time()
        )
        
        return mutated_genome
    
    def _evaluate_population(self, evaluation_context: Dict[str, Any]) -> None:
        """Evaluate fitness for entire population."""
        # Parallel fitness evaluation
        futures = []
        for genome in self.population:
            future = self.executor.submit(self._evaluate_fitness, genome, evaluation_context)
            futures.append(future)
        
        # Collect results
        fitness_scores = []
        for future in futures:
            fitness_scores.append(future.result())
        
        # Update genomes
        for genome, fitness in zip(self.population, fitness_scores):
            genome.fitness_score = fitness
    
    def _calculate_population_diversity(self) -> float:
        """Calculate diversity of the population."""
        if len(self.population) < 2:
            return 0.0
        
        # Calculate pairwise distances
        distances = []
        for i in range(len(self.population)):
            for j in range(i + 1, len(self.population)):
                distance = torch.norm(
                    self.population[i].protocol_vector - self.population[j].protocol_vector
                ).item()
                distances.append(distance)
        
        return np.mean(distances) if distances else 0.0
    
    def evolve_generation(
        self,
        selection_method: SelectionMethod = SelectionMethod.TOURNAMENT,
        mutation_type: MutationType = MutationType.ADAPTIVE,
        evaluation_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Evolve one generation of the population."""
        if evaluation_context is None:
            evaluation_context = {}
        
        generation_start_time = time.time()
        
        # Evaluate current population
        self._evaluate_population(evaluation_context)
        
        # Sort population by fitness
        self.population.sort(key=lambda g: g.fitness_score, reverse=True)
        
        # Update best genome
        if self.best_genome is None or self.population[0].fitness_score > self.best_genome.fitness_score:
            self.best_genome = copy.deepcopy(self.population[0])
        
        # Create new population
        new_population = []
        
        # Elitism: keep best genomes
        elite_size = min(self.config.elite_size, len(self.population))
        new_population.extend(self.population[:elite_size])
        
        # Selection
        if selection_method == SelectionMethod.ROULETTE:
            selected_parents = self._selection_roulette(self.population)
        elif selection_method == SelectionMethod.TOURNAMENT:
            selected_parents = self._selection_tournament(self.population)
        elif selection_method == SelectionMethod.RANK:
            selected_parents = self._selection_rank(self.population)
        else:
            selected_parents = self._selection_tournament(self.population)
        
        # Crossover and mutation
        while len(new_population) < self.config.population_size:
            # Select parents
            parent1, parent2 = random.sample(selected_parents, 2)
            
            # Crossover
            if random.random() < self.config.crossover_rate:
                if random.random() < 0.5:
                    offspring1, offspring2 = self._crossover_uniform(parent1, parent2)
                else:
                    offspring1, offspring2 = self._crossover_arithmetic(parent1, parent2)
            else:
                offspring1 = copy.deepcopy(parent1)
                offspring2 = copy.deepcopy(parent2)
            
            # Mutation
            if random.random() < self.config.mutation_rate:
                if mutation_type == MutationType.GAUSSIAN:
                    offspring1 = self._mutate_gaussian(offspring1)
                    offspring2 = self._mutate_gaussian(offspring2)
                elif mutation_type == MutationType.UNIFORM:
                    offspring1 = self._mutate_uniform(offspring1)
                    offspring2 = self._mutate_uniform(offspring2)
                elif mutation_type == MutationType.QUANTUM:
                    offspring1 = self._mutate_quantum(offspring1)
                    offspring2 = self._mutate_quantum(offspring2)
                else:  # ADAPTIVE
                    offspring1 = self._mutate_adaptive(offspring1)
                    offspring2 = self._mutate_adaptive(offspring2)
            
            # Add to new population
            new_population.extend([offspring1, offspring2])
        
        # Trim to population size
        new_population = new_population[:self.config.population_size]
        
        # Update population
        self.population = new_population
        self.generation += 1
        
        # Calculate metrics
        generation_duration = time.time() - generation_start_time
        avg_fitness = np.mean([g.fitness_score for g in self.population])
        best_fitness = max([g.fitness_score for g in self.population])
        diversity = self._calculate_population_diversity()
        
        # Update history
        generation_metrics = {
            "generation": self.generation,
            "avg_fitness": avg_fitness,
            "best_fitness": best_fitness,
            "diversity": diversity,
            "duration": generation_duration,
            "best_genome_id": self.population[0].id,
            "elite_fitness": np.mean([g.fitness_score for g in self.population[:self.config.elite_size]])
        }
        
        self.evolution_history.append(generation_metrics)
        self.fitness_history.append(best_fitness)
        self.diversity_history.append(diversity)
        
        return generation_metrics
    
    def evolve(
        self,
        max_generations: Optional[int] = None,
        evaluation_context: Optional[Dict[str, Any]] = None,
        convergence_check: bool = True
    ) -> List[Dict[str, Any]]:
        """Evolve the population for multiple generations."""
        if max_generations is None:
            max_generations = self.config.max_generations
        
        logger.info(f"Starting evolution for {max_generations} generations")
        
        evolution_results = []
        
        for generation in range(max_generations):
            try:
                # Evolve one generation
                generation_metrics = self.evolve_generation(
                    evaluation_context=evaluation_context
                )
                evolution_results.append(generation_metrics)
                
                # Log progress
                logger.info(
                    f"Generation {generation+1}/{max_generations}: "
                    f"Best: {generation_metrics['best_fitness']:.4f}, "
                    f"Avg: {generation_metrics['avg_fitness']:.4f}, "
                    f"Diversity: {generation_metrics['diversity']:.4f}"
                )
                
                # Check for convergence
                if convergence_check and generation > 50:
                    recent_fitness = [r['best_fitness'] for r in evolution_results[-10:]]
                    if max(recent_fitness) - min(recent_fitness) < self.config.convergence_threshold:
                        logger.info("Convergence detected, stopping evolution")
                        break
                
                # Check diversity
                if generation_metrics['diversity'] < self.config.diversity_threshold:
                    logger.warning("Low diversity detected, increasing mutation rate")
                    self.config.mutation_rate = min(self.config.mutation_rate * 1.1, 0.5)
                
            except Exception as e:
                logger.error(f"Error in generation {generation}: {e}")
                continue
        
        logger.info(f"Evolution completed. Best fitness: {self.best_genome.fitness_score:.4f}")
        
        return evolution_results
    
    def get_best_protocols(self, top_k: int = 10) -> List[ProtocolGenome]:
        """Get the best performing protocols."""
        sorted_population = sorted(self.population, key=lambda g: g.fitness_score, reverse=True)
        return sorted_population[:top_k]
    
    def get_evolution_statistics(self) -> Dict[str, Any]:
        """Get comprehensive evolution statistics."""
        if not self.evolution_history:
            return {"message": "No evolution history available"}
        
        return {
            "total_generations": len(self.evolution_history),
            "best_fitness": max([h['best_fitness'] for h in self.evolution_history]),
            "avg_fitness_trend": np.mean([h['avg_fitness'] for h in self.evolution_history[-10:]]),
            "diversity_trend": np.mean([h['diversity'] for h in self.evolution_history[-10:]]),
            "convergence_rate": self._calculate_convergence_rate(),
            "best_genome": {
                "id": self.best_genome.id if self.best_genome else None,
                "fitness": self.best_genome.fitness_score if self.best_genome else 0.0,
                "generation": self.best_genome.generation if self.best_genome else 0,
                "performance_metrics": self.best_genome.performance_metrics if self.best_genome else {}
            },
            "population_diversity": self._calculate_population_diversity(),
            "mutation_rate": self.config.mutation_rate,
            "crossover_rate": self.config.crossover_rate
        }
    
    def _calculate_convergence_rate(self) -> float:
        """Calculate rate of convergence."""
        if len(self.evolution_history) < 10:
            return 0.0
        
        recent_fitness = [h['best_fitness'] for h in self.evolution_history[-10:]]
        fitness_variance = np.var(recent_fitness)
        
        # Lower variance indicates higher convergence
        convergence_rate = 1.0 / (1.0 + fitness_variance)
        
        return convergence_rate
    
    def save_population(self, filepath: str) -> None:
        """Save current population to file."""
        population_data = []
        for genome in self.population:
            genome_data = {
                'id': genome.id,
                'protocol_vector': genome.protocol_vector.cpu().numpy().tolist(),
                'fitness_score': genome.fitness_score,
                'generation': genome.generation,
                'parent_ids': genome.parent_ids,
                'mutation_history': genome.mutation_history,
                'performance_metrics': genome.performance_metrics,
                'birth_time': genome.birth_time
            }
            population_data.append(genome_data)
        
        import json
        with open(filepath, 'w') as f:
            json.dump({
                'population': population_data,
                'generation': self.generation,
                'config': self.config.__dict__,
                'evolution_history': self.evolution_history
            }, f, indent=2)
        
        logger.info(f"Saved population to {filepath}")
    
    def load_population(self, filepath: str) -> None:
        """Load population from file."""
        import json
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Restore population
        self.population = []
        for genome_data in data['population']:
            genome = ProtocolGenome(
                id=genome_data['id'],
                protocol_vector=torch.tensor(genome_data['protocol_vector'], device=self.device),
                fitness_score=genome_data['fitness_score'],
                generation=genome_data['generation'],
                parent_ids=genome_data['parent_ids'],
                mutation_history=genome_data['mutation_history'],
                performance_metrics=genome_data['performance_metrics'],
                birth_time=genome_data['birth_time']
            )
            self.population.append(genome)
        
        # Restore state
        self.generation = data['generation']
        self.evolution_history = data['evolution_history']
        
        logger.info(f"Loaded population from {filepath}")
    
    def cleanup(self) -> None:
        """Clean up genetic algorithm resources."""
        if self.executor:
            self.executor.shutdown(wait=True)
        
        logger.info("ProtocolGeneticAlgorithm cleaned up")

if __name__ == "__main__":
    # Test ProtocolGeneticAlgorithm
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    
    # Create configuration
    config = EvolutionConfig(
        population_size=50,
        max_generations=20,
        device=device
    )
    
    # Create genetic algorithm
    ga = ProtocolGeneticAlgorithm(config)
    
    try:
        # Run evolution
        print("Starting protocol evolution test...")
        evolution_results = ga.evolve(max_generations=10)
        
        # Print results
        for result in evolution_results:
            print(f"Generation {result['generation']}: "
                  f"Best {result['best_fitness']:.4f}, "
                  f"Avg {result['avg_fitness']:.4f}")
        
        # Get best protocols
        best_protocols = ga.get_best_protocols(5)
        print(f"Best protocol fitness: {best_protocols[0].fitness_score:.4f}")
        
        # Get statistics
        stats = ga.get_evolution_statistics()
        print(f"Evolution statistics: {stats}")
        
    finally:
        # Cleanup
        ga.cleanup()
    
    print("ProtocolGeneticAlgorithm test completed successfully!")
