import pytest
import logging
import numpy as np
from circuits.circuits import *

test_circuit_logger = logging.getLogger(__name__)


def test_f6_circuit_initialization():
    """Test F6Circuit initialization."""
    circuit = F6Circuit()
    assert circuit.num_genes == 2
    assert circuit.gene_ranges.shape == (2, 2)
    assert circuit.gene_precision == 4
    assert np.allclose(circuit.gene_ranges, [[-100, 100], [-100, 100]])

def test_f6_circuit_calculate_fitness_valid_input():
    """Test F6 fitness with valid 2D population."""
    circuit = F6Circuit()
    population = np.array([[0, 0], [1, 1], [-1, -1]])
    result = circuit.calculate_fitness(population)
    assert result.shape == (3,)
    assert np.all(result >= 0) and np.all(result <= 1)

def test_f6_circuit_calculate_fitness_single_point():
    """Test F6 fitness with single point."""
    circuit = F6Circuit()
    population = np.array([[0, 0]])
    result = circuit.calculate_fitness(population)
    assert result.shape == (1,)
    assert result[0] == 1

def test_f6_circuit_calculate_fitness_invalid_dimensions():
    """Test F6 fitness raises error for wrong dimensions."""
    circuit = F6Circuit()
    population = np.array([[1, 2, 3]])
    with pytest.raises(ValueError, match="exactly two dimensions"):
        circuit.calculate_fitness(population)

def test_f6_circuit_calculate_fitness_one_dimension():
    """Test F6 fitness raises error for 1D input."""
    circuit = F6Circuit()
    population = np.array([[1]])
    with pytest.raises(ValueError):
        circuit.calculate_fitness(population)

def test_f6_circuit_calculate_fitness_large_values():
    """Test F6 fitness with large coordinate values."""
    circuit = F6Circuit()
    population = np.array([[100, 100], [-100, -100]])
    result = circuit.calculate_fitness(population)
    assert result.shape == (2,)
    assert np.all(np.isfinite(result))

def test_f6_circuit_calculate_fitness_return_type():
    """Test F6 fitness returns numpy array."""
    circuit = F6Circuit()
    population = np.array([[1.5, 2.5]])
    result = circuit.calculate_fitness(population)
    assert isinstance(result, np.ndarray)
    assert result.dtype == np.float64

def test_f6_circuit_generate_population():
    """Test population generation."""
    circuit = F6Circuit()
    population = circuit.generate_population(10)
    assert population.shape == (10, 2)
    assert np.all(population >= -100) and np.all(population <= 100)

def test_f6_circuit_generate_population_size_variations():
    """Test population generation with different sizes."""
    circuit = F6Circuit()
    for size in [1, 5, 50]:
        population = circuit.generate_population(size)
        assert population.shape == (size, 2)

def test_f6_circuit_fitness_at_optimum():
    """Test F6 fitness at the optimum point."""
    circuit = F6Circuit()
    population = np.array([[0, 0]])
    result = circuit.calculate_fitness(population)
    assert result[0] == 1
