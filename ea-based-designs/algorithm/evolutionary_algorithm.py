import numpy as np
from enum import Enum
import logging
from evolution.evolution import Evolution
from circuits.circuits import Circuit, F6Circuit
import matplotlib.pyplot as plt
import sys

ae_logger = logging.getLogger(__name__)
ae_logger.setLevel(logging.DEBUG)   # or INFO, WARNING, etc.

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)
handler.setFormatter(formatter)

# Avoid adding multiple handlers if this file is imported multiple times
if not ae_logger.handlers:
    ae_logger.addHandler(handler)

class EvolutionaryAlgorithm:

    def __init__(self):
        # Components
        self.evolution_inst = Evolution()
        self.circuit_inst = F6Circuit()
        self.load_circuit_parameters_into_evolution()

        # Iteration
        self.number_of_generation = 1000

        # Population
        self.population_size = 100
        self.population = None
        self.fitness_values = None
        self.best_fitness_per_generation = []
        self.best_individual_per_generation = []

        # Randomness
        self.seed = 42
        self.circuit_inst.set_seed(self.seed)
        self.evolution_inst.set_seed(self.seed)

        # Algorithm controls
        # Stop Conditions
        self.stop_early_if_no_improvement = True
        self.no_improvement_limit = self.number_of_generation / 5

        # Mutation control
        self.increase_mutation_if_no_improvement = False
        self.increase_mutation_if_no_improvement_threshold = int(self.number_of_generation / 25)
        self.mutation_increase_factor = 1.5

        # Crossover control

        # Replacement
        self.double_elitism = False

        # Recalculate fitness
        self.recalculate_fitness = False
        self.recalculate_fitness_every_N_generatios = 100

        # Logging
        self.report_interval = 100 # in generations
        pass

    def set_increase_mutation_if_no_improvement(self, increase: bool):
        self.increase_mutation_if_no_improvement = increase
        pass

    def get_increase_mutation_if_no_improvement(self):
        return self.increase_mutation_if_no_improvement

    def set_increase_mutation_if_no_improvement_threshold(self, threshold: int):
        if threshold > self.number_of_generation:
            raise ValueError("Increase mutation threshold cannot be greater than the total number of generations.\n")
        self.increase_mutation_if_no_improvement_threshold = threshold
        pass

    def get_increase_mutation_if_no_improvement_threshold(self):
        return self.increase_mutation_if_no_improvement_threshold

    def set_mutation_increase_factor(self, factor: float):
        if factor <= 1.0:
            raise ValueError("Mutation increase factor must be greater than 1.0.\n")
        self.mutation_increase_factor = factor
        pass

    def get_mutation_increase_factor(self):
        return self.mutation_increase_factor

    def set_stop_early_if_no_improvement(self, stop_early: bool):
        self.stop_early_if_no_improvement = stop_early
        pass

    def get_stop_early_if_no_improvement(self):
        return self.stop_early_if_no_improvement

    def set_no_improvement_limit(self, limit: int):
        if limit > self.number_of_generation:
            raise ValueError("No improvement limit cannot be greater than the total number of generations.\n")
        self.no_improvement_limit = limit
        pass

    def set_double_elitism(self, double_elitism: bool):
        self.double_elitism = double_elitism

    def get_double_elitism(self):
        return self.double_elitism

    def get_no_improvement_limit(self):
        return self.no_improvement_limit

    def set_number_of_generations(self, number_of_generation):
        self.number_of_generation = number_of_generation

    def get_number_of_generations(self):
        return self.number_of_generation

    def set_population_size(self, population_size):
        if population_size < 2 or population_size % 2 != 0:
            raise ValueError("Population size must be an even integer greater than or equal to 2.\n")
        self.population_size = population_size

    def get_population_size(self):
        return self.population_size

    def get_best_fitness_per_generation(self):
        return self.best_fitness_per_generation

    def get_best_individual_per_generation(self):
        return self.best_individual_per_generation

    def set_seed(self, seed):
        self.seed = seed
        np.random.seed(self.seed)
        self.circuit_inst.set_seed(seed)
        self.evolution_inst.set_seed(seed)
        pass

    def get_seed(self):
        return self.seed

    def _initialize_population(self):
        self.population = self.circuit_inst.generate_population(self.population_size)
        pass

    def load_circuit_parameters_into_evolution(self):
        # Set appropiate ranges for Evolution based on Circuit
        self.evolution_inst.set_mutation_probability(1/self.circuit_inst.get_num_genes())

        # Calculate the range width for each gene
        ranges = self.circuit_inst.get_gene_ranges()
        ranges_width = ranges[:, 1] - ranges[:, 0]
        self.evolution_inst.binary_exponential_mutation_range = ranges_width / 5
        self.evolution_inst.normal_mutation_std = ranges_width/5

    def reset_mutation_probability(self):
        self.evolution_inst.set_mutation_probability(1/self.circuit_inst.get_num_genes())
        pass

    def _evaluate_fitness(self):
        self.fitness_values = self.circuit_inst.calculate_fitness(self.population)
        pass

    def _one_generation_evolution(self):

        parents = self.evolution_inst.select_parents(self.population, self.fitness_values)

        offspring = self.evolution_inst.crossover(parents)

        mutated_offspring = self.evolution_inst.mutate(offspring)
        mutated_offspring = self.circuit_inst.truncate_population_genes(mutated_offspring)

        # Calculate fitness for mutated offspring
        offspring_fitness = self.circuit_inst.calculate_fitness(mutated_offspring)

        # Find indices of individuals to replace
        if self.double_elitism:
            # Replace worst individuals in current population
            worst_indices = np.argsort(self.fitness_values)[:len(mutated_offspring)]
        else:
            # Replace random individuals except the best one
            best_index = np.argmax(self.fitness_values)
            replaceable_indices = np.concatenate([
            np.arange(0, best_index),
            np.arange(best_index + 1, len(self.population))
            ])
            worst_indices = np.random.choice(replaceable_indices, len(mutated_offspring), replace=False)

        # Replace worst individuals with mutated offspring
        self.population[worst_indices] = mutated_offspring
        self.fitness_values[worst_indices] = offspring_fitness

        self.population = self.circuit_inst.truncate_population_genes(self.population)
        pass

    def restart_algorithm(self):
        self.best_fitness_per_generation = []
        self.best_individual_per_generation = []

        ae_logger.info("Evolutionary Algorithm has been restarted.\n")
        pass

    def run_algorithm(self):
        self._initialize_population()
        self._evaluate_fitness()

        stop = False
        equal_best_count = 0

        generation = 0
        while generation < self.number_of_generation and not stop:

            if generation > 1 and self.recalculate_fitness and ((generation % self.recalculate_fitness_every_N_generatios) == 0):
                ae_logger.info(f"Recalculating fitness for all individuals")
                self._evaluate_fitness()

            self._one_generation_evolution()

            best_fitness = np.max(self.fitness_values)
            best_individual = self.population[np.argmax(self.fitness_values)]

            if generation > 0 and best_fitness == self.best_fitness_per_generation[-1]:
                equal_best_count += 1
            else:
                equal_best_count = 0

            # Stop Conditions
            # Stop condition 1:
            if self.stop_early_if_no_improvement:
                if equal_best_count >= self.no_improvement_limit:
                    ae_logger.info(f"Stopping early at generation {generation+1} due to no improvement in best fitness for {self.no_improvement_limit} consecutive generations.\n")
                    stop = True
                else:
                    stop = False

            # Mutation control
            if self.increase_mutation_if_no_improvement:
                if equal_best_count % self.increase_mutation_if_no_improvement_threshold == 0 and equal_best_count != 0:
                    current_mutation_prob = self.evolution_inst.get_mutation_probability()
                    new_mutation_prob = min(0.5, current_mutation_prob * self.mutation_increase_factor)
                    self.evolution_inst.set_mutation_probability(new_mutation_prob)

                    ae_logger.info(f"Increasing mutation probability to {new_mutation_prob} at generation {generation+1} due to no improvement in best fitness.\n")

                elif equal_best_count == 0:
                    # Reset mutation probability to initial value
                    self.reset_mutation_probability()

            self.best_fitness_per_generation.append(best_fitness)
            self.best_individual_per_generation.append(best_individual)

            # Check if generation limit was reached
            if generation % self.report_interval == 0:
                ae_logger.info(f"Generation {generation+1}: Best Fitness = {best_fitness}\n")
                ae_logger.info(f"Generation {generation+1}: Best Individual = {best_individual}\n")
                #self.circuit_inst.print_individual_specs(best_individual)

                best_quarter_count = len(self.fitness_values) // 4
                best_indexes = np.argsort(self.fitness_values)[-best_quarter_count:]

                ae_logger.debug(f"Best 1/4 individuals: {self.population[best_indexes]}")
                ae_logger.debug(f"Best 1/4 fitnesses: {self.fitness_values[best_indexes]}")

            generation += 1

        ae_logger.info("Evolutionary Algorithm run completed.\n")
        pass

    def plot_fitness_through_generations(self):
        plt.plot(self.best_fitness_per_generation)
        plt.title("Best Fitness Through Generations\n")
        plt.xlabel("Generation\n")
        plt.ylabel("Best Fitness\n")
        plt.grid()
        plt.show()

        pass