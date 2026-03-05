import pytest
import logging
import numpy as np
import sys
from circuits.circuits import *

def test_eliptic_circuit_3rdOrder_transfer_function_returns_correct_type():
    """Test that transfer_function returns a valid scipy transfer function."""
    circuit = ElipticFilter3rdOrder()
    individual = circuit.generate_population(2)[0]

    tf = circuit.transfer_function(individual)
    assert isinstance(tf, (signal.TransferFunction, signal.ZerosPolesGain, tuple, list))


def test_eliptic_circuit_3rdOrder_load_individual_sets_correct_values():
    """Test that load_individual correctly assigns gene values to components."""
    circuit = ElipticFilter3rdOrder()
    individual = np.array([1.5, 2.5, 3.5, 4.5])
    circuit.load_individual(individual)
    
    assert circuit.C1.parameters['capacitance']['value'] == 1.5
    assert circuit.C2.parameters['capacitance']['value'] == 2.5
    assert circuit.L1.parameters['inductance']['value'] == 3.5
    assert circuit.C3.parameters['capacitance']['value'] == 4.5

def test_eliptic_circuit_3rdOrder_show_individual_peformance():
    """Test that load_individual correctly assigns gene values to components."""
    circuit = ElipticFilter3rdOrder(wc=2*np.pi*1, ws=2*np.pi*2)
    individual = np.array([188.0e-3, 44.39e-3, 143.9e-3, 188.0e-3])
    circuit.load_individual(individual)
    
    circuit.show_individual_peformance(individual=individual, n_points=1000)

def test_eliptic_circuit_3rdOrder_area_outside_spec_simple_case():
    """Test area_outside_spec with a simple individual and verify penalty calculation."""
    circuit = ElipticFilter3rdOrder(wc=1.0, ws=2.0, amax_db=-1.0, amin_db=-25.0)
    individual = np.array([1.0, 1.0, 1.0, 1.0])
    
    result = circuit.area_outside_spec(
        n_points=100,
        grid="log",
        eps=1e-15,
        return_details=True,
        individual=individual
    )
    
    assert isinstance(result, dict)
    assert "area_total" in result
    assert "area_passband" in result
    assert "area_stopband" in result
    assert "area_ceiling_global" in result
    assert result["area_total"] >= 0.0
    assert result["area_passband"] >= 0.0
    assert result["area_stopband"] >= 0.0
    assert result["area_ceiling_global"] >= 0.0
    assert len(result["w"]) > 0
    assert len(result["mag_db"]) == len(result["w"])

def test_eliptic_circuit_3rdOrder_area_outside_spec_return_types():
    """Test that area_outside_spec returns correct data types."""
    circuit = ElipticFilter3rdOrder()
    individual = circuit.generate_population(1)[0]
    
    result = circuit.area_outside_spec(individual=individual, return_details=True)
    assert isinstance(result["area_total"], (float, np.floating))
    assert isinstance(result["area_passband"], (float, np.floating))
    assert isinstance(result["area_stopband"], (float, np.floating))
    assert isinstance(result["area_ceiling_global"], (float, np.floating))
    
    scalar_result = circuit.area_outside_spec(individual=individual, return_details=False)
    assert isinstance(scalar_result, (float, np.floating))

def test_eliptic_circuit_3rdOrder_calculate_fitness_returns_correct_shape():
    """Test that calculate_fitness returns array with correct dimensions."""
    circuit = ElipticFilter3rdOrder()
    population = circuit.generate_population(6)
    fitness = circuit.calculate_fitness(population)
    
    assert fitness.shape == (6,)
    assert np.all((fitness >= 0) & (fitness <= 1))

def test_eliptic_circuit_3rdOrder_generate_population_within_ranges():
    """Test that generated population respects gene ranges."""
    circuit = ElipticFilter3rdOrder()
    population = circuit.generate_population(10)
    
    assert population.shape == (10, circuit.num_genes)
    assert np.all(population >= circuit.gene_ranges[:, 0])
    assert np.all(population <= circuit.gene_ranges[:, 1])
