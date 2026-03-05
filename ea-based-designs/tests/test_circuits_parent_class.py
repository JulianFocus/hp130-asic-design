import pytest
import logging
import numpy as np
from circuits.circuits import Circuit


def test_circuit_parent_get_num_genes():
    circuit = Circuit(5, np.array([[0, 10], [0, 20]]), 2)
    assert circuit.get_num_genes() == 5

def test_circuit_parent_set_num_genes():
    circuit = Circuit(5, np.array([[0, 10]]), 2)
    circuit.set_num_genes(10)
    assert circuit.get_num_genes() == 10

def test_circuit_parent_set_num_genes_zero():
    circuit = Circuit(5, np.array([[0, 10]]), 2)
    circuit.set_num_genes(0)
    assert circuit.get_num_genes() == 0

def test_circuit_parent_set_num_genes_negative():
    circuit = Circuit(5, np.array([[0, 10]]), 2)
    circuit.set_num_genes(-5)
    assert circuit.get_num_genes() == -5

def test_circuit_parent_get_gene_ranges():
    ranges = np.array([[0, 10], [5, 15]])
    circuit = Circuit(2, ranges, 2)
    np.testing.assert_array_equal(circuit.get_gene_ranges(), ranges)

def test_circuit_parent_set_gene_ranges():
    circuit = Circuit(2, np.array([[0, 10]]), 2)
    new_ranges = np.array([[0, 20], [10, 30]])
    circuit.set_gene_ranges(new_ranges)
    np.testing.assert_array_equal(circuit.get_gene_ranges(), new_ranges)

def test_circuit_parent_get_gene_precision():
    circuit = Circuit(5, np.array([[0, 10]]), 2)
    assert circuit.get_gene_precision() == 2

def test_circuit_parent_set_gene_precision():
    circuit = Circuit(5, np.array([[0, 10]]), 2)
    circuit.set_gene_precision(4)
    assert circuit.get_gene_precision() == 4

def test_circuit_parent_set_gene_precision_zero():
    circuit = Circuit(5, np.array([[0, 10]]), 2)
    circuit.set_gene_precision(0)
    assert circuit.get_gene_precision() == 0

def test_circuit_parent_set_gene_precision_negative():
    circuit = Circuit(5, np.array([[0, 10]]), 2)
    circuit.set_gene_precision(-1)
    assert circuit.get_gene_precision() == -1

def test_circuit_parent_truncate_clips_above_max():
    circuit = Circuit(2, np.array([[0, 10], [0, 20]]), 2)
    population = np.array([[15, 25], [5, 10]])
    result = circuit.truncate_population_genes(population)
    expected = np.array([[10, 20], [5, 10]])
    np.testing.assert_array_equal(result, expected)

def test_circuit_parent_truncate_clips_below_min():
    circuit = Circuit(2, np.array([[5, 10], [10, 20]]), 2)
    population = np.array([[2, 8], [15, 5]])
    result = circuit.truncate_population_genes(population)
    expected = np.array([[5, 10], [10, 10]])
    np.testing.assert_array_equal(result, expected)

def test_circuit_parent_truncate_within_range():
    circuit = Circuit(2, np.array([[0, 10], [0, 20]]), 2)
    population = np.array([[5, 15], [2, 10]])
    result = circuit.truncate_population_genes(population)
    expected = np.array([[5, 15], [2, 10]])
    np.testing.assert_array_equal(result, expected)

def test_circuit_parent_truncate_rounds_precision():
    circuit = Circuit(2, np.array([[0, 10], [0, 20]]), 2)
    population = np.array([[5.12345, 15.6789]])
    result = circuit.truncate_population_genes(population)
    expected = np.array([[5.12, 15.68]])
    np.testing.assert_array_almost_equal(result, expected)

def test_circuit_parent_truncate_precision_zero():
    circuit = Circuit(2, np.array([[0, 10], [0, 20]]), 0)
    population = np.array([[5.7, 15.3]])
    result = circuit.truncate_population_genes(population)
    expected = np.array([[6, 15]])
    np.testing.assert_array_equal(result, expected)

def test_circuit_parent_truncate_large_population():
    circuit = Circuit(5, np.array([[0, 100]]*5), 1)
    population = np.random.uniform(-10, 110, (100, 5))
    result = circuit.truncate_population_genes(population)
    assert result.shape == population.shape
    assert np.all(result >= 0) and np.all(result <= 100)

def test_circuit_parent_truncate_negative_range():
    circuit = Circuit(2, np.array([[-10, -5], [-20, -10]]), 1)
    population = np.array([[-3, -8], [-25, 0]])
    result = circuit.truncate_population_genes(population)
    expected = np.array([[-5, -10], [-10, -10]])
    np.testing.assert_array_equal(result, expected)

def test_circuit_parent_truncate_mixed_range():
    circuit = Circuit(2, np.array([[-5, 5], [-10, 10]]), 1)
    population = np.array([[10, 15], [-15, -11]])
    result = circuit.truncate_population_genes(population)
    expected = np.array([[5, 10], [-5, -10]])
    np.testing.assert_array_equal(result, expected)

def test_circuit_parent_truncate_empty_population():
    circuit = Circuit(2, np.array([[0, 10], [0, 20]]), 2)
    population = np.array([]).reshape(0, 2)
    result = circuit.truncate_population_genes(population)
    assert result.shape == (0, 2)

def test_circuit_parent_truncate_single_gene():
    circuit = Circuit(1, np.array([[0, 10]]), 2)
    population = np.array([[5.555], [15.666], [-2.333]])
    result = circuit.truncate_population_genes(population)
    expected = np.array([[5.56], [10.0], [0.0]])
    np.testing.assert_array_almost_equal(result, expected)
