import pytest
import logging
import sys
import os
import numpy as np
from algorithm.evolutionary_algorithm import EvolutionaryAlgorithm
from evolution.evolution import *

def test_EA_init_default_values():
    ea = EvolutionaryAlgorithm()
    assert ea.number_of_generation == 1000
    assert ea.population_size == 100
    assert ea.seed == 42
    assert ea.population is None
    assert ea.fitness_values is None
    assert ea.best_fitness_per_generation == []
    assert ea.best_individual_per_generation == []

def test_EA_set_get_number_of_generations():
    ea = EvolutionaryAlgorithm()
    ea.set_number_of_generations(500)
    assert ea.get_number_of_generations() == 500

def test_EA_set_number_of_generations_edge_values():
    ea = EvolutionaryAlgorithm()
    ea.set_number_of_generations(1)
    assert ea.get_number_of_generations() == 1
    ea.set_number_of_generations(2**16)
    assert ea.get_number_of_generations() == 2**16

def test_EA_set_get_population_size():
    ea = EvolutionaryAlgorithm()
    ea.set_population_size(50)
    assert ea.get_population_size() == 50

def test_EA_set_population_size_edge_values():
    ea = EvolutionaryAlgorithm()
    ea.set_population_size(2)
    assert ea.get_population_size() == 2
    ea.set_population_size(1000)
    assert ea.get_population_size() == 1000

def test_EA_set_population_size_invalid_less_than_2():
    ea = EvolutionaryAlgorithm()
    with pytest.raises(ValueError, match="Population size must be an even integer greater than or equal to 2."):
        ea.set_population_size(1)

def test_EA_set_population_size_invalid_odd():
    ea = EvolutionaryAlgorithm()
    with pytest.raises(ValueError, match="Population size must be an even integer greater than or equal to 2."):
        ea.set_population_size(51)

def test_EA_set_population_size_invalid_zero():
    ea = EvolutionaryAlgorithm()
    with pytest.raises(ValueError, match="Population size must be an even integer greater than or equal to 2."):
        ea.set_population_size(0)

def test_EA_set_population_size_invalid_negative():
    ea = EvolutionaryAlgorithm()
    with pytest.raises(ValueError, match="Population size must be an even integer greater than or equal to 2."):
        ea.set_population_size(-10)

def test_EA_initialize_population():
    ea = EvolutionaryAlgorithm()
    ea.set_population_size(50)
    ea._initialize_population()
    assert ea.population is not None
    assert ea.population.shape == (50, 2)

def test_EA_evaluate_fitness():
    ea = EvolutionaryAlgorithm()
    ea.set_population_size(30)
    ea._initialize_population()
    ea._evaluate_fitness()
    assert ea.fitness_values is not None
    assert len(ea.fitness_values) == 30

def test_EA_set_get_seed():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(123)
    assert ea.get_seed() == 123

def test_EA_seed_deterministic_results():
    ea1 = EvolutionaryAlgorithm()
    ea1.set_seed(42)
    ea1.set_population_size(20)
    ea1._initialize_population()
    ea1._evaluate_fitness()
    pop1_initial = ea1.population.copy()

    ea2 = EvolutionaryAlgorithm()
    ea2.set_seed(42)
    ea2.set_population_size(20)
    ea2._initialize_population()
    ea2._evaluate_fitness()
    pop2_initial = ea2.population.copy()

    np.testing.assert_array_equal(pop1_initial, pop2_initial)

def test_EA_seed_deterministic_evolution():
    ea1 = EvolutionaryAlgorithm()
    ea1.set_seed(99)
    ea1.set_population_size(20)
    ea1._initialize_population()
    ea1._evaluate_fitness()
    ea1._one_generation_evolution()
    pop1_after = ea1.population.copy()
    fitness1_after = ea1.fitness_values.copy()

    ea2 = EvolutionaryAlgorithm()
    ea2.set_seed(99)
    ea2.set_population_size(20)
    ea2._initialize_population()
    ea2._evaluate_fitness()
    ea2._one_generation_evolution()
    pop2_after = ea2.population.copy()
    fitness2_after = ea2.fitness_values.copy()

    np.testing.assert_array_equal(pop1_after, pop2_after)
    np.testing.assert_array_equal(fitness1_after, fitness2_after)

def test_EA_one_generation_evolution_small_population():
    ea = EvolutionaryAlgorithm()
    ea.set_population_size(10)
    ea._initialize_population()
    ea._evaluate_fitness()
    fitness_before = ea.fitness_values.copy()
    ea._one_generation_evolution()
    assert ea.population.shape == (10, 2)
    assert len(ea.fitness_values) == 10

def test_EA_one_generation_evolution_large_population():
    ea = EvolutionaryAlgorithm()
    ea.set_population_size(500)
    ea._initialize_population()
    ea._evaluate_fitness()
    ea._one_generation_evolution()
    assert ea.population.shape == (500, 2)
    assert len(ea.fitness_values) == 500

def test_EA_one_generation_evolution_multiple_times_default():
    ea = EvolutionaryAlgorithm()
    ea.set_population_size(30)
    ea._initialize_population()
    ea._evaluate_fitness()
    for _ in range(5):
        ea._one_generation_evolution()
    assert ea.population.shape == (30, 2)
    assert len(ea.fitness_values) == 30

def test_EA_one_generation_evolution_multiple_times_normal_mutation():
    ea = EvolutionaryAlgorithm()
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.set_population_size(30)
    ea._initialize_population()
    ea._evaluate_fitness()
    for _ in range(5):
        ea._one_generation_evolution()
    assert ea.population.shape == (30, 2)
    assert len(ea.fitness_values) == 30

def test_EA_one_generation_evolution_multiple_times_elitism():
    ea = EvolutionaryAlgorithm()
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ELITISM
    ea.set_population_size(30)
    ea._initialize_population()
    ea._evaluate_fitness()
    for _ in range(5):
        ea._one_generation_evolution()
    assert ea.population.shape == (30, 2)
    assert len(ea.fitness_values) == 30

def test_EA_one_generation_evolution_multiple_times_roulette_wheel():
    ea = EvolutionaryAlgorithm()
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL
    ea.set_population_size(30)
    ea._initialize_population()
    ea._evaluate_fitness()
    for _ in range(5):
        ea._one_generation_evolution()
    assert ea.population.shape == (30, 2)
    assert len(ea.fitness_values) == 30

def test_EA_one_generation_evolution_multiple_times_crossing_type():
    ea = EvolutionaryAlgorithm()
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.set_population_size(30)
    ea._initialize_population()
    ea._evaluate_fitness()
    for _ in range(5):
        ea._one_generation_evolution()
    assert ea.population.shape == (30, 2)
    assert len(ea.fitness_values) == 30

def test_EA_one_generation_evolution_multiple_times_uniform_type():
    ea = EvolutionaryAlgorithm()
    ea.evolution_inst.crossing_type = Crossing_Type.UNIFORM
    ea.set_population_size(30)
    ea._initialize_population()
    ea._evaluate_fitness()
    for _ in range(5):
        ea._one_generation_evolution()
    assert ea.population.shape == (30, 2)
    assert len(ea.fitness_values) == 30

def test_EA_get_best_fitness_per_generation():
    ea = EvolutionaryAlgorithm()
    ea.best_fitness_per_generation = [1.0, 2.0, 3.0]
    assert ea.get_best_fitness_per_generation() == [1.0, 2.0, 3.0]

def test_EA_get_best_individual_per_generation():
    ea = EvolutionaryAlgorithm()
    ind1 = np.array([1.0, 2.0])
    ind2 = np.array([3.0, 4.0])
    ea.best_individual_per_generation = [ind1, ind2]
    assert len(ea.get_best_individual_per_generation()) == 2

def test_EA_restart_algorithm():
    ea = EvolutionaryAlgorithm()
    ea.best_fitness_per_generation = [1.0, 2.0, 3.0]
    ea.best_individual_per_generation = [np.array([1.0, 2.0])]
    ea.restart_algorithm()
    assert ea.best_fitness_per_generation == []
    assert ea.best_individual_per_generation == []

def test_EA_restart_multiple_times():
    ea = EvolutionaryAlgorithm()
    for _ in range(3):
        ea.best_fitness_per_generation = [1.0]
        ea.best_individual_per_generation = [np.array([1.0, 2.0])]
        ea.restart_algorithm()
        assert ea.best_fitness_per_generation == []
        assert ea.best_individual_per_generation == []

def test_EA_run_algorithm_elitism_mean_normal():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(500)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ELITISM
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.evolution_inst.set_crossing_probability(0.8)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_elitism_mean_binary_exponential():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(500)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ELITISM
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
    ea.evolution_inst.set_crossing_probability(0.8)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_elitism_random_normal():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(10000)
    ea.set_population_size(5000)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ELITISM
    ea.evolution_inst.crossing_type = Crossing_Type.RANDOM_BETWEEN_PARENTS
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.evolution_inst.set_crossing_probability(0.7)
    ea.run_algorithm()
    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_elitism_binary_exponential():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(500)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ELITISM
    ea.evolution_inst.crossing_type = Crossing_Type.RANDOM_BETWEEN_PARENTS
    ea.evolution_inst.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
    ea.evolution_inst.set_crossing_probability(0.7)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_roulette_wheel_mean_normal():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(500)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.evolution_inst.set_crossing_probability(0.8)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_roulette_wheel_mean_binary_exponential():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(50)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
    ea.evolution_inst.set_crossing_probability(0.8)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_roulette_wheel_normal():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(500)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL
    ea.evolution_inst.crossing_type = Crossing_Type.RANDOM_BETWEEN_PARENTS
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.evolution_inst.set_crossing_probability(0.7)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_roulette_wheel_binary_exponential():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(50)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL
    ea.evolution_inst.crossing_type = Crossing_Type.RANDOM_BETWEEN_PARENTS
    ea.evolution_inst.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
    ea.evolution_inst.set_crossing_probability(0.7)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_tournament_mean_normal():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(500)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.evolution_inst.set_crossing_probability(0.8)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_tournament_mean_binary_exponential():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(50)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
    ea.evolution_inst.set_crossing_probability(0.8)
    ea.run_algorithm()


    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_low_crossing_probability():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(10000)
    ea.set_population_size(500)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.evolution_inst.set_crossing_probability(0.3)
    ea.run_algorithm()

    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_high_crossing_probability():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(10000)
    ea.set_population_size(500)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.evolution_inst.set_crossing_probability(0.95)

    ea.run_algorithm()

    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_high_precision_binary_exponential():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(50)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
    ea.evolution_inst.set_crossing_probability(0.8)
    ea.evolution_inst.set_binary_exponential_mutation_params(np.array([200, 200]), 20)
    ea.run_algorithm()

    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_low_precision_binary_exponential():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(50)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
    ea.evolution_inst.set_crossing_probability(0.8)
    ea.evolution_inst.set_binary_exponential_mutation_params(np.array([200, 200]), 8)
    ea.run_algorithm()

    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_restart_and_rerun():
    ea = EvolutionaryAlgorithm()
    ea.set_seed(42)
    ea.set_number_of_generations(1000)
    ea.set_population_size(50)
    ea.evolution_inst.parent_selection_type = Crossover_Selection_Type.ELITISM
    ea.evolution_inst.crossing_type = Crossing_Type.MEAN
    ea.evolution_inst.mutation_type = Mutation_Type.NORMAL
    ea.evolution_inst.set_crossing_probability(0.8)

    ea.run_algorithm()
    first_run_fitness = len(ea.best_fitness_per_generation)
    ea.restart_algorithm()
    ea.run_algorithm()

    np.testing.assert_array_almost_equal(ea.best_individual_per_generation[-1], [0, 0], decimal=1)

def test_EA_run_algorithm_multiple_seeds():
    seeds = [42, 123, 456, 789, 999]
    best_individuals = []

    for seed in seeds:
        ea = EvolutionaryAlgorithm()
        ea.set_seed(seed)
        ea.run_algorithm()
        best_individuals.append(ea.best_individual_per_generation[-1])

    for best_individual in best_individuals:
        np.testing.assert_array_almost_equal(best_individual, [0, 0], decimal=1)