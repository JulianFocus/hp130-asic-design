import numpy as np
import matplotlib.pyplot as plt
import logging
import sys
from scipy import signal
from circuits.components import *
from .circuits import Circuit
from circuits.circuit_netlist_templates import eliptic_filter_6th_order_netlist_template
from spice.spice import SpiceInterface

eliptic_6th_logger = logging.getLogger(__name__)
eliptic_6th_logger.setLevel(logging.INFO)   # or INFO, WARNING, etc.

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)
handler.setFormatter(formatter)
    
class ElipticFilter6thOrder(Circuit):
    def __init__(self, Rs: float = 1.0, RL : float = 1.0, wc: float = 1.0*2*np.pi, ws: float = 3.0*2*np.pi, amax_db: float = -1.0, amin_db: float = -80.0):
        # Define template and spice interface
        self.netlist_template = eliptic_filter_6th_order_netlist_template
        self.spice_int = SpiceInterface()
        self.circuit_name = "6th Order Elliptic Filter"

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
        self.L2 = Inductor(1, [0, 1])
        self.C3 = Capacitor(1, [0, 1])
        self.L4 = Inductor(1, [0, 1])
        self.C4 = Capacitor(1, [0, 1])
        self.C5 = Capacitor(1, [0, 1])

        components = [self.Rs, self.RL, self.C1, self.C2, self.L2, self.C3, self.L4, self.C4, self.C5]
        components_to_design = [self.C1, self.C2, self.L2, self.C3, self.L4, self.C4, self.C5]

        num_genes = sum([comp.number_of_parameters for comp in components_to_design])
        gene_ranges = []
        for comp in components_to_design:
            for param in comp.parameters.values():
                gene_ranges.append(param['range'])
        gene_ranges = np.array(gene_ranges)
        gene_precision = 3

        super().__init__(num_genes, gene_ranges, gene_precision, components, components_to_design,circuit_name)

    def set_specifications(self, wc: float, ws: float, amax_db: float, amin_db: float, w_max: float = None, ceil_db: float = None):
        self.wc = wc
        self.ws = ws
        self.amax_db = amax_db
        self.amin_db = amin_db
        if w_max is not None:
            self.w_max = w_max
        if ceil_db is not None:
            self.ceil_db = ceil_db

    def ngspice_simulate_individual(self, individual):
        self.load_individual(individual)

        # Create a netlist with the individual's component values
        netlist = self.spice_int.format_netlist(
            self.netlist_template,
            Rs=self.Rs.parameters['resistance']['value'],
            RL=self.RL.parameters['resistance']['value'],
            C1=self.C1.parameters['capacitance']['value'],
            C2=self.C2.parameters['capacitance']['value'],
            L2=self.L2.parameters['inductance']['value'],
            C3=self.C3.parameters['capacitance']['value'],
            L4=self.L4.parameters['inductance']['value'],
            C4=self.C4.parameters['capacitance']['value'],
            C5=self.C5.parameters['capacitance']['value']
        )
        self.spice_int.set_netlist(netlist)

        # Run sim
        self.spice_int.run_simulation(netlist, netlist_name='eliptic_filter_6th_order_ac_simulation')

        # Obtain data
        signal_dict = {'frequency': None, 'DB(v(n3))': None}
        self.spice_int.read_results(signal_dict)

        # Simulate the circuit
        return signal_dict

    def area_outside_spec(
        self,
        signal_dict,
        return_details: bool = True,
    ):
        """
        Penalty areas (integrated violation in dB over omega):

        Passband (0..self.wc):        max(0, self.amax_db - mag_db)
        Stopband (self.ws..self.w_max):    max(0, mag_db - self.amin_db)
        Global ceiling (0..self.w_max): max(0, mag_db - self.ceil_db)

        Transition band (self.wc..self.ws) only contributes via the global ceiling.
        """
        # Load data from dict
        freq = signal_dict['frequency']
        w_used = freq * 2.0 * np.pi  # convert Hz to rad/s
        mag_db = signal_dict['DB(v(n3))']

        if self.wc <= 0 or self.ws <= 0 or self.ws <= self.wc:
            raise ValueError("Require self.wc>0, self.ws>0, and self.ws>self.wc.")

        if self.ceil_db is None:
            self.ceil_db = 20.0 * np.log10(0.5)  # ≈ -6.0206 dB

        if self.w_max is None:
            self.w_max = 100.0 * self.ws
        if self.w_max <= self.ws:
            raise ValueError("Require self.w_max > self.ws.")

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
        }
    
    def calculate_fitness(self, population):
        N, M = population.shape
        if M != self.num_genes:
            raise ValueError("Input population must have exactly two dimensions.")

        fitness_values = np.zeros(N)
        
        for i in range(N):
            sim_results = self.ngspice_simulate_individual(population[i])
            area_total = self.area_outside_spec(sim_results, return_details=False)
            fitness_values[i] = 1/(area_total + 1e-3)  # Avoid division by zero

        return fitness_values

    def show_individual_peformance(self, individual):
        sim_results = self.ngspice_simulate_individual(individual)

        freq = sim_results['frequency']
        w = freq * 2.0 * np.pi  # convert Hz to rad/s
        mag_db = sim_results['DB(v(n3))']

        details = self.area_outside_spec(sim_results, return_details=True)

        eliptic_6th_logger.info(f"Plotting transfer function for individual: {individual}\n")
        eliptic_6th_logger.info(f"Filter specifications: wc={self.wc}, ws={self.ws}, amax_db={self.amax_db}, amin_db={self.amin_db}, ceil_db={self.ceil_db}\n")
        eliptic_6th_logger.info(f"Area outside spec: {details['area_total']} dB*rad/s\n (Passband: {details['area_passband']}, Stopband: {details['area_stopband']}, Ceiling: {details['area_ceiling_global']})\n")
        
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