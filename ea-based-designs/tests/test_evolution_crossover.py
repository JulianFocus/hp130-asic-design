import pytest
import logging
import sys
import os
import numpy as np
from evolution.evolution import Evolution, Crossing_Type

test_evolution_crossover_logger = logging.getLogger(__name__)

def test_crossover_output_shape(evolution):
    """Test that crossover returns correct output shape."""
    np.random.seed(42)
    parents = np.random.rand(4, 3)
    offsprings = evolution.crossover(parents)
    assert offsprings.shape == (2, 3), "Output shape should be (N//2, M)"

def test_crossover_output_type(evolution):
    """Test that crossover returns numpy array."""
    np.random.seed(42)
    parents = np.random.rand(4, 3)
    offsprings = evolution.crossover(parents)
    assert isinstance(offsprings, np.ndarray), "Output should be numpy array"

def test_crossover_odd_population_raises_error(evolution):
    """Test that odd population size raises ValueError."""
    np.random.seed(42)
    parents = np.random.rand(5, 3)
    with pytest.raises(ValueError, match="Population size N must be even"):
        evolution.crossover(parents)

def test_crossover_output_values_in_range(evolution):
    """Test that crossover output values are within parent value ranges."""
    np.random.seed(42)
    parents = np.random.rand(4, 3) * 10
    offsprings = evolution.crossover(parents)
    assert np.all(offsprings >= 0) and np.all(offsprings <= 10), \
        "Offspring values should be within parent value ranges"

def test_crossover_reproducibility(evolution):
    """Test that crossover is reproducible with same seed."""
    parents = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]])

    np.random.seed(123)
    offsprings1 = evolution.crossover(parents.copy())

    np.random.seed(123)
    offsprings2 = evolution.crossover(parents.copy())

    np.testing.assert_array_equal(offsprings1, offsprings2, \
        "Same seed should produce identical results")

def test_crossover_single_pair(evolution):
    """Test crossover with minimum population (2 parents)."""
    np.random.seed(42)
    parents = np.array([[1.0, 2.0], [3.0, 4.0]])
    offsprings = evolution.crossover(parents)
    assert offsprings.shape == (1, 2), "Should handle single parent pair"

def test_crossover_different_probabilities(evolution):
    """Test crossover with different crossing probabilities."""
    np.random.seed(42)
    parents = np.random.rand(10, 5)

    for prob in [0.0, 0.5, 1.0]:
        evolution.crossing_probability = prob
        offsprings = evolution.crossover(parents)
        assert offsprings.shape == (5, 5)
        assert isinstance(offsprings, np.ndarray)

def test_crossover_mean_crossing_type(evolution):
    """Test crossover with MEAN crossing type."""
    evolution.crossing_type = Crossing_Type.MEAN
    evolution.crossing_probability = 1.0

    np.random.seed(42)
    parents = np.array([[1.0, 2.0], [3.0, 4.0]])
    offsprings = evolution.crossover(parents)

    expected = np.array([[2.0, 3.0]])  # Mean of each pair
    np.testing.assert_array_almost_equal(offsprings, expected)

def test_crossover_random_between_parents_type(evolution):
    """Test crossover with RANDOM_BETWEEN_PARENTS crossing type."""
    evolution.crossing_type = Crossing_Type.RANDOM_BETWEEN_PARENTS
    evolution.crossing_probability = 1.0

    np.random.seed(42)
    parents = np.array([[1.0, 5.0], [3.0, 2.0]])
    offsprings = evolution.crossover(parents)

    # Values should be within parent ranges
    assert np.all(offsprings[:, 0] >= 1.0) and np.all(offsprings[:, 0] <= 3.0)
    assert np.all(offsprings[:, 1] >= 2.0) and np.all(offsprings[:, 1] <= 5.0)

def test_crossover_mean_vs_random_crossing(evolution):
    """Test that different crossing types produce different results."""

    parents = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]])

    evolution.crossing_type = Crossing_Type.MEAN
    evolution.crossing_probability = 1.0
    np.random.seed(42)
    mean_offsprings = evolution.crossover(parents.copy())

    evolution.crossing_type = Crossing_Type.RANDOM_BETWEEN_PARENTS
    np.random.seed(42)
    random_offsprings = evolution.crossover(parents.copy())

    # They should not be identical (very high probability)
    assert not np.allclose(mean_offsprings, random_offsprings)

def test_crossover_crossing_type_invalid(evolution):
    """Test that invalid crossing type raises ValueError."""
    evolution.crossing_type = "INVALID_TYPE"
    evolution.crossing_probability = 1.0

    parents = np.array([[1.0, 2.0], [3.0, 4.0]])
    with pytest.raises(ValueError, match="Unknown crossing_type"):
        evolution.crossover(parents)
