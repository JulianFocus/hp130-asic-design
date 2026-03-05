import numpy as np
import matplotlib.pyplot as plt
import logging
import sys
from scipy import signal
from circuits.components import *

circuit_logger = logging.getLogger(__name__)
circuit_logger.setLevel(logging.INFO)   # or INFO, WARNING, etc.

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)
handler.setFormatter(formatter)

class Circuit:
    def __init__(self, num_genes, gene_ranges, gene_precision, gene_types, components, components_to_design, circuit_name):
        self.num_genes = num_genes
        self.gene_ranges = gene_ranges
        self.gene_precision = gene_precision
        self.gene_types = gene_types
        self.seed = 42
        self.components = components
        self.components_to_design = components_to_design
        self.circuit_name = circuit_name

    def set_specifications(self, *args, **kwargs):
        pass

    def set_seed(self, seed):
        self.seed = seed
        np.random.seed(self.seed)

    def get_seed(self):
        return self.seed

    def get_num_genes(self):
        return self.num_genes

    def set_num_genes(self, num_genes):
        self.num_genes = num_genes

    def get_gene_ranges(self):
        return self.gene_ranges

    def set_gene_ranges(self, gene_ranges):
        self.gene_ranges = gene_ranges

    def get_gene_precision(self):
        return self.gene_precision

    def set_gene_precision(self, gene_precision):
        self.gene_precision = gene_precision

    def calculate_fitness(self, population):
        pass

    def load_individual(self, individual):
        """
        Sets the parameters of the components to be designed based on the individual's genes.
        """
        gene_index = 0
        for component in self.components_to_design:
            for param_name in component.parameters.keys():
                circuit_logger.debug(f"Setting {component.get_name()} parameter '{param_name}' to value {individual[gene_index]}")
                component.parameters[param_name]['value'] = individual[gene_index]
                gene_index += 1
        pass

    def generate_population(self, size):
        """
        Generates a random population of the specified size.
        """
        population = np.random.uniform(
            self.gene_ranges[:, 0],
            self.gene_ranges[:, 1],
            size=(size, self.num_genes)
        )
        return self.truncate_population_genes(population)

    def truncate_population_genes(self, population):
        population = np.clip(population, self.gene_ranges[:, 0], self.gene_ranges[:, 1])
        population = np.round(population, self.gene_precision)
        for i, gtype in enumerate(self.gene_types):
            if gtype == 'int':
                population[:, i] = np.round(population[:, i]).astype(int)
        population[:, -1] = list(self.constant_N.parameters.values())[0]['range'][1] - (list(self.constant_N.parameters.values())[0]['range'][1] % population[:, -2])
        
        return population

    def print_individual_specs(self, individual):
        print("Individual genes:", individual)

    def show_individual_peformance(self, individual):
        pass

class F6Circuit(Circuit):
    def __init__(self):
        num_genes = 2
        gene_ranges = np.array([[-100, 100], [-100, 100]])
        gene_precision = 4
        circuit_name = "F6 Function"
        gene_types = ["float"]
        super().__init__(num_genes, gene_ranges, gene_precision, components=[], components_to_design=[], circuit_name=circuit_name, gene_types=gene_types)

    def calculate_fitness(self, population):
        """
        Computes the F6 fitness function for a 2D population.
        """
        N, M = population.shape
        if M != self.num_genes:
            raise ValueError("Input population must have exactly two dimensions.")

        x = population[:, 0]
        y = population[:, 1]

        fitness_values = 0.5 - (np.sin(np.sqrt(x**2 + y**2))**2 - 0.5) / (1 + 0.001 * (x**2 + y**2))**2
        return fitness_values

class ElipticFilter3rdOrder(Circuit):
    def __init__(self, Rs: float = 1.0, RL : float = 1.0, wc: float = 1.0*2*np.pi, ws: float = 2.0*2*np.pi, amax_db: float = -1.0, amin_db: float = -25.0):
        # Filter Specifications
        self.wc = wc
        self.ws = ws
        self.amax_db = amax_db # passband LOWER bound (>= self.amax_db + ceil_db)
        self.amin_db = amin_db # stopband UPPER bound (<= self.amin_db + ceil_db)
        self.w_max = 100.0 * self.ws
        self.ceil_db = 20.0 * np.log10(0.5)  # ≈ -6.0206 dB

        # Define the components
        # Constant components
        self.Rs = Resistor(Rs, [0, 10])
        self.RL = Resistor(RL, [0, 10])
        # Components to be designed
        self.C1 = Capacitor(1, [0, 1])
        self.C2 = Capacitor(1, [0, 1])
        self.L1 = Inductor(1, [0, 1])
        self.C3 = Capacitor(1, [0, 1])

        components = [self.Rs, self.RL, self.C1, self.C2, self.L1, self.C3]
        components_to_design = [self.C1, self.C2, self.L1, self.C3]

        num_genes = sum([comp.number_of_parameters for comp in components_to_design])
        gene_ranges = []
        for comp in components_to_design:
            for param in comp.parameters.values():
                gene_ranges.append(param['range'])
        gene_ranges = np.array(gene_ranges)
        gene_precision = 3
        circuit_name = "3rd Order Elliptic Filter"

        super().__init__(num_genes, gene_ranges, gene_precision, components, components_to_design, circuit_name)

    def set_specifications(self, wc: float, ws: float, amax_db: float, amin_db: float, w_max: float = None, ceil_db: float = None):
        self.wc = wc
        self.ws = ws
        self.amax_db = amax_db
        self.amin_db = amin_db
        if w_max is not None:
            self.w_max = w_max
        if ceil_db is not None:
            self.ceil_db = ceil_db

    def generate_population(self, size):
        """
        Generates a random population of the specified size.
        """
        population = np.random.uniform(
            self.gene_ranges[:, 0],
            self.gene_ranges[:, 1],
            size=(size, self.num_genes)
        )
        return self.truncate_population_genes(population)

    def transfer_function(self, individual):
        self.load_individual(individual)

        # Extract component values
        Z1 = parallel(self.C2.Z(), self.L1.Z())  # C1 || L1
        ZL = parallel(self.RL.Z(), self.C3.Z())  # RL || C3
        Z_L1 = series(Z1, ZL)
        Z_in = parallel(Z_L1, self.C1.Z())
        Rs_Z = self.Rs.Z()
        Z_total = series(Rs_Z, Z_in)

        Z_div_out_num, Z_div_out_den= divider(Z1, ZL)
        H_v1_vo = to_transfer_function(Z_div_out_num, Z_div_out_den)

        Z_div_v1_num, Z_div_v1_den = divider(Rs_Z, Z_in)
        H_vs_v1 = to_transfer_function(Z_div_v1_num, Z_div_v1_den)

        H_vs_vo = multiply_transfer_functions(H_vs_v1, H_v1_vo)
        return H_vs_vo

    def area_outside_spec(
        self,
        n_points: int = 20000,
        grid: str = "log",
        eps: float = 1e-15,
        return_details: bool = True,
        individual = None
    ):
        """
        Penalty areas (integrated violation in dB over omega):

        Passband (0..self.wc):        max(0, self.amax_db - mag_db)
        Stopband (self.ws..self.w_max):    max(0, mag_db - self.amin_db)
        Global ceiling (0..self.w_max): max(0, mag_db - self.ceil_db)

        Transition band (self.wc..self.ws) only contributes via the global ceiling.
        """
        if self.wc <= 0 or self.ws <= 0 or self.ws <= self.wc:
            raise ValueError("Require self.wc>0, self.ws>0, and self.ws>self.wc.")

        if self.ceil_db is None:
            self.ceil_db = 20.0 * np.log10(0.5)  # ≈ -6.0206 dB

        if self.w_max is None:
            self.w_max = 100.0 * self.ws
        if self.w_max <= self.ws:
            raise ValueError("Require self.w_max > self.ws.")

        # Frequency grid
        if grid == "log":
            w1 = np.logspace(np.log10(self.wc * 1e-3), np.log10(self.w_max), n_points)
            w = np.unique(np.concatenate(([0.0], w1)))
        elif grid == "linear":
            w = np.linspace(0.0, self.w_max, n_points)
        else:
            raise ValueError("grid must be 'log' or 'linear'.")

        # Get system
        tf = self.transfer_function(individual)
        if isinstance(tf, (signal.TransferFunction, signal.ZerosPolesGain)):
            sys = tf
        elif isinstance(tf, (tuple, list)) and len(tf) == 2:
            num, den = tf
            sys = signal.TransferFunction(num, den)
        elif hasattr(tf, "num") and hasattr(tf, "den"):
            sys = signal.TransferFunction(tf.num, tf.den)
        else:
            raise TypeError(
                "transfer_function() must return a scipy.signal.TransferFunction (or ZPK), "
                "or a (num, den) tuple."
            )

        is_digital = getattr(sys, "dt", None) not in (None, 0)

        # Frequency response
        if is_digital:
            w_used = np.clip(w, 0, np.pi)
            _, h = signal.freqz(sys.num, sys.den, worN=w_used)
        else:
            w_used = w
            _, h = signal.freqs(sys.num, sys.den, worN=w_used)

        mag_db = 20.0 * np.log10(np.maximum(np.abs(h), eps))

        pass_mask = (w_used >= 0.0) & (w_used <= self.wc)
        stop_mask = (w_used >= self.ws) & (w_used <= self.w_max)
        all_mask  = (w_used > 0.0) & (w_used <= self.ws)

        # Violations
        viol_pass = np.zeros_like(mag_db)
        viol_pass[pass_mask] = np.maximum(0.0, (self.ceil_db + self.amax_db) - mag_db[pass_mask])

        viol_stop = np.zeros_like(mag_db)
        viol_stop[stop_mask] = np.maximum(0.0, mag_db[stop_mask] - (self.ceil_db + self.amin_db))

        viol_ceil = np.zeros_like(mag_db)
        viol_ceil[all_mask] = np.maximum(0.0, mag_db[all_mask] - self.ceil_db)

        # Areas
        area_pass = np.trapezoid(viol_pass[pass_mask], w_used[pass_mask]) if np.any(pass_mask) else 0.0
        area_stop = np.trapezoid(viol_stop[stop_mask], w_used[stop_mask]) if np.any(stop_mask) else 0.0
        area_ceil = np.trapezoid(viol_ceil[all_mask], w_used[all_mask]) if np.any(all_mask) else 0.0

        area_total = float(area_pass + area_stop + area_ceil)

        if not return_details:
            return area_total

        return {
            "area_total": area_total,
            "area_passband": float(area_pass),
            "area_stopband": float(area_stop),
            "area_ceiling_global": float(area_ceil),
            "w": w_used,
            "mag_db": mag_db,
            "viol_pass_db": viol_pass,
            "viol_stop_db": viol_stop,
            "viol_ceil_db": viol_ceil,
            "params": {
                "self.wc": self.wc, "self.ws": self.ws, "self.w_max": self.w_max,
                "self.amax_db": self.amax_db, "self.amin_db": self.amin_db,
                "self.ceil_db": float(self.ceil_db),
                "grid": grid, "n_points": n_points,
                "digital": bool(is_digital),
            }
        }

    def calculate_fitness(self, population):
        N, M = population.shape
        if M != self.num_genes:
            raise ValueError("Input population must have exactly two dimensions.")

        fitness_values = np.zeros(N)
        
        for i in range(N):
            area_total = self.area_outside_spec(
                n_points=20000,
                grid="log",
                eps=1e-15,
                return_details=False,
                individual=population[i]
            )
            fitness_values[i] = 1/(area_total + 1e-3)  # Avoid division by zero

        return fitness_values
    
    def show_individual_peformance(self, individual, n_points: int = 1000):
        details = self.area_outside_spec(
            n_points=n_points,
            grid="log",
            eps=1e-15,
            return_details=True,
            individual=individual
        )

        w = details["w"]
        mag_db = details["mag_db"]

        circuit_logger.info(f"Plotting transfer function for individual: {individual}\n")
        circuit_logger.info(f"Filter specifications: wc={self.wc}, ws={self.ws}, amax_db={self.amax_db}, amin_db={self.amin_db}, ceil_db={self.ceil_db}\n")
        circuit_logger.info(f"Area outside spec: {details['area_total']} dB*rad/s\n (Passband: {details['area_passband']}, Stopband: {details['area_stopband']}, Ceiling: {details['area_ceiling_global']})\n")

        plt.semilogx(w, mag_db, label='Magnitude (dB)')
        plt.axhline((self.ceil_db + self.amax_db), color='green', linestyle='--', label='Passband Max')
        plt.axhline((self.ceil_db + self.amin_db), color='red', linestyle='--', label='Stopband Min')
        plt.axhline(self.ceil_db, color='orange', linestyle='--', label='Global Ceiling')
        plt.axvline(self.wc, color='black', linestyle=':', label='Cutoff Frequency (wc)')
        plt.axvline(self.ws, color='purple', linestyle=':', label='Stopband Frequency (ws)')
        plt.title('Transfer Function Magnitude Response')
        plt.xlabel('Frequency (rad/s)')
        plt.ylabel('Magnitude (dB)')
        plt.xlim([min(w[w>0]), max(w)*1.2])
        plt.ylim([min(mag_db)-10, max(mag_db)+10])
        plt.grid(which='both', linestyle='--', linewidth=0.5)
        plt.legend()
        plt.show()