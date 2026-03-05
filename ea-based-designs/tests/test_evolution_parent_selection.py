import pytest
import logging
import sys
import os
import numpy as np
from evolution.evolution import Evolution, Crossover_Selection_Type

logger = logging.getLogger(__name__)



def test_evolution_parent_selection_elitism_selection_basic(evolution):
    """Test elitism selection with basic population."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    evolution.parent_selection_type = Crossover_Selection_Type.ELITISM
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert parents.shape[1] == 2
    assert (np.array_equal(parents[0], np.array([5, 6]))) and (np.array_equal(parents[1], np.array([7, 8])))

def test_evolution_parent_selection_roulette_wheel_selection_basic(evolution):
    """Test roulette wheel selection with basic population."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    evolution.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert parents.shape[1] == 2

def test_evolution_parent_selection_tournament_selection_basic(evolution):
    """Test tournament selection with basic population."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    evolution.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert parents.shape[1] == 2

def test_evolution_parent_selection_odd_population_size(evolution):
    """Test selection with odd population size."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0, 5.0])

    evolution.parent_selection_type = Crossover_Selection_Type.ELITISM
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0

def test_evolution_parent_selection_parent_proportion_edge_cases(evolution):
    """Test parent selection with different parent proportions."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    for proportion in [0.0001, 0.25, 0.5, 0.75, 0.999]:
        evolution.parent_proportion = proportion
        evolution.parent_selection_type = Crossover_Selection_Type.ELITISM
        parents = evolution.select_parents(population, fitness_values)
        assert parents.shape[0] % 2 == 0

def test_evolution_parent_selection_reproducibility_with_seed(evolution):
    """Test that results are reproducible with same seed."""
    population = np.random.RandomState(42).randn(10, 5)
    fitness_values = np.random.RandomState(42).randn(10)

    evolution.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL

    np.random.seed(123)
    parents1 = evolution.select_parents(population, fitness_values)

    np.random.seed(123)
    parents2 = evolution.select_parents(population, fitness_values)

    assert np.array_equal(parents1, parents2)

def test_evolution_parent_selection_different_seeds_produce_different_results(evolution):
    """Test that different seeds produce different results."""
    population = np.random.RandomState(42).randn(10, 5)
    fitness_values = np.random.RandomState(42).randn(10)

    evolution.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL

    np.random.seed(123)
    parents1 = evolution.select_parents(population, fitness_values)

    np.random.seed(456)
    parents2 = evolution.select_parents(population, fitness_values)

    assert not np.array_equal(parents1, parents2)

def test_evolution_parent_selection_large_population(evolution):
    """Test selection with large population."""
    population = np.random.randn(1000, 10)
    fitness_values = np.random.randn(1000)

    evolution.parent_selection_type = Crossover_Selection_Type.ELITISM
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert parents.shape[1] == 10

def test_evolution_parent_selection_all_selection_types(evolution):
    """Test all selection types are available."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    selection_types = [
        Crossover_Selection_Type.ELITISM,
        Crossover_Selection_Type.ROULETTE_WHEEL,
        Crossover_Selection_Type.TOURNAMENT
    ]

    for selection_type in selection_types:
        evolution.parent_selection_type = selection_type
        parents = evolution.select_parents(population, fitness_values)
        assert parents.shape[0] > 0


def test_evolution_parent_selection_invalid_parent_proportion_zero(evolution):
    """Test that parent_proportion of 0 raises ValueError."""
    with pytest.raises(ValueError, match="parent_proportion must be between 0 and 1"):
        evolution.set_parent_proportion(0.0)

def test_evolution_parent_selection_invalid_parent_proportion_one(evolution):
    """Test that parent_proportion of 1 raises ValueError."""
    with pytest.raises(ValueError, match="parent_proportion must be between 0 and 1"):
        evolution.set_parent_proportion(1.0)

def test_evolution_parent_selection_invalid_parent_proportion_negative(evolution):
    """Test that negative parent_proportion raises ValueError."""
    with pytest.raises(ValueError, match="parent_proportion must be between 0 and 1"):
        evolution.set_parent_proportion(-0.5)

def test_evolution_parent_selection_invalid_parent_proportion_greater_than_one(evolution):
    """Test that parent_proportion > 1 raises ValueError."""
    with pytest.raises(ValueError, match="parent_proportion must be between 0 and 1"):
        evolution.set_parent_proportion(1.5)

def test_evolution_parent_selection_invalid_crossing_probability_negative(evolution):
    """Test that negative crossing_probability raises ValueError."""
    with pytest.raises(ValueError, match="crossing_probability must be between 0 and 1"):
        evolution.set_crossing_probability(-0.1)

def test_evolution_parent_selection_invalid_crossing_probability_greater_than_one(evolution):
    """Test that crossing_probability > 1 raises ValueError."""
    with pytest.raises(ValueError, match="crossing_probability must be between 0 and 1"):
        evolution.set_crossing_probability(1.5)

def test_evolution_parent_selection_invalid_mutation_probability_negative(evolution):
    """Test that negative mutation_probability raises ValueError."""
    with pytest.raises(ValueError, match="mutation_probability must be between 0 and 1"):
        evolution.set_mutation_probability(-0.1)

def test_evolution_parent_selection_invalid_mutation_probability_greater_than_one(evolution):
    """Test that mutation_probability > 1 raises ValueError."""
    with pytest.raises(ValueError, match="mutation_probability must be between 0 and 1"):
        evolution.set_mutation_probability(1.5)

def test_evolution_parent_selection_empty_population(evolution):
    """Test selection with empty population."""
    population = np.array([]).reshape(0, 2)
    fitness_values = np.array([])

    evolution.parent_selection_type = Crossover_Selection_Type.ELITISM
    with pytest.raises((ValueError, IndexError)):
        evolution.select_parents(population, fitness_values)

def test_evolution_parent_selection_negative_fitness_values(evolution):
    """Test selection with negative fitness values."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([-4.0, -3.0, -2.0, -1.0])

    evolution.parent_selection_type = Crossover_Selection_Type.ELITISM
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert (np.array_equal(parents[0], np.array([5, 6]))) and (np.array_equal(parents[1], np.array([7, 8])))

def test_evolution_parent_selection_mismatched_population_fitness_length(evolution):
    """Test that mismatched population and fitness lengths raise error."""
    population = np.array([[1, 2], [3, 4], [5, 6]])
    fitness_values = np.array([1.0, 2.0])

    evolution.parent_selection_type = Crossover_Selection_Type.ELITISM
    with pytest.raises((ValueError, IndexError)):
        evolution.select_parents(population, fitness_values)

def test_evolution_parent_selection_invalid_selection_type(evolution):
    """Test that invalid selection type string raises ValueError."""
    with pytest.raises(ValueError, match="crossover_selection_type must be one of"):
        evolution.set_parent_selection_type("INVALID_TYPE")

def test_evolution_parent_selection_non_integer_seed(evolution):
    """Test that non-integer seed raises ValueError."""
    with pytest.raises(ValueError, match="Seed must be an integer"):
        evolution.set_seed(3.14)

def test_evolution_parent_selection_roulette_wheel_with_zero_fitness(evolution):
    """Test roulette wheel selection with all zero fitness values."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([0.0, 0.0, 0.0, 0.0])

    evolution.parent_selection_type = Crossover_Selection_Type.ROULETTE_WHEEL
    with pytest.raises((ValueError, ZeroDivisionError)):
        evolution.select_parents(population, fitness_values)

def test_evolution_parent_selection_very_small_parent_proportion(evolution):
    """Test selection with very small parent proportion rounds correctly."""
    population = np.random.randn(100, 5)
    fitness_values = np.random.randn(100)

    evolution.parent_proportion = 0.01
    evolution.parent_selection_type = Crossover_Selection_Type.ELITISM
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert parents.shape[1] == 5

def test_evolution_parent_selection_tournament_selection_size_one(evolution):
    """Test tournament selection with tournament size of 1."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    evolution.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    evolution.set_parent_selection_tournament_size(1)
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert parents.shape[1] == 2

def test_evolution_parent_selection_tournament_selection_size_population(evolution):
    """Test tournament selection with tournament size equal to population size."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    evolution.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    evolution.set_parent_selection_tournament_size(4)
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert parents.shape[1] == 2

def test_evolution_parent_selection_tournament_selection_size_half_population(evolution):
    """Test tournament selection with tournament size of half population."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    evolution.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    evolution.set_parent_selection_tournament_size(2)
    parents = evolution.select_parents(population, fitness_values)

    assert parents.shape[0] % 2 == 0
    assert parents.shape[1] == 2

def test_evolution_parent_selection_tournament_selection_invalid_size_zero(evolution):
    """Test that tournament size of 0 raises ValueError."""
    with pytest.raises(ValueError, match="tournament_size must be at least 1"):
        evolution.set_parent_selection_tournament_size(0)

def test_evolution_parent_selection_tournament_selection_invalid_size_negative(evolution):
    """Test that negative tournament size raises ValueError."""
    with pytest.raises(ValueError, match="tournament_size must be at least 1."):
        evolution.set_parent_selection_tournament_size(-1)

def test_evolution_parent_selection_tournament_selection_size_exceeds_population(evolution):
    """Test tournament selection with size exceeding population."""
    population = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    fitness_values = np.array([1.0, 2.0, 3.0, 4.0])

    evolution.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    evolution.set_parent_selection_tournament_size(10)
    
    with pytest.raises(ValueError, match="Tournament size cannot be greater than the population size."):
        evolution.select_parents(population, fitness_values)

def test_evolution_parent_selection_tournament_selection_large_population(evolution):
    """Test tournament selection with large population and various sizes."""
    population = np.random.randn(1000, 10)
    fitness_values = np.random.randn(1000)

    for tournament_size in [1, 5, 10, 50, 100]:
        evolution.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
        evolution.set_parent_selection_tournament_size(tournament_size)
        parents = evolution.select_parents(population, fitness_values)

        assert parents.shape[0] % 2 == 0
        assert parents.shape[1] == 10

def test_evolution_parent_selection_tournament_selection_reproducibility(evolution):
    """Test tournament selection reproducibility with seed."""
    population = np.random.RandomState(42).randn(10, 5)
    fitness_values = np.random.RandomState(42).randn(10)

    evolution.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
    evolution.set_parent_selection_tournament_size(3)

    np.random.seed(789)
    parents1 = evolution.select_parents(population, fitness_values)

    np.random.seed(789)
    parents2 = evolution.select_parents(population, fitness_values)

    assert np.array_equal(parents1, parents2)
