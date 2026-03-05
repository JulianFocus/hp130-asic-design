import pytest
import logging
import sys
import os
import numpy as np

test_evolution_mutate_logger = logging.getLogger(__name__)

@pytest.mark.parametrize(('use_normal_mutation'), [(0.1)], indirect=True)
def test_evolution_mutate_returns_ndarray(evolution, use_normal_mutation):
    """Test that mutate returns a numpy ndarray"""
    offsprings = np.array([[1.0, 2.0], [3.0, 4.0]])
    chromosomes_std = np.array([0.1, 0.1])
    evolution.set_normal_mutation_std(chromosomes_std)
    result = evolution.mutate(offsprings)
    assert isinstance(result, np.ndarray)

@pytest.mark.parametrize(('use_normal_mutation'), [(np.array([0.1, 0.1, 0.1]))], indirect=True)
def test_evolution_mutate_preserves_shape(evolution, use_normal_mutation):
    """Test that mutate preserves the shape of offsprings"""
    offsprings = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]])
    result = evolution.mutate(offsprings)
    assert result.shape == offsprings.shape

@pytest.mark.parametrize(('use_normal_mutation'), [(np.array([0.1, 0.1]))], indirect=True)
def test_evolution_mutate_with_zero_probability(evolution, use_normal_mutation):
    """Test that no mutation occurs when mutation_probability is 0"""
    evolution.mutation_probability = 0.0
    offsprings = np.array([[1.0, 2.0], [3.0, 4.0]])
    original = offsprings.copy()
    result = evolution.mutate(offsprings)
    np.testing.assert_array_equal(result, original)

@pytest.mark.parametrize(('use_normal_mutation'), [(np.array([0.1, 0.1]))], indirect=True)
def test_evolution_mutate_with_seed_reproducibility(evolution, use_normal_mutation):
    """Test that mutations are reproducible with the same seed"""
    offsprings1 = np.array([[1.0, 2.0], [3.0, 4.0]])
    offsprings2 = np.array([[1.0, 2.0], [3.0, 4.0]])

    evolution.set_seed(42)
    result1 = evolution.mutate(offsprings1)

    evolution.set_seed(42)
    result2 = evolution.mutate(offsprings2)

    np.testing.assert_array_almost_equal(result1, result2)

@pytest.mark.parametrize(('use_normal_mutation'), [(np.ones((10,)) * 0.5)], indirect=True)
def test_evolution_mutate_modifies_values_with_high_probability(evolution, use_normal_mutation):
    """Test that mutations occur with high probability"""
    evolution.set_seed(42)
    evolution.mutation_probability = 0.99
    offsprings = np.zeros((10, 10))

    result = evolution.mutate(offsprings)
    # Most values should be non-zero after mutation
    assert np.count_nonzero(result) > 50

@pytest.mark.parametrize(('use_normal_mutation'), [ np.array([0.01])], indirect=True)
def test_evolution_mutate_respects_standard_deviation(evolution, use_normal_mutation):
    """Test that mutations respect the standard deviation parameter"""
    evolution.set_seed(42)
    evolution.mutation_probability = 1.0

    offsprings = np.zeros((100, 1))

    result = evolution.mutate(offsprings)
    mutations = result - offsprings
    # Most mutations should be within 3 standard deviations
    assert np.sum(np.abs(mutations) < 0.03) > 95

@pytest.mark.parametrize(('use_binary_exponential_mutation'), [(np.array([0.1, 0.1]), 5)], indirect=True)
def test_evolution_mutate_binary_exponential_returns_ndarray(evolution, use_binary_exponential_mutation):
    """Test that mutate returns a numpy ndarray with binary exponential mutation"""
    offsprings = np.array([[1.0, 2.0], [3.0, 4.0]])
    result = evolution.mutate(offsprings)
    assert isinstance(result, np.ndarray)

@pytest.mark.parametrize(('use_binary_exponential_mutation'), [(np.array([0.1, 0.1, 0.1]), 5)], indirect=True)
def test_evolution_mutate_binary_exponential_preserves_shape(evolution, use_binary_exponential_mutation):
    """Test that mutate preserves the shape of offsprings with binary exponential mutation"""
    offsprings = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]])
    result = evolution.mutate(offsprings)
    assert result.shape == offsprings.shape

@pytest.mark.parametrize(('use_binary_exponential_mutation'), [(np.array([0.1, 0.1]), 5)], indirect=True)
def test_evolution_mutate_binary_exponential_with_zero_probability(evolution, use_binary_exponential_mutation):
    """Test that no mutation occurs with binary exponential when mutation_probability is 0"""
    evolution.mutation_probability = 0.0
    offsprings = np.array([[1.0, 2.0], [3.0, 4.0]])
    original = offsprings.copy()
    result = evolution.mutate(offsprings)
    np.testing.assert_array_equal(result, original)

@pytest.mark.parametrize(('use_binary_exponential_mutation'), [(np.array([0.1, 0.1]), 5)], indirect=True)
def test_evolution_mutate_binary_exponential_with_seed_reproducibility(evolution, use_binary_exponential_mutation):
    """Test that binary exponential mutations are reproducible with the same seed"""
    offsprings1 = np.array([[1.0, 2.0], [3.0, 4.0]])
    offsprings2 = np.array([[1.0, 2.0], [3.0, 4.0]])

    evolution.set_seed(42)
    result1 = evolution.mutate(offsprings1)

    evolution.set_seed(42)
    result2 = evolution.mutate(offsprings2)

    np.testing.assert_array_almost_equal(result1, result2)

@pytest.mark.parametrize(('use_binary_exponential_mutation'), [(np.ones((10,)) * 0.5, 5)], indirect=True)
def test_evolution_mutate_binary_exponential_modifies_values_with_high_probability(evolution, use_binary_exponential_mutation):
    """Test that binary exponential mutations occur with high probability"""
    evolution.set_seed(42)
    evolution.mutation_probability = 0.99
    offsprings = np.zeros((10, 10))

    result = evolution.mutate(offsprings)
    # Most values should be non-zero after mutation
    assert np.count_nonzero(result) > 50

@pytest.mark.parametrize(('use_binary_exponential_mutation'), [(np.array([0.2]), 5)], indirect=True)
def test_evolution_mutate_binary_exponential_respects_mutation_range(evolution, use_binary_exponential_mutation):
    """Test that binary exponential mutations respect the mutation range parameter"""
    evolution.set_seed(42)
    evolution.mutation_probability = 1.0
    offsprings = np.zeros((100, 1))

    result = evolution.mutate(offsprings)
    mutations = result - offsprings
    # Mutations should be bounded by the range (approximately)
    assert np.all(np.abs(mutations) <= 0.2 * 2)

