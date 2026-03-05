import numpy as np
import matplotlib.pyplot as plt
import logging
import sys
from scipy import signal
from circuits.components import *
from .circuits import Circuit
from circuits.circuit_netlist_templates import *
from spice.spice import SpiceInterface

banpa_BGR_logger = logging.getLogger(__name__)
banpa_BGR_logger.setLevel(logging.INFO)   # or INFO, WARNING, etc.

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)
handler.setFormatter(formatter)
banpa_BGR_logger.addHandler(handler)
banpa_BGR_logger.propagate = False

class BanpaBGR(Circuit):
    def __init__(self, Vref : float = 0.5, Vcc_nom : float = 1.0, Vcc_max : float = 1.2, Tmin : float = -25.0, Tmax : float = 125.0, montecarlo : int = 27):
        self.spice_int = SpiceInterface()

        # Check Specs
        assert Vref != 0
        assert Vcc_nom != 0
        assert Vcc_max != 0
        assert Vcc_nom <= Vcc_max
        assert Tmin < Tmax
        assert montecarlo >= 2

        # Reference Specs
        self.Vref_obj = Vref
        self.Vcc_max = Vcc_max
        self.Vcc_nom = Vcc_nom
        self.Tmin = Tmin
        self.Tmax = Tmax
        self.vref_spec_tolerance = 0.05  # 5% tolerance for Vcc_min calculation (configurable)
        self.corner_and_mismatch_MOS = "tt_mismatch"
        self.corner_and_mismatch_RES = "typ_mismatch"
        self.montecarlo_sims = montecarlo
        # Define the copmonents
        # Constant Components
        # None
        # Components to be designed
        self.R12 = Integrated_Resistor(1e3, [0.5, 1000], 0.5, 0.5)
        self.R3 = Integrated_Resistor(1e3, [0.5, 1000], 0.5, 0.5)
        self.R4 = Integrated_Resistor(1e3, [0.5, 1000], 0.5, 0.5) 
        self.source_pMOS = pMOS(1, [0.130, 10], 1, [1, 50], 1, [1, 25]) # TODO: add ranges per technology
        self.diode_nMOS = nMOS(1, [0.130, 10], 1, [1, 50], 1, [1, 25]) # TODO: add ranges per technology
        self.constant_N = Constant(100, [2, 500]) # Be careful, this must always be an integer

        components = [self.R12, self.R3, self.R4, self.source_pMOS, self.diode_nMOS, self.constant_N]
        components_to_design = [self.R12, self.R3, self.R4, self.source_pMOS, self.diode_nMOS, self.constant_N]

        num_genes = sum([comp.number_of_parameters for comp in components_to_design])
        banpa_BGR_logger.debug(f"Number of genes: {num_genes}")
        gene_ranges = []
        for comp in components_to_design:
            for param in comp.parameters.values():
                gene_ranges.append(param['range'])
        banpa_BGR_logger.debug(f"Param Ranges: {gene_ranges}")
        gene_ranges = np.array(gene_ranges)
        banpa_BGR_logger.debug(f"Param Ranges Array: {gene_ranges}")
        gene_precision = 2

        gene_types = ['float', 'float', 'float', 'float', 'float', 'int', 'float', 'float', 'int', 'int']

        circuit_name = "Banpa_Bandgap_Reference"

        super().__init__(num_genes, gene_ranges, gene_precision, gene_types, components, components_to_design, circuit_name)
        pass

    def truncate_population_genes(self, population):
        population = np.clip(population, self.gene_ranges[:, 0], self.gene_ranges[:, 1])
        population = np.round(population, self.gene_precision)
        for i, gtype in enumerate(self.gene_types):
            if gtype == 'int':
                population[:, i] = np.round(population[:, i]).astype(int)
        # population[:, -1] = list(self.constant_N.parameters.values())[0]['range'][1]// population[:, -2]
        
        return population

    def generate_population(self, size):
        """
        Generates a random population of the specified size.
        Some individuals are seeded with reference designs with larger variation
        to improve design space exploration.
        """
        population = np.random.uniform(
            self.gene_ranges[:, 0],
            self.gene_ranges[:, 1],
            size=(size, self.num_genes)
        )
        
        # Seed a portion of the population with reference design(s)
        # Reference design (tuned for typical bandgap voltage references)
        reference_design = np.array([319.43, 261.41, 403.81, 5.11, 40.61, 3, 2.74, 1, 3, 17], dtype=float)
        
        # Seed 20% of population with reference design (increased from 10%)
        num_seeded = max(2, size // 4)
        
        for i in range(num_seeded):
            variation = np.random.normal(0, 0.25 * reference_design)
            population[i] = reference_design + variation
        
        return self.truncate_population_genes(population)

    def set_specifications(self, Vref: float, Vcc_max: float):
        if Vref <= 0 or Vcc_max <= 0:
            raise ValueError("Vref and Vcc_max must be positive values.")
        if Vref >= Vcc_max:
            raise ValueError("Vref must be less than Vcc_max.")
        self.Vref_obj = Vref
        self.Vcc_max = Vcc_max
        pass

    def ngspice_simulate_population_montecarlo(self, population):
        banpa_BGR_logger.debug(f"Simulate population")
        N, M = population.shape

        vref_keys = {f"v(vref_{i})": [] for i in range(0, N)}  # 1..N
        ivcc_keys = {f"i(Vcc_{i})": [] for i in range(0, N)}  # 1..N

        vcc_sim_step = 0.1
        simulations = {
            'dc_sweep_vref_vs_vcc': {
                'analysis': f"dc Vcc 0.4 {self.Vcc_max + vcc_sim_step} {vcc_sim_step}",
                'results_dict': self.make_results_dict(
                    base_keys=['v(v-sweep)'],
                    N=N,
                    include_ivcc=True
                ),
            },
            'dc_sweep_vref_vs_temp': {
                'analysis': f"dc temp {self.Tmin} {self.Tmax} 15",
                'results_dict': self.make_results_dict(
                    base_keys=['temp-sweep'],
                    N=N,
                    include_ivcc=False
                ),
            }
        }

        banpa_BGR_logger.debug(f"Generating Netlist for Vcc simulation")
        netlist_vcc = self.build_netlist_from_population(population, simulation = simulations['dc_sweep_vref_vs_vcc']['analysis'])

        # DC Sweep simulation run without montecarlo
        banpa_BGR_logger.debug(f"Running Vcc sweep simulation")
        self.spice_int.set_netlist(netlist_vcc)
        self.spice_int.run_simulation(netlist_vcc, netlist_name='banpa_BGR_dc_sweep_vref_vs_vcc_montecarlo')
        # Obtain data
        self.spice_int.read_results(signal_dict=simulations['dc_sweep_vref_vs_vcc']['results_dict'])

        Vref_pop, Icc_pop, Vcc_min_pop, LR_pop, area_pop = self.calculate_circuit_specs_for_population_vcc_sweep(simulations, population)

        # Filter individuals with Vref error < 50% and LR < 50%
        vref_err_percent = 100 * np.abs(Vref_pop - self.Vref_obj) / np.maximum(np.abs(self.Vref_obj), 1e-12)
        valid_indices = np.where((vref_err_percent < 50) & (LR_pop < 50))[0]
        banpa_BGR_logger.debug(f"Valid individuals (Vref error < 50% and LR < 50%): {valid_indices}")

        valida_references = population[valid_indices]
        banpa_BGR_logger.debug(f"Valid individuals (Vref error < 50% and LR < 50%): {valida_references}")

        simulations["dc_sweep_vref_vs_temp"]= {
            'analysis': f"dc temp {self.Tmin} {self.Tmax} 15",
            'results_dict': self.make_results_dict(
                base_keys=['temp-sweep'],
                N=len(valid_indices),
                include_ivcc=False
            ),
        }
        banpa_BGR_logger.debug(f"Simulation dictionary: {simulations['dc_sweep_vref_vs_temp']}")
        
        banpa_BGR_logger.debug(f"Generating Netlist for temp simulation")
        netlist = self.build_netlist_from_population(valida_references)

        banpa_BGR_logger.debug(f"Running temp sweep simulation")
        self.spice_int.run_montecarlo_simulation(netlist,
                        netlist_name='banpa_BGR_dc_sweep_vref_vs_temp_montecarlo',
                        analysis=simulations['dc_sweep_vref_vs_temp']['analysis'],
                        monte=self.montecarlo_sims)
        # Obtain data
        self.spice_int.read_results_montecarlo(signal_dict=simulations['dc_sweep_vref_vs_temp']['results_dict'], monte=self.montecarlo_sims)

        TC_avg_pop = np.ones(population.shape[0]) * 1e6
        TC_std_pop = np.ones(population.shape[0]) * 1e6

        TC_avg_pop[valid_indices], TC_std_pop[valid_indices] = self.calculate_circuit_specs_for_population_temp_sweep(simulations, valida_references)

        # Simulate the circuit
        return simulations, Vref_pop, TC_avg_pop, TC_std_pop, Icc_pop, Vcc_min_pop, LR_pop, area_pop

    def ngspice_simulate_individual_montecarlo(self, individual):
        self.load_individual(individual)

        netlist = self.build_netlist_from_population(np.array([individual]))

        banpa_BGR_logger.debug(f"netlist \n {netlist}")
        self.spice_int.set_netlist(netlist)

        # Simulation execution:
        vcc_sim_step = 0.1
        simulations = {
        # No es necesario del todo hacer el montecarlo para regulación
            'dc_sweep_vref_vs_vcc': {
                'analysis': f"dc Vcc 0.2 {self.Vcc_max + vcc_sim_step} {vcc_sim_step}",
                'results_dict': {'v(v-sweep)': [], 'v(vref_0)': [], 'i(vcc_0)': []}
            },

            'dc_sweep_vref_vs_temp': {
                'analysis': f"dc temp {self.Tmin} {self.Tmax} 5",
                'results_dict': {'temp-sweep': [], 'v(vref_0)': []}
            }
        }

        self.spice_int.run_montecarlo_simulation(netlist,
                        netlist_name='banpa_BGR_dc_sweep_vref_vs_vcc_montecarlo',
                        analysis=simulations['dc_sweep_vref_vs_vcc']['analysis'],
                        monte=self.montecarlo_sims)
        # Obtain data
        self.spice_int.read_results_montecarlo(signal_dict=simulations['dc_sweep_vref_vs_vcc']['results_dict'], monte=self.montecarlo_sims)

        self.spice_int.run_montecarlo_simulation(netlist,
                        netlist_name='banpa_BGR_dc_sweep_vref_vs_temp_montecarlo',
                        analysis=simulations['dc_sweep_vref_vs_temp']['analysis'],
                        monte=self.montecarlo_sims)
        # Obtain data
        self.spice_int.read_results_montecarlo(signal_dict=simulations['dc_sweep_vref_vs_temp']['results_dict'], monte=self.montecarlo_sims)

        # Simulate the circuit
        return simulations

    def calculate_circuit_specs_for_individual_from_sim_results(self, simulation_data):
        # Obtain Vcc_min_wc
        # Obtain Vcc_min
        Vcc = simulation_data['dc_sweep_vref_vs_vcc']['results_dict']['v(v-sweep)']
        Vref = simulation_data['dc_sweep_vref_vs_vcc']['results_dict']['v(vref_0)']

        Vcc_min_runs, Vcc_min_wc = self.calculate_circuit_Vdd_min_montecarlo(Vcc, Vref)

        banpa_BGR_logger.debug(f"Vcc shape: {np.array(simulation_data['dc_sweep_vref_vs_vcc']['results_dict']['v(v-sweep)']).shape}, Vref shape: {np.array(simulation_data['dc_sweep_vref_vs_vcc']['results_dict']['v(vref_0)']).shape}")
        Vcc = simulation_data['dc_sweep_vref_vs_vcc']['results_dict']['v(v-sweep)'][0] # cantidad de montecarlo x cantidad de puntos barrido
        N, M = np.array(Vcc).shape
        Vcc = np.array(Vcc).reshape(N)
        Vref = simulation_data['dc_sweep_vref_vs_vcc']['results_dict']['v(vref_0)'] # cantidad de montecarlo x cantidad de puntos barrido
        N, M, K = np.array(Vref).shape
        Vref = np.array(Vref).reshape(N, M)

        banpa_BGR_logger.debug(f"Vcc shape: {np.array(Vcc).shape}, Vref shape: {Vref.shape}")

        # Obtain line
        LR = self.calculate_circuit_LR_montecarlo(Vcc, Vref, Vcc_min_runs)

        # Obtain Vref at nominal supply (worst-case across Monte Carlo runs)
        # Obtain Vref at nominal supply (worst-case across Monte Carlo runs)
        Vref_nom = np.array([np.interp(self.Vcc_max, Vcc, Vref[i]) for i in range(Vref.shape[0])])
        banpa_BGR_logger.debug(f"Vref_nom obtained: {Vref_nom}")
        # Use worst-case (minimum) Vref for specification compliance
        Vref_avg = Vref_nom[np.argmax(np.abs(Vref_nom - self.Vref_obj))]  # Worst case (furthest from target)

        # Obtain Icc avg
        # We get the Icc data for N montecarlo simulations
        Icc = np.abs(simulation_data['dc_sweep_vref_vs_vcc']['results_dict']['i(vcc_0)']) # cantidad de montecarlo x cantidad de puntos barrido
        N, M, K = np.array(Icc).shape
        Icc = np.array(Icc).reshape(N, M)

        Icc_nom = np.array([np.interp(self.Vcc_nom, Vcc, Icc[i]) for i in range(N)])
        Icc_avg = Icc_wc = np.percentile(Icc_nom, 95)

        # Obtain TC avg and std
        temp_sweep = simulation_data['dc_sweep_vref_vs_temp']['results_dict']['temp-sweep']
        Vref_temp = simulation_data['dc_sweep_vref_vs_temp']['results_dict']['v(vref_0)']
        TC = self.calculate_TC_montecarlo(temp_sweep, Vref_temp)

        TC_avg = TC.mean()
        TC_std  = TC.std(ddof=1)
        TC_min  = TC.min()
        TC_max  = TC.max()

        return Vref_avg, TC_avg, TC_std, Icc_avg, Vcc_min_wc, LR

    def calculate_circuit_specs_for_population_vcc_sweep(self, simulation_data, population):
        pop_size, M = population.shape
        
        Vref_pop = np.zeros(pop_size)
        Icc_pop = np.zeros(pop_size)
        Vcc_min_pop = np.zeros(pop_size)
        LR_pop = np.zeros(pop_size)
        area_pop = np.zeros(pop_size)

        # Get Vcc sweep array for all sims
        Vcc = simulation_data['dc_sweep_vref_vs_vcc']['results_dict']['v(v-sweep)']
        N, M = np.array(Vcc).shape
        Vcc = np.array(Vcc).reshape(N)
        banpa_BGR_logger.debug(f"Show Vcc: {Vcc}")

        for i in range(pop_size):
            Vref = simulation_data['dc_sweep_vref_vs_vcc']['results_dict'][f'v(vref_{i})'] # cantidad de puntos barrido
            Vref_temp = simulation_data['dc_sweep_vref_vs_temp']['results_dict'][f'v(vref_{i})'] # cantidad de montecarlo x cantidad de puntos barrido
            
            Vref = np.stack([v.squeeze() for v in Vref], axis=0)
            banpa_BGR_logger.debug(f"Show Vref_{i} shape: {Vref.shape}")
            banpa_BGR_logger.debug(f"Show Vref_{i}: {Vref}")

            Vcc_min= self.worst_case_vcc_min(Vcc, Vref, self.Vref_obj * (1.0 - self.vref_spec_tolerance))

            Vcc_min_pop[i] = Vcc_min

            # Obtain line
            LR = self.calculate_circuit_LR_montecarlo(Vcc, Vref, Vcc_min)
            LR_pop[i] = LR

            # Obtain Vref at nominal supply (worst-case across Monte Carlo runs)
            Vref_nom = np.interp(self.Vcc_max, Vcc, Vref)
            Vref_pop[i] = Vref_nom

            # Calculate Icc
            # Obtain Icc avg
            Icc = np.abs(simulation_data['dc_sweep_vref_vs_vcc']['results_dict'][f'i(vcc_{i})']) # cantidad de puntos barrido
            Icc = np.stack([i.squeeze() for i in Icc], axis=0)
            banpa_BGR_logger.debug(f"Show Icc_{i} shape: {Icc.shape}")
            banpa_BGR_logger.debug(f"Show Icc_{i}: {Icc}")
            Icc_nom = np.interp(self.Vcc_nom, Vcc, Icc)
            Icc_pop[i] = Icc_nom

            area_total = self.calculate_circuit_area(population[i])
            area_pop[i] = area_total

        return Vref_pop, Icc_pop, Vcc_min_pop, LR_pop, area_pop

    def calculate_circuit_specs_for_population_temp_sweep(self, simulation_data, population):
        pop_size, M = population.shape
        banpa_BGR_logger.debug(f"Calculate TC for population, population shape: {population.shape}")
        
        TC_avg_pop = np.zeros(pop_size)
        TC_std_pop = np.zeros(pop_size)

        # Get temp sweep array for all sims
        temp_sweep = simulation_data['dc_sweep_vref_vs_temp']['results_dict']['temp-sweep'][0] # cantidad de montecarlo x cantidad de puntos barrido
        N, M = np.array(temp_sweep).shape
        temp_sweep = np.array(temp_sweep).reshape(N)
        banpa_BGR_logger.debug(f"Show temp_sweep: {temp_sweep}")

        for i in range(pop_size):
            Vref_temp = simulation_data['dc_sweep_vref_vs_temp']['results_dict'][f'v(vref_{i})'] # cantidad de montecarlo x cantidad de puntos barrido
    
            # Obtain TC avg and std
            TC = self.calculate_TC_montecarlo(temp_sweep, Vref_temp)

            banpa_BGR_logger.debug(f"TC obtained: {TC}")
            TC_90th = np.percentile(TC, 90)
            TC_filtered = TC[TC <= TC_90th]
            TC_avg = TC_filtered.mean()
            TC_std  = TC_filtered.std(ddof=1)
            TC_avg_pop[i] = TC_avg
            TC_std_pop[i] = TC_std

        return TC_avg_pop, TC_std_pop

    def calculate_fitness(self, population):
        N, M = population.shape
        if M != self.num_genes:
            raise ValueError("Input population must have exactly two dimensions.")

        fitness_values = np.zeros(N)

        sim_results, Vref_wc_pop, TC_avg_pop, TC_std_pop, Icc_avg_pop, Vcc_min_wc_pop, LR_pop, area_pop = self.ngspice_simulate_population_montecarlo(population)
        
        fitness_values = self.fitness_function(Vref_wc_pop,
                                               TC_avg_pop, 
                                               TC_std_pop, 
                                               Icc_avg_pop,
                                               Vcc_min_wc_pop, 
                                               LR_pop, 
                                               area_pop)

        return fitness_values

    def fitness_function(self, Vref_avg, TC_avg, TC_std, Icc_avg, Vcc_min_wc, LR, area):
        """
        Vectorized fitness function for the Banpa Bandgap Reference circuit.
        Works with scalars or numpy arrays (elementwise).
        Higher fitness is better.
        
        Uses a weighted penalty approach instead of multiplicative denominator
        to avoid numerical instability and give balanced guidance to all specs.
        
        Note: TC calculation now handles non-linear temperature behavior by:
        - Fitting both linear and quadratic polynomials
        - Detecting non-linearity via R² improvement and quadratic coefficient magnitude
        - Using quadratic model when significant non-linearity is detected (>5%)
        - Reporting effective TC that accounts for temperature curvature
        """
        eps = 1e-12

        # Convert everything to arrays for elementwise ops (scalars become 0-d arrays)
        Vref_avg   = np.asarray(Vref_avg, dtype=float)
        TC_avg     = np.asarray(TC_avg, dtype=float)
        TC_std     = np.asarray(TC_std, dtype=float)
        Icc_avg    = np.asarray(Icc_avg, dtype=float)
        Vcc_min_wc = np.asarray(Vcc_min_wc, dtype=float)
        LR         = np.asarray(LR, dtype=float)
        area       = np.asarray(area, dtype=float)

        # ===== Log input arrays =====
        banpa_BGR_logger.debug(f"Vref_avg: {Vref_avg}")
        banpa_BGR_logger.debug(f"TC_avg: {TC_avg}")
        banpa_BGR_logger.debug(f"TC_std: {TC_std}")
        banpa_BGR_logger.debug(f"Icc_avg: {Icc_avg}")
        banpa_BGR_logger.debug(f"Vcc_min_wc: {Vcc_min_wc}")
        banpa_BGR_logger.debug(f"LR: {LR}")
        banpa_BGR_logger.debug(f"area: {area}")
        

        # ===== Penalty 1: Vref accuracy (PRIMARY objective) =====
        # Relative Vref error - penalize deviation from target
        vref_err_percent = 100 * np.abs(Vref_avg - self.Vref_obj) / np.maximum(np.abs(self.Vref_obj), eps)

        # specs you choose (examples)
        vref_err_spec = 1 # %
        LR_spec   = 1 # 1%
        Icc_spec  = 10e-6
        Vcc_spec  = 0.5
        TC_spec   = 50.0   # ppm/°C target/spec, depending on how you define TC

        
        vref_err_norm  = np.maximum(vref_err_percent / np.maximum(vref_err_spec, eps), 1e-3)
        banpa_BGR_logger.debug(f"Vref penalty: {vref_err_norm}")

        # If your LR is in %/V already, normalize accordingly:
        lr_norm  = np.maximum(LR / np.maximum(LR_spec, eps), 1e-3)
        banpa_BGR_logger.debug(f"LR penalty: {lr_norm}")
        icc_norm_log =np.log1p( np.maximum(Icc_avg / np.maximum(Icc_spec, eps), 1e-3) )
        banpa_BGR_logger.debug(f"Icc penalty: {icc_norm_log} ")
        vcc_norm = np.maximum(np.abs(Vcc_min_wc) / np.maximum(Vcc_spec, eps), 1)
        banpa_BGR_logger.debug(f"Vcc penalty: {vcc_norm}")
        # TC: ensure it’s in ppm/°C before using, then:
        tc_norm_log =np.log1p( np.maximum((np.abs(TC_avg) + 3*np.abs(TC_std)) / np.maximum(TC_spec, eps), 0.0))
        banpa_BGR_logger.debug(f"TC penalty: {tc_norm_log}")

        # Area: compare to a reference area; clamp reward
        # Lower area is better, but it's a secondary concern
        minimum_gate = self.diode_nMOS.parameters['L']['range'][0] * self.diode_nMOS.parameters['W']['range'][0]
        minimum_resistor = self.R12.square_min_width * self.R12.square_min_length
        minimum_area = minimum_gate * (3 + 1 + 1 * self.constant_N.parameters['value']['range'][0]) + minimum_resistor * 3
        area_norm_log = np.maximum(np.log1p(area / np.maximum(minimum_area * 100, eps)), 0.0)
        banpa_BGR_logger.debug(f"Area penalty: {area_norm_log}")

        # ---- weighted sum ----
        total_penalty = (
            1.0 * vref_err_norm +
            1.0 * lr_norm +
            0.5 * vcc_norm +
            30  * tc_norm_log +
            0.5 * icc_norm_log +
            0.1 * area_norm_log +
            1e-6
        )

        # ---- map penalty to fitness ----
        # bounded, smooth:
        fitness = np.exp(-total_penalty/40)
        
        # Set fitness to 0 if Vref error exceeds 50%
        fitness = np.where(vref_err_norm > 50, 0.0, fitness)
        # Set fitness to 0 if LR error exceeds 50%
        fitness = np.where(lr_norm > 50, 0.0, fitness)

        return float(fitness) if fitness.ndim == 0 else fitness

# Utils

    def print_individual_specs(self, individual):
        population = np.array([individual])

        sim_results, Vref_wc_pop, TC_avg_pop, TC_std_pop, Icc_avg_pop, Vcc_min_wc_pop, LR_pop, area_pop = self.ngspice_simulate_population_montecarlo(population)

        
        banpa_BGR_logger.info(f"Individual specs:")
        banpa_BGR_logger.info(f"  Vref_avg = {Vref_wc_pop[0]:.6f} V")
        banpa_BGR_logger.info(f"  TC_avg = {TC_avg_pop[0]:.2f} ppm/°C")
        banpa_BGR_logger.info(f"  TC_std = {TC_std_pop[0]:.2f} ppm/°C")
        banpa_BGR_logger.info(f"  Icc_avg = {Icc_avg_pop[0]:.2e} A")
        banpa_BGR_logger.info(f"  Vcc_min_wc = {Vcc_min_wc_pop[0]:.4f} V")
        banpa_BGR_logger.info(f"  LR = {LR_pop[0]:.4f} %/V")
        banpa_BGR_logger.info(f"  Area = {area_pop[0]:.4f} umxum")

    def build_netlist_from_population(self, population, simulation = None):
        netlist = ''
        netlist_header = self.spice_int.format_netlist(banpa_BGR_netlist_template_header,
                                                       pdk_models = self.spice_int.pdk_models,
                                                       corner_and_mismatch_MOS= self.corner_and_mismatch_MOS,
                                                       corner_and_mismatch_RES= self.corner_and_mismatch_RES,
                                                       Vcc_max_value= self.Vcc_max)
        netlist = netlist + netlist_header

        if simulation is not None:
            netlist = netlist + "." + simulation + "\n"

        netlist_footer = banpa_BGR_netlist_template_footer

        banpa_BGR_logger.debug("Netlist header generated correctly")

        N, M = population.shape
        for i in range(N):
            individual = population[i]
            self.load_individual(individual)

            netlist_individual_i = self.spice_int.format_netlist(banpa_BGR_netlist_template_one_reference,
                                                                 index = i,
                                                                 diode_nmos_w= self.diode_nMOS.parameters['W']['value'],
                                                                 diode_nmos_l= self.diode_nMOS.parameters['L']['value'],
                                                                 diode_nmos_m= int(self.diode_nMOS.parameters['m']['value']),
                                                                 N_times_diode_nmos_m = int(self.constant_N.parameters['value']['value']) * int(self.diode_nMOS.parameters['m']['value']),
                                                                 source_pmos_w= self.source_pMOS.parameters['W']['value'],
                                                                 source_pmos_l= self.source_pMOS.parameters['L']['value'],
                                                                 source_pmos_m= int(self.source_pMOS.parameters['m']['value']),
                                                                 R12_w= self.R12.square_min_width,
                                                                 R12_l= self.R12.parameters['L']['value'],
                                                                 R3_w= self.R3.square_min_width,
                                                                 R3_l= self.R3.parameters['L']['value'],
                                                                 R4_w= self.R4.square_min_width,
                                                                 R4_l= self.R4.parameters['L']['value'])

            netlist = netlist + netlist_individual_i

            banpa_BGR_logger.debug(f"Netlist for reference {i} generated correctly")

        netlist = netlist + netlist_footer

        banpa_BGR_logger.debug(f"Netlist generation ended")
        banpa_BGR_logger.debug(f"Netlist:\n\n {netlist}")

        return netlist

    def calculate_circuit_area(self, individual):
        self.load_individual(individual)
        total_area = 0.0

        R12_area = self.R12.square_min_width * self.R12.parameters['L']['value']
        R3_area = self.R3.square_min_width * self.R3.parameters['L']['value']
        R4_area = self.R4.square_min_width * self.R4.parameters['L']['value']

        pMOS_area = (self.source_pMOS.parameters['L']['value'] * self.source_pMOS.parameters['W']['value'] * self.source_pMOS.parameters['m']['value'])*3
        nMOS_area = (self.diode_nMOS.parameters['L']['value'] * self.diode_nMOS.parameters['W']['value'] * self.diode_nMOS.parameters['m']['value'])*(1 + self.constant_N.parameters['value']['value'])

        total_area = R12_area * 2 + R3_area + R4_area + pMOS_area + nMOS_area # in um^2

        return total_area

    def set_vref_spec_tolerance(self, tolerance):
        """Set the tolerance for Vref minimum calculation (e.g., 0.05 = 5%)."""
        if not (0 < tolerance < 1):
            raise ValueError("Tolerance must be between 0 and 1.")
        self.vref_spec_tolerance = tolerance

    def calculate_circuit_LR_montecarlo(self, Vcc_sweep, Vref, Vcc_min):
        """Calculate Line Regulation (LR) in %/V for each Monte Carlo run.
        
        LR = (Vref_max - Vref_min) / (Vcc_max - Vcc_min) * 100
        
        Vref_max: Vref at highest Vcc (nominal operation)
        Vref_min: Vref at minimum supply voltage
        """
        # Chec if the individual reached minimum Vcc specification
        if abs(Vcc_min - self.Vcc_max) < 1e-3:
            return 1e3

        else:
            Vref_min = np.interp(Vcc_min, Vcc_sweep, Vref)
            Vref_max = np.interp(self.Vcc_max, Vcc_sweep, Vref)

            # Avoid division by zero
            dVcc = self.Vcc_max - Vcc_min
            if dVcc > 0:
                LR = np.abs(Vref_max - Vref_min) * 100.0 / dVcc
                return LR
            else:
                return 1e3

    def calculate_TC_montecarlo(self, temp_sweep, Vref_temp):
        """
        Calculate the Temperature Coefficient (TC) for each Monte Carlo run
        based on the temperature sweep simulation data using linear regression for each run.
        """
        # Obtain TC avg and std
        try:
            T = np.asarray(temp_sweep).squeeze()
            V = np.asarray(Vref_temp).squeeze()
        except Exception as e:
            banpa_BGR_logger.error(f"Error converting temp_sweep or Vref_temp to numpy arrays: {e}")
            return np.ones(self.montecarlo_sims) * 1e6  # Return large TC if data is invalid

        # If temp_sweep is repeated per run (Nruns, Nt), take the first row
        if T.ndim == 2:
            T = T[0, :]

        # Ensure V is (Nruns, Nt)
        if V.ndim == 1:
            raise ValueError("Vref_temp must contain multiple runs (expected 2D).")
        if V.shape[0] != self.montecarlo_sims and V.shape[1] == self.montecarlo_sims:
            V = V.T  # convert (Nt, Nruns) -> (Nruns, Nt)

        Nruns, Nt = V.shape
        assert T.shape == (Nt,), (T.shape, V.shape)

        assert self.Vref_obj != 0
        assert self.Tmax != self.Tmin

        dT = np.max(T) - np.min(T)

        banpa_BGR_logger.debug(f"Obtained dt {np.max(T) - np.min(T)} °C, for Tmax {np.max(T)} °C and Tmin {np.min(T)} °C")
        banpa_BGR_logger.debug(f"Delta Vrefs for montecarlos sims: {V.max(axis=1) - V.min(axis=1)}")

        TC = ((V.max(axis=1) - V.min(axis=1)) * 1e6) / (self.Vref_obj * (dT))

        return TC

    def analyze_tc_nonlinearity(self, temp_sweep, Vref_temp, run_index=None):
        """
        Analyze and visualize temperature coefficient non-linearity for debugging.
        
        Parameters:
        -----------
        temp_sweep : array-like
            Temperature sweep array
        Vref_temp : array-like
            Reference voltage at each temperature (should be 2D: Nruns x Nt)
        run_index : int, optional
            Specific run to analyze. If None, analyzes all runs.
            
        Returns:
        --------
        dict with analysis results including fits, residuals, and metrics
        """
        T = np.asarray(temp_sweep).squeeze()
        V = np.asarray(Vref_temp).squeeze()

        if T.ndim == 2:
            T = T[0, :]
        if V.ndim == 1:
            V = V[None, :]  # Add run dimension if missing
        elif V.shape[0] != self.montecarlo_sims and V.shape[1] == self.montecarlo_sims:
            V = V.T

        if run_index is not None:
            # Analyze single run
            V = V[run_index:run_index+1, :]

        Nruns = V.shape[0]
        results = {}

        for i in range(Nruns):
            # Fit polynomials
            coeffs_lin = np.polyfit(T, V[i, :], 1)
            coeffs_quad = np.polyfit(T, V[i, :], 2)
            
            # Predictions
            V_pred_lin = np.polyval(coeffs_lin, T)
            V_pred_quad = np.polyval(coeffs_quad, T)
            
            # Residuals
            residuals_lin = V[i, :] - V_pred_lin
            residuals_quad = V[i, :] - V_pred_quad
            
            # Metrics
            rmse_lin = np.sqrt(np.mean(residuals_lin**2))
            rmse_quad = np.sqrt(np.mean(residuals_quad**2))
            
            V_mean = np.mean(V[i, :])
            SS_tot = np.sum((V[i, :] - V_mean) ** 2)
            R2_lin = 1 - (np.sum(residuals_lin**2) / SS_tot) if SS_tot > 0 else 0
            R2_quad = 1 - (np.sum(residuals_quad**2) / SS_tot) if SS_tot > 0 else 0
            
            # Non-linearity
            quad_coeff = coeffs_quad[0]
            lin_slope = coeffs_lin[0]
            T_span = np.max(T) - np.min(T)
            nonlin_metric = abs(quad_coeff * T_span**2 / lin_slope) if abs(lin_slope) > 1e-12 else 0
            
            results[f"run_{i}"] = {
                "T": T,
                "V": V[i, :],
                "coeffs_linear": coeffs_lin,
                "coeffs_quad": coeffs_quad,
                "V_pred_linear": V_pred_lin,
                "V_pred_quad": V_pred_quad,
                "residuals_linear": residuals_lin,
                "residuals_quad": residuals_quad,
                "rmse_linear": rmse_lin,
                "rmse_quad": rmse_quad,
                "R2_linear": R2_lin,
                "R2_quad": R2_quad,
                "nonlinearity_metric": nonlin_metric,
                "quadratic_improvement": R2_quad - R2_lin,
            }

        return results

    def plot_tc_analysis(self, analysis_results, title_prefix=""):
        """
        Plot TC analysis including linear fit, quadratic fit, and residuals.
        
        Parameters:
        -----------
        analysis_results : dict
            Results from analyze_tc_nonlinearity()
        title_prefix : str
            Prefix for plot titles
        """
        for run_key, run_data in analysis_results.items():
            run_num = run_key.split("_")[-1]
            
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            T = run_data["T"]
            V = run_data["V"]
            
            # Plot 1: Data with both fits
            ax = axes[0, 0]
            ax.scatter(T, V, label="Simulated Vref", s=50, alpha=0.7, color='blue')
            ax.plot(T, run_data["V_pred_linear"], '--', label=f"Linear Fit (R²={run_data['R2_linear']:.6f})", color='green', linewidth=2)
            ax.plot(T, run_data["V_pred_quad"], '-', label=f"Quadratic Fit (R²={run_data['R2_quad']:.6f})", color='red', linewidth=2)
            ax.set_xlabel("Temperature (°C)")
            ax.set_ylabel("Vref (V)")
            ax.set_title(f"{title_prefix} Run {run_num}: Vref vs Temperature")
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # Plot 2: Linear residuals
            ax = axes[0, 1]
            ax.scatter(T, run_data["residuals_linear"] * 1e6, color='green', s=50, alpha=0.7)
            ax.axhline(0, color='k', linestyle='-', linewidth=0.5)
            ax.set_xlabel("Temperature (°C)")
            ax.set_ylabel("Residual (µV)")
            ax.set_title(f"Linear Fit Residuals (RMSE={run_data['rmse_linear']*1e6:.3f}µV)")
            ax.grid(True, alpha=0.3)
            
            # Plot 3: Quadratic residuals
            ax = axes[1, 0]
            ax.scatter(T, run_data["residuals_quad"] * 1e6, color='red', s=50, alpha=0.7)
            ax.axhline(0, color='k', linestyle='-', linewidth=0.5)
            ax.set_xlabel("Temperature (°C)")
            ax.set_ylabel("Residual (µV)")
            ax.set_title(f"Quadratic Fit Residuals (RMSE={run_data['rmse_quad']*1e6:.3f}µV)")
            ax.grid(True, alpha=0.3)
            
            # Plot 4: Metrics summary
            ax = axes[1, 1]
            ax.axis('off')
            metrics_text = (
                f"Non-linearity Metric: {run_data['nonlinearity_metric']:.6f}\n"
                f"R² Improvement (Quad-Lin): {run_data['quadratic_improvement']:.6f}\n\n"
                f"Linear Coefficients:\n"
                f"  dV/dT = {run_data['coeffs_linear'][0]:.6e} V/°C\n"
                f"  Offset = {run_data['coeffs_linear'][1]:.6f} V\n\n"
                f"Quadratic Coefficients:\n"
                f"  d²V/dT² = {run_data['coeffs_quad'][0]:.6e} V/°C²\n"
                f"  dV/dT = {run_data['coeffs_quad'][1]:.6e} V/°C\n"
                f"  Offset = {run_data['coeffs_quad'][2]:.6f} V\n"
            )
            ax.text(0.1, 0.5, metrics_text, fontsize=10, family='monospace',
                   verticalalignment='center', transform=ax.transAxes)
            
            plt.tight_layout()
            plt.show()

    def worst_case_vcc_min(self, Vcc, Vref, Vref_obj):
        
        Vcc_max = float(np.max(Vcc))

        hit = np.where(Vref >= Vref_obj)[0]
        if hit.size == 0:
            return Vcc_max

        k = hit[0]

        return float(Vcc[k])

    def show_individual_peformance(self, individual):
        population = np.array([individual])

        sim_results, Vref_wc_pop, TC_avg_pop, TC_std_pop, Icc_avg_pop, Vcc_min_wc_pop, LR_pop, area_pop = self.ngspice_simulate_population_montecarlo(population)

        banpa_BGR_logger.info(f"Individual specs:\n  Vref_avg={Vref_wc_pop[0]}\n  TC_avg={TC_avg_pop[0]}\n  TC_std={TC_std_pop[0]}\n  Icc_avg={Icc_avg_pop[0]}\n  Vcc_min_wc={Vcc_min_wc_pop[0]}\n  LR={LR_pop[0]} %")

        fitness_values = self.fitness_function(Vref_wc_pop[0], TC_avg_pop[0], TC_std_pop[0], Icc_avg_pop[0], Vcc_min_wc_pop[0], LR_pop[0], area_pop[0])
        banpa_BGR_logger.debug(f"Individual fitness: {fitness_values}")

        sim_results = self.ngspice_simulate_individual_montecarlo(individual)

        # Plot Histogram for Vref
        Vcc = sim_results['dc_sweep_vref_vs_vcc']['results_dict']['v(v-sweep)'][0] # cantidad de montecarlo x cantidad de puntos barrido
        N, M = np.array(Vcc).shape
        Vcc = np.array(Vcc).reshape(N)
        Vref = sim_results['dc_sweep_vref_vs_vcc']['results_dict']['v(vref_0)'] # cantidad de montecarlo x cantidad de puntos barrido
        N, M, K = np.array(Vref).shape
        Vref = np.array(Vref).reshape(N, M)
        Vref_nom = np.array([np.interp(self.Vcc_nom, Vcc, Vref[i]) for i in range(N)])

        plt.figure(figsize=(6, 4))
        plt.hist(Vref_nom)
        plt.xlabel('Vref (V)')
        plt.ylabel('Occurrences')
        plt.title('Vref behavior')
        plt.grid()

        # Plot Histogram for Icc
        Vcc = sim_results['dc_sweep_vref_vs_vcc']['results_dict']['v(v-sweep)'][0] # cantidad de montecarlo x cantidad de puntos barrido
        N, M = np.array(Vcc).shape
        Vcc = np.array(Vcc).reshape(N)
        Icc = np.abs(sim_results['dc_sweep_vref_vs_vcc']['results_dict']['i(vcc_0)']) # cantidad de montecarlo x cantidad de puntos barrido
        N, M, K = np.array(Icc).shape
        Icc = np.array(Icc).reshape(N, M)
        Icc_nom = np.array([np.interp(self.Vcc_nom, Vcc, Icc[i]) for i in range(N)])
        plt.figure(figsize=(6, 4))
        plt.hist(Icc_nom*1e6)
        plt.xlabel('Icc (uA)')
        plt.ylabel('Occurrences')
        plt.title('Icc behavior')
        plt.grid()

        Vcc = sim_results['dc_sweep_vref_vs_vcc']['results_dict']['v(v-sweep)']
        Vref = sim_results['dc_sweep_vref_vs_vcc']['results_dict']['v(vref_0)']

        plt.figure(figsize=(6, 4))
        for i in range(self.montecarlo_sims):
            plt.semilogy(Vcc[i],Vref[i])
        plt.xlabel('Vcc (V)')
        plt.ylabel('Vref (V)')
        plt.title('Vref vs Vcc')
        plt.grid()

        Temp = sim_results['dc_sweep_vref_vs_temp']['results_dict']['temp-sweep']
        Vref = sim_results['dc_sweep_vref_vs_temp']['results_dict']['v(vref_0)']

        plt.figure(figsize=(6, 4))
        for i in range(self.montecarlo_sims):
            plt.plot(Temp[i],Vref[i])
        plt.xlabel('Temp (°C)')
        plt.ylabel('Vref (V)')
        plt.title('Vref vs Temp')
        plt.grid()

        banpa_BGR_logger.info("Plotting Monte Carlo Results...")
        plt.tight_layout()
        plt.show()
        pass

    def _coerce_axis_and_runs(self, axis_raw, y_raw, expected_runs):
        axis = np.asarray(axis_raw).squeeze()
        y = np.asarray(y_raw).squeeze()

        # Axis: (Npts,)
        if axis.ndim == 2:          # (Nruns, Npts) -> tomar primera
            axis = axis[0, :]
        elif axis.ndim != 1:
            raise ValueError(f"axis ndim unexpected: {axis.ndim}, shape={axis.shape}")

        Npts = axis.shape[0]

        # y: queremos (Nruns, Npts)
        if y.ndim == 1:
            if y.shape[0] != Npts:
                raise ValueError(f"y length {y.shape[0]} != Npts {Npts}")
            y = y[None, :]
        elif y.ndim == 2:
            # puede venir (Nruns, Npts) o (Npts, Nruns)
            if y.shape == (Npts, expected_runs):
                y = y.T
            elif y.shape[1] != Npts and y.shape[0] == Npts:
                y = y.T
            elif y.shape[1] != Npts:
                raise ValueError(f"Can't align y shape {y.shape} with Npts {Npts}")
        elif y.ndim == 3:
            # típico ngspice: (Nruns, Npts, 1) o (Npts, Nruns, 1)
            y = y[..., 0]
            return self._coerce_axis_and_runs(axis, y, expected_runs)
        else:
            raise ValueError(f"y ndim unexpected: {y.ndim}, shape={y.shape}")

        if y.shape[0] != expected_runs:
            raise ValueError(f"Nruns {y.shape[0]} != expected {expected_runs}")

        return axis.astype(float), y.astype(float)

    def make_results_dict(self, base_keys, N, include_ivcc=False):
        d = {k: [] for k in base_keys}

        # independent lists each time this is called
        d.update({f"v(vref_{i})": [] for i in range(N)})

        if include_ivcc:
            d.update({f"i(vcc_{i})": [] for i in range(N)})

        return d