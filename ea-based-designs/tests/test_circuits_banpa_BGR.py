import pytest
import logging
import numpy as np
import matplotlib.pyplot as plt
import sys
from circuits.banpa_BGR import *

# ============================================================================
# TC NON-LINEARITY ANALYSIS FUNCTIONS
# ============================================================================

def analyze_tc_nonlinearity_design(individual, circuit=None):
    """Analyze the TC non-linearity of a design.
    
    Parameters:
    -----------
    individual : np.ndarray
        Design parameters
    circuit : BanpaBGR, optional
        Circuit instance to use. If None, creates new one.
    """
    if circuit is None:
        circuit = BanpaBGR()
    
    # Run simulation for this individual
    print("Simulating individual...")
    sim_results = circuit.ngspice_simulate_individual_montecarlo(individual)
    
    # Extract temperature sweep data
    temp_sweep = sim_results['dc_sweep_vref_vs_temp']['results_dict']['temp-sweep']
    Vref_temp = sim_results['dc_sweep_vref_vs_temp']['results_dict']['v(vref)']
    
    print("\n" + "="*70)
    print("TEMPERATURE COEFFICIENT ANALYSIS")
    print("="*70)
    
    # Analyze all runs
    print("\nAnalyzing all Monte Carlo runs for non-linearity...")
    analysis_results = circuit.analyze_tc_nonlinearity(temp_sweep, Vref_temp)
    
    # Summary table
    print("\n" + "-"*70)
    print(f"{'Run':<6} {'R²_Lin':<12} {'R²_Quad':<12} {'ΔR²':<12} {'NonLin':<12}")
    print("-"*70)
    
    for run_key, data in analysis_results.items():
        run_num = int(run_key.split("_")[-1])
        R2_lin = data["R2_linear"]
        R2_quad = data["R2_quad"]
        delta_R2 = R2_quad - R2_lin
        nonlin = data["nonlinearity_metric"]
        
        # Flag significant non-linearity
        flag = " ⚠ NON-LINEAR" if nonlin > 0.05 and delta_R2 > 0.01 else ""
        
        print(f"{run_num:<6} {R2_lin:<12.6f} {R2_quad:<12.6f} {delta_R2:<12.6f} {nonlin:<12.6f}{flag}")
    
    print("-"*70)
    
    # Identify runs with significant non-linearity
    nonlin_runs = [
        (k, v) for k, v in analysis_results.items() 
        if v["nonlinearity_metric"] > 0.05 and (v["R2_quad"] - v["R2_linear"]) > 0.01
    ]
    
    if nonlin_runs:
        print(f"\n⚠ Found {len(nonlin_runs)} run(s) with SIGNIFICANT NON-LINEARITY:")
        for run_key, data in nonlin_runs:
            run_num = int(run_key.split("_")[-1])
            print(f"  - Run {run_num}: Non-linearity={data['nonlinearity_metric']:.4f}, "
                  f"R²_improvement={data['quadratic_improvement']:.6f}")
    else:
        print("\n✓ All runs show linear temperature behavior (good for EA optimization)")
    
    return analysis_results


def compare_tc_designs(individual1, individual2, labels=("Design 1", "Design 2")):
    """Compare TC behavior of two designs side-by-side.
    
    Parameters:
    -----------
    individual1, individual2 : np.ndarray
        Design parameters for both designs
    labels : tuple
        Labels for the designs
    """
    circuit = BanpaBGR()
    circuit.montecarlo_sims = 5
    
    print("\n" + "="*70)
    print(f"COMPARING {labels[0]} vs {labels[1]}")
    print("="*70)
    
    designs = [individual1, individual2]
    all_results = {}
    
    for design, label in zip(designs, labels):
        print(f"\nSimulating {label}...")
        sim_results = circuit.ngspice_simulate_individual_montecarlo(design)
        
        temp_sweep = sim_results['dc_sweep_vref_vs_temp']['results_dict']['temp-sweep']
        Vref_temp = sim_results['dc_sweep_vref_vs_temp']['results_dict']['v(vref)']
        
        analysis = circuit.analyze_tc_nonlinearity(temp_sweep, Vref_temp)
        all_results[label] = analysis
        
        # Summary stats
        nonlin_values = [v["nonlinearity_metric"] for v in analysis.values()]
        R2_improvements = [v["R2_quad"] - v["R2_linear"] for v in analysis.values()]
        
        print(f"\n{label} Summary:")
        print(f"  Avg Non-linearity:     {np.mean(nonlin_values):.6f}")
        print(f"  Max Non-linearity:     {np.max(nonlin_values):.6f}")
        print(f"  Avg R² improvement:    {np.mean(R2_improvements):.6f}")
        print(f"  Max R² improvement:    {np.max(R2_improvements):.6f}")
    
    return all_results

def test_banpa_BGR_initialization():
    """Test BanpaBGR initialization with default and custom parameters."""
    circuit = BanpaBGR()
    assert circuit.Vref_obj == 0.5
    assert circuit.Vcc_max == 1.2
    assert circuit.Tmin == -25.0
    assert circuit.Tmax == 125.0
    assert circuit.num_genes == 10  # R1(1) + R3(1) + pMOS(3) + nMOS(3) + constant_N(1)

    circuit_custom = BanpaBGR(Vref=0.6, Vcc_max=1.4, Tmin=-40.0, Tmax=150.0)
    assert circuit_custom.Vref_obj == 0.6
    assert circuit_custom.Vcc_max == 1.4
    assert circuit_custom.Tmin == -40.0
    assert circuit_custom.Tmax == 150.0


def test_banpa_BGR_set_specifications():
    """Test set_specifications validates inputs correctly."""
    circuit = BanpaBGR()

    circuit.set_specifications(0.6, 1.2)
    assert circuit.Vref_obj == 0.6
    assert circuit.Vcc_max == 1.2

    with pytest.raises(ValueError):
        circuit.set_specifications(-0.5, 1.0)

    with pytest.raises(ValueError):
        circuit.set_specifications(1.5, 1.0)


def test_banpa_BGR_truncate_population_genes():
    """Test truncate_population_genes clips and rounds correctly."""
    circuit = BanpaBGR()
    population = np.array([
        [200, 200, 500, 5, 50, 0.15, 10, 50.78, 1, 2],
        [200, 200, 400, 2, 80, 0.15, 5, 80.45, 1, 2]
    ])

    truncated = circuit.truncate_population_genes(population)

    assert truncated.shape == population.shape
    assert np.all(truncated[:, :-1] >= circuit.gene_ranges[:-1, 0])
    assert np.all(truncated[:, :-1] <= circuit.gene_ranges[:-1, 1])
    assert np.allclose(truncated[0, :-1], np.round(truncated[0, :-1], 3))

def test_banpa_BGR_load_individual():
    """Test load_individual correctly assigns gene values to components."""
    circuit = BanpaBGR()
    genes = np.array([
        10.0,  # R12 L
        30.0,  # R3 L
        40.0,  # R4 L
        0.2,     # pMOS L
        10.0,    # pMOS W
        8,       # pMOS m
        0.15,    # nMOS L
        20.0,    # nMOS W
        1,       # pnMOS m
        50.0,    # constant_N
    ])

    circuit.load_individual(genes)

    assert circuit.R12.parameters['L']['value'] == 10.0
    assert circuit.R3.parameters['L']['value'] == 30.0
    assert circuit.R4.parameters['L']['value'] == 40.0
    assert circuit.source_pMOS.parameters['L']['value'] == 0.2
    assert circuit.source_pMOS.parameters['W']['value'] == 10.0
    assert circuit.source_pMOS.parameters['m']['value'] == 8
    assert circuit.diode_nMOS.parameters['L']['value'] == 0.15
    assert circuit.diode_nMOS.parameters['W']['value'] == 20.0
    assert circuit.diode_nMOS.parameters['m']['value'] == 1
    assert circuit.constant_N.parameters['value']['value'] == 50

def test_banpa_BGR_calculate_circuit_area_return_type_and_value():
    """Test calculate_circuit_area returns correct type and computes area properly."""
    circuit = BanpaBGR()
    genes = np.array([
        10.0, 20.0, 30.0, 0.2, 20.0, 10, 0.15, 50.0, 10, 10,
    ])

    area = circuit.calculate_circuit_area(genes)

    assert isinstance(area, (float, np.floating))
    assert area > 0
    assert np.isfinite(area)

def test_banpa_BGR_calculate_circuit_area_components_contribution():
    """Test that calculate_circuit_area correctly computes individual component areas."""
    circuit = BanpaBGR()
    genes = np.array([1.63466809e+06, 5.43880075e+06, 1.70000000e+03, 5.43500000e+00,  6.07240000e+01,
    4.04360000e+01, 4.96100000e+00, 2.57450000e+01, 6.40070000e+01, 5.04000000e+02])

    circuit.load_individual(genes)

    R12_area = circuit.R12.square_min_width * circuit.R12.parameters['L']['value']
    R3_area = circuit.R3.square_min_width * circuit.R3.parameters['L']['value']
    R4_area = circuit.R4.square_min_width * circuit.R4.parameters['L']['value']

    pMOS_area = (circuit.source_pMOS.parameters['L']['value'] *
                 circuit.source_pMOS.parameters['W']['value'] *
                 circuit.source_pMOS.parameters['m']['value']) * 3
    nMOS_area = (circuit.diode_nMOS.parameters['L']['value'] *
                 circuit.diode_nMOS.parameters['W']['value'] *
                 circuit.diode_nMOS.parameters['m']['value']) * (1 + int(circuit.constant_N.parameters['value']['value']))

    expected_total = R12_area * 2 + R3_area + R4_area + pMOS_area + nMOS_area
    actual_total = circuit.calculate_circuit_area(genes)

    assert np.isclose(actual_total, expected_total)

def test_banpa_BGR_simulate_individual():
    circuit = BanpaBGR()
    monte = 27
    genes = np.array([1.63466809e+06, 5.43880075e+06, 1.70000000e+03, 5.43500000e+00,  6.07240000e+01,
    4.04360000e+01, 4.96100000e+00, 2.57450000e+01, 6.40070000e+01, 5.04000000e+02])
    sim_results = circuit.ngspice_simulate_individual_montecarlo(genes)

    pass

def test_banpa_BGR_calculate_circuit_specs_for_individual_from_sim_results():
    circuit = BanpaBGR()
    monte = 27
    genes = np.array([1.63466809e+06, 5.43880075e+06, 1.70000000e+03, 5.43500000e+00,  6.07240000e+01,
    4.04360000e+01, 4.96100000e+00, 2.57450000e+01, 6.40070000e+01, 5.04000000e+02])
    sim_results = circuit.ngspice_simulate_individual_montecarlo(genes)
    Vref_avg, TC_avg, TC_std, Icc_avg, Vcc_min, LR = circuit.calculate_circuit_specs_for_individual_from_sim_results(sim_results)

    print(f"Vref_avg: {Vref_avg} V")
    print(f"TC_avg: {TC_avg} V/°C")
    print(f"TC_std: {TC_std} V/°C")
    print(f"Icc_avg: {Icc_avg} A")
    print(f"Vcc_min: {Vcc_min} V")
    print(f"LR: {LR} %")

    assert isinstance(Vref_avg, float)
    assert isinstance(TC_avg, float)
    assert isinstance(TC_std, float)
    assert isinstance(Icc_avg, float)
    assert isinstance(Vcc_min, float)

def test_banpa_BGR_calculate_fitness():
    circuit = BanpaBGR()
    circuit.montecarlo_sims = 2
    population = circuit.generate_population(3)
    fitness_values = circuit.calculate_fitness(population)

    print(f"Fitness values: {fitness_values}")

    assert fitness_values.shape == (population.shape[0],)
    assert np.all(fitness_values >= 0)

def test_show_individual_peformance():
    circuit = BanpaBGR()
    circuit.Vcc_max = 2
    #genes = np.array([200, 10, 50, 2, 10, 8, 2, 10, 1, 12])
    #genes = np.array([207.12,  99.51, 189.74,   4.6,   15.22,  14,     3.62,   1,     4,   117  ])
    #genes = np.array([206.65, 246.31, 247.92,   4.8,   33.23,   5.0,     1.89,   1.13,   2.0,   55.0])
    #genes = np.array([319.43, 261.41, 403.81, 5.11, 40.61, 3, 2.74, 1, 3, 17])
    #genes = np.array([326.22, 273.18, 421.07, 6, 50, 4, 2.44, 1, 3, 20])
    #genes = np.array([326.26, 273.31, 413.22, 5.66, 49.25, 4.0, 2.44, 1.0, 3.0, 20.0])
    genes = np.array([421.49, 301.05, 540.37, 4.09, 43.47, 5.0, 2.73, 1.22, 3.0, 18.0])
    circuit.montecarlo_sims = 15
    circuit.Tmin = -40
    circuit.Tmax = 80
    circuit.corner_and_mismatch_MOS = "tt_mismatch"
    circuit.corner_and_mismatch_RES = "typ_mismatch"

    circuit.show_individual_peformance(genes)

def test_print_individual_specs():
    circuit = BanpaBGR()
    circuit.Vcc_max = 2
    genes = np.array([200, 10, 50, 2, 10, 8, 2, 10, 1, 12])
    #genes = np.array([202.03, 11.78, 78.15, 3.65, 11.93, 11.0, 2.36, 13.43, 6.0, 10.0])
    circuit.montecarlo_sims = 15

    circuit.print_individual_specs(genes)

def test_banpa_calculate_TC_montecarlo():
    circuit = BanpaBGR()

    simulation_data = {
            'dc_sweep_vref_vs_vcc': {
                'analysis': f"dc Vcc 0.2 {1.2} 0.05",
                'results_dict': {'v(v-sweep)': [], 'v(vref)': [], 'i(vcc)': []}
            },

            'dc_sweep_vref_vs_temp': {
                'analysis': f"dc temp {0} {10} 5",
                'results_dict': {'temp-sweep': [[0 , 1, 2, 3, 4, 5, 6, -5, 8, 9, 75],
                                                [0 , 1, 2, 3, 4, 5, 6, -5, 8, 9, 75]],
                                 'v(vref)':    [[0 , 1, 2, 3, 4, 50, 6, 7, 8, 9, 0],
                                                [0 , 1, 2, 3, 4, 5, 6, 7, 8, 9, 36]]}
            }
        }

    TC = circuit.calculate_TC_montecarlo(simulation_data)
    circuit.montecarlo_sims = 2

    expected_value_1 = ((50 - 0)*1e6)/(circuit.Vref_obj * (75 - (-5)))
    expected_value_2 = ((36 - 0)*1e6)/(circuit.Vref_obj * (75 - (-5)))

    assert TC.shape[0] == 2
    assert TC[0] == expected_value_1
    assert TC[1] == expected_value_2

def test_banpa_vref_calculation():
    Vcc = [0.2, 1.0, 1.1, 1.2]
    Vref = [[1, 2, 3, 4],
            [5, 6, 7, 8],
            [9, 10, 11, 12]]

    N = 3
    # Obtain Vref avg
    Vref_nom = np.array([np.interp(1.0, Vcc, Vref[i]) for i in range(N)])

    assert Vref_nom.shape[0] == 3
    assert Vref_nom[0] == 2
    assert Vref_nom[1] == 6
    assert Vref_nom[2] == 10

    N = 3
    # Obtain Vref avg
    Vref_nom = np.array([np.interp(1.1, Vcc, Vref[i]) for i in range(N)])

    assert Vref_nom.shape[0] == 3
    assert Vref_nom[0] == 3
    assert Vref_nom[1] == 7
    assert Vref_nom[2] == 11

def test_banpa_BGR_build_netlist_from_population():
    """Test netlist generation from population with multiple individuals."""
    circuit = BanpaBGR(montecarlo=27)
    
    population = np.array([
        [100, 100, 175, 0.2, 10, 8, 0.15, 20, 1, 50],
        [200, 150, 200, 0.25, 15, 10, 0.18, 25, 2, 100]
    ])
    
    netlist = circuit.build_netlist_from_population(population)
    
    assert isinstance(netlist, str)
    assert len(netlist) > 0
    assert ".lib" in netlist
    assert ".end" in netlist
    assert "Vcc VDD GND" in netlist

def test_banpa_BGR_calculate_specs_from_population():
    """Test netlist generation from population with multiple individuals."""
    circuit = BanpaBGR(montecarlo=2)
    
    # Create a small population
    population = np.array([
        [200, 10, 50, 2, 10, 8, 2, 10, 1, 12],
        [200, 150, 200, 0.25, 15, 10, 0.18, 25, 2, 100]
    ])
    
    pop_size = 2

    sim_results = circuit.ngspice_simulate_population_montecarlo(population)

    specs = circuit.calculate_circuit_specs_for_population_from_sim_results(sim_results, population)

    Vref_avg_pop, TC_avg_pop, TC_std_pop, Icc_avg_pop, Vcc_min_wc_pop, LR_pop, area_pop = specs

    fitness = circuit.fitness_function(Vref_avg_pop, TC_avg_pop, TC_std_pop, Icc_avg_pop, Vcc_min_wc_pop, LR_pop, area_pop)
    
    # Verify output shapes match population size
    assert Vref_avg_pop.shape[0] == pop_size
    assert TC_avg_pop.shape[0] == pop_size
    assert TC_std_pop.shape[0] == pop_size
    assert Icc_avg_pop.shape[0] == pop_size
    assert Vcc_min_wc_pop.shape[0] == pop_size
    assert LR_pop.shape[0] == pop_size
    assert area_pop.shape[0] == pop_size
    
    # Verify output types
    assert isinstance(Vref_avg_pop, np.ndarray)
    assert isinstance(TC_avg_pop, np.ndarray)
    assert isinstance(TC_std_pop, np.ndarray)
    assert isinstance(Icc_avg_pop, np.ndarray)
    assert isinstance(Vcc_min_wc_pop, np.ndarray)
    assert isinstance(LR_pop, np.ndarray)
    assert isinstance(area_pop, np.ndarray)
    
    # Verify reasonable value ranges
    assert np.all(Vref_avg_pop > 0) and np.all(Vref_avg_pop < 10)
    assert np.all(Icc_avg_pop > 0)
    assert np.all(area_pop > 0)
    assert np.all(np.isfinite(Vcc_min_wc_pop))
    assert np.all(np.isfinite(LR_pop))

    circuit.show_individual_peformance(population[0])
    circuit.show_individual_peformance(population[1])

def test_banpa_BGR_ngspice_simulate_population_montecarlo():
    """Test ngspice_simulate_population_montecarlo with mocked SPICE interface."""
    circuit = BanpaBGR(montecarlo=2)
    
    # Create a small population
    population = np.array([
        [100, 100, 175, 0.2, 10, 8, 0.15, 20, 1, 50],
        [200, 150, 200, 0.25, 15, 10, 0.18, 25, 2, 100]
    ])
    
    # Execute the test - note: this tests the individual method, not population
    # For population simulation, we need to test the build_netlist_from_population approach
    sim_results = circuit.ngspice_simulate_population_montecarlo(population)
    
    # Verify results structure
    assert 'dc_sweep_vref_vs_vcc' in sim_results
    assert 'dc_sweep_vref_vs_temp' in sim_results
    assert 'v(v-sweep)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'v(vref_0)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'v(vref_1)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'temp-sweep' in sim_results['dc_sweep_vref_vs_temp']['results_dict']
    assert 'v(vref_0)' in sim_results['dc_sweep_vref_vs_temp']['results_dict']
    assert 'v(vref_1)' in sim_results['dc_sweep_vref_vs_temp']['results_dict']

def test_banpa_BGR_ngspice_simulate_population_montecarlo_individual():
    """Test ngspice_simulate_population_montecarlo with mocked SPICE interface."""
    circuit = BanpaBGR(montecarlo=2)
    circuit.Vcc_max = 2
    
    # Create a small population
    population = np.array([[421.49, 301.05, 540.37, 4.09, 43.47, 5.0, 2.73, 1.22, 3.0, 18.0]])
    circuit.montecarlo_sims = 15
    circuit.Tmin = -40
    circuit.Tmax = 80
    
    # Execute the test - note: this tests the individual method, not population
    # For population simulation, we need to test the build_netlist_from_population approach
    sim_results = circuit.ngspice_simulate_population_montecarlo(population)
    
    # Verify results structure
    assert 'dc_sweep_vref_vs_vcc' in sim_results
    assert 'dc_sweep_vref_vs_temp' in sim_results
    assert 'v(v-sweep)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'v(vref_0)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'temp-sweep' in sim_results['dc_sweep_vref_vs_temp']['results_dict']
    assert 'v(vref_0)' in sim_results['dc_sweep_vref_vs_temp']['results_dict']

    circuit.show_individual_peformance(population[0])

def test_banpa_BGR_ngspice_simulate_population_montecarlo_stress():
    """Test ngspice_simulate_population_montecarlo with mocked SPICE interface."""
    circuit = BanpaBGR(montecarlo=10)
    
    # Create a small population
    population = np.array([
        [100, 100, 175, 0.2, 10, 8, 0.15, 20, 1, 50],
        [200, 150, 200, 0.25, 15, 10, 0.18, 25, 2, 100],
        [100, 100, 175, 0.2, 10, 8, 0.15, 20, 1, 50],
        [200, 150, 200, 0.25, 15, 10, 0.18, 25, 2, 100],
        [100, 100, 175, 0.2, 10, 8, 0.15, 20, 1, 50]
    ])
    
    # Execute the test - note: this tests the individual method, not population
    # For population simulation, we need to test the build_netlist_from_population approach
    sim_results, Vref_wc_pop, TC_avg_pop, TC_std_pop, Icc_avg_pop, Vcc_min_wc_pop, LR_pop, area_pop = circuit.ngspice_simulate_population_montecarlo(population)
    fitness_values = circuit.fitness_function(Vref_wc_pop, TC_avg_pop, TC_std_pop, Icc_avg_pop, Vcc_min_wc_pop, LR_pop, area_pop)
    
    # Verify results structure
    assert 'dc_sweep_vref_vs_vcc' in sim_results
    assert 'dc_sweep_vref_vs_temp' in sim_results
    assert 'v(v-sweep)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'v(vref_0)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'v(vref_1)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'v(vref_2)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'v(vref_3)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'v(vref_4)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'i(vcc_0)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'i(vcc_1)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'i(vcc_2)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'i(vcc_3)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'i(vcc_4)' in sim_results['dc_sweep_vref_vs_vcc']['results_dict']
    assert 'temp-sweep' in sim_results['dc_sweep_vref_vs_temp']['results_dict']
    assert f'v(vref_0)' in sim_results['dc_sweep_vref_vs_temp']['results_dict']

    vref_err_percent = 100 * np.abs(Vref_wc_pop - circuit.Vref_obj) / np.maximum(np.abs(circuit.Vref_obj), 1e-12)
    valid_indices = np.where((vref_err_percent < 50) & (LR_pop < 50))[0]
    for i in range(len(valid_indices)):
        assert f'v(vref_{i})' in sim_results['dc_sweep_vref_vs_temp']['results_dict']


# ============================================================================
# TC NON-LINEARITY TESTS
# ============================================================================

def test_tc_nonlinearity_detection():
    """Test that TC non-linearity detection works correctly."""
    circuit = BanpaBGR(montecarlo=2)
    
    # Create synthetic test data: linear case
    T = np.linspace(-25, 125, 30)
    V_linear = np.array([
        0.5 + 0.001 * (T + 25),
        0.5 + 0.001 * (T + 25) * 0.98
    ])
    
    # Analyze linear data
    analysis = circuit.analyze_tc_nonlinearity(T, V_linear)
    
    # Check that linear case has low quadratic improvement
    for run_key, data in analysis.items():
        assert data["R2_linear"] > 0.95  # Good fit
        assert (data["R2_quad"] - data["R2_linear"]) < 0.02  # Minimal improvement
        assert data["nonlinearity_metric"] < 0.05  # Low non-linearity


def test_tc_nonlinearity_quadratic():
    """Test that TC detection correctly identifies quadratic behavior."""
    circuit = BanpaBGR(montecarlo=2)
    
    # Create synthetic test data: quadratic case
    T = np.linspace(-25, 125, 30)
    V_quad = np.array([
        0.5 + 0.001 * (T + 25) + 0.00001 * (T + 25)**2,
        0.5 + 0.001 * (T + 25) + 0.00001 * (T + 25)**2
    ])
    
    # Analyze quadratic data
    analysis = circuit.analyze_tc_nonlinearity(T, V_quad)
    
    # Check that quadratic case shows improvement
    for run_key, data in analysis.items():
        # Quadratic should fit better than linear
        assert data["R2_quad"] >= data["R2_linear"]


def test_tc_analysis_methods_exist():
    """Test that TC analysis methods exist and are callable."""
    circuit = BanpaBGR()
    
    # Check methods exist
    assert hasattr(circuit, 'analyze_tc_nonlinearity')
    assert callable(getattr(circuit, 'analyze_tc_nonlinearity'))
    
    assert hasattr(circuit, 'plot_tc_analysis')
    assert callable(getattr(circuit, 'plot_tc_analysis'))


def test_analyze_design_tc():
    """Test TC analysis on a design."""
    circuit = BanpaBGR(montecarlo=2)
    individual = np.array([200, 10, 50, 2, 10, 8, 2, 10, 1, 12])
    
    # Run simulation
    sim_results = circuit.ngspice_simulate_individual_montecarlo(individual)
    
    # Extract data
    temp_sweep = sim_results['dc_sweep_vref_vs_temp']['results_dict']['temp-sweep']
    Vref_temp = sim_results['dc_sweep_vref_vs_temp']['results_dict']['v(vref)']
    
    # Analyze
    analysis = circuit.analyze_tc_nonlinearity(temp_sweep, Vref_temp)
    
    # Verify analysis results structure
    assert len(analysis) == circuit.montecarlo_sims
    
    for run_key, data in analysis.items():
        assert 'R2_linear' in data
        assert 'R2_quad' in data
        assert 'nonlinearity_metric' in data
        assert 'quadratic_improvement' in data
        assert 'rmse_linear' in data
        assert 'rmse_quad' in data
        assert isinstance(data['R2_linear'], float)
        assert isinstance(data['R2_quad'], float)
        assert isinstance(data['nonlinearity_metric'], float)


def test_compare_tc_designs():
    """Test comparing TC behavior of two designs."""
    design1 = np.array([200, 10, 50, 2, 10, 8, 2, 10, 1, 12])
    design2 = np.array([150, 15, 60, 2, 12, 8, 2, 12, 1, 12])
    
    # Compare designs - should not raise
    results = compare_tc_designs(design1, design2, labels=("Test Design 1", "Test Design 2"))
    
    # Verify results
    assert len(results) == 2
    assert "Test Design 1" in results
    assert "Test Design 2" in results


def test_plot_tc_analysis():
    """Test TC analysis plotting function."""
    circuit = BanpaBGR(montecarlo=2)
    individual = np.array([200, 10, 50, 2, 10, 8, 2, 10, 1, 12])
    
    # Run simulation
    sim_results = circuit.ngspice_simulate_individual_montecarlo(individual)
    
    # Extract data
    temp_sweep = sim_results['dc_sweep_vref_vs_temp']['results_dict']['temp-sweep']
    Vref_temp = sim_results['dc_sweep_vref_vs_temp']['results_dict']['v(vref)']
    
    # Analyze
    analysis = circuit.analyze_tc_nonlinearity(temp_sweep, Vref_temp)
    
    # Close any existing plots to avoid resource warnings
    plt.close('all')
    
    # Plot - should not raise
    circuit.plot_tc_analysis(analysis, title_prefix="Test Design")
    
    # Clean up
    plt.close('all')


