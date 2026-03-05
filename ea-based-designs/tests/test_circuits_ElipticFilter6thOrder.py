import pytest
import logging
import numpy as np
import sys
from circuits.eliptic_filter_6th_order import *


def test_eliptic_6order_show_individual_peformance():
    """Test plotting transfer function for a specific individual."""
    circuit = ElipticFilter6thOrder()
    individual = [0.6981, 12560, 0.0214, 1.486, 1.1994, 0.0575, 0.6638]
    circuit.show_individual_peformance(individual)
    # If no exception is raised, test passes


def test_eliptic_6order_ngspice_simulate_individual():
    """Test simulation method for a given individual."""
    circuit = ElipticFilter6thOrder()
    individual = [0.6981, 12560, 0.0214, 1.486, 1.1994, 0.0575, 0.6638]
    sim_results = circuit.ngspice_simulate_individual(individual)
    
    assert 'frequency' in sim_results
    assert 'DB(v(n3))' in sim_results
    assert sim_results['frequency'] is not None
    assert sim_results['DB(v(n3))'] is not None
    assert len(sim_results['frequency']) == len(sim_results['DB(v(n3))'])

def test_eliptic_6order_ngspice_simulate_and_plot_individual():
    """Test simulation method for a given individual."""
    circuit = ElipticFilter6thOrder()
    individual = [0.6981, 12560, 0.0214, 1.486, 1.1994, 0.0575, 0.6638]
    sim_results = circuit.ngspice_simulate_individual(individual)
    
    assert 'frequency' in sim_results
    assert 'DB(v(n3))' in sim_results
    assert sim_results['frequency'] is not None
    assert sim_results['DB(v(n3))'] is not None
    assert len(sim_results['frequency']) == len(sim_results['DB(v(n3))'])

    circuit.show_individual_peformance(individual)


def test_eliptic_6order_calculate_fitness_random_population():
    """Test calculate fitness function for a random population."""
    circuit = ElipticFilter6thOrder()
    population_size = 10
    population = circuit.generate_population(population_size)
    fitness_values = circuit.calculate_fitness(population)
    
    assert fitness_values.shape == (population_size,)
    assert np.all(fitness_values > 0)
    assert not np.any(np.isnan(fitness_values))
    assert not np.any(np.isinf(fitness_values))
