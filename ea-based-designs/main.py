import numpy as np
from algorithm.evolutionary_algorithm import EvolutionaryAlgorithm
from circuits.circuits import *
from circuits.eliptic_filter_6th_order import ElipticFilter6thOrder
from circuits.banpa_BGR import BanpaBGR
from evolution.evolution import *
import time
import csv
import json
from pathlib import Path


def reset_ea_run_state(EA: EvolutionaryAlgorithm):
    """
    Reset per-run state so each run is independent.
    Adjust these fields if your class uses different names.
    """
    # Common EA state that should NOT leak between runs
    EA.population = None
    EA.fitness_values = None

    # Histories (you already use getters for these)
    if hasattr(EA, "best_fitness_per_generation"):
        EA.best_fitness_per_generation = []
    if hasattr(EA, "best_individual_per_generation"):
        EA.best_individual_per_generation = []

    # If your EA stores additional histories, reset them here
    # e.g., EA.mean_fitness_per_generation = []


# ---------------------------
# EA + Circuit Configuration
# ---------------------------
EA = EvolutionaryAlgorithm()

# Select circuit
EA.circuit_inst = BanpaBGR()  # Default values
EA.circuit_inst.Tmax = 80
EA.circuit_inst.Tmin = -40
EA.circuit_inst.montecarlo_sims = 15
EA.load_circuit_parameters_into_evolution()
EA.circuit_inst.corner_and_mismatch_MOS = "tt_mismatch"
EA.circuit_inst.corner_and_mismatch_RES = "typ_mismatch"

# Configure the evolutionary algorithm
EA.number_of_generation = 300          # ✅ 200 generations
EA.population_size = 40
EA.no_improvement_limit = 250
EA.report_interval = 50
EA.set_double_elitism(False)

# Configure Evolution
EA.evolution_inst.set_parent_proportion(0.8)            # 80% parents
EA.evolution_inst.set_crossing_probability(0.90)        # 90% crossover
EA.evolution_inst.set_crossing_type('UNIFORM')          # Uniform crossover
EA.evolution_inst.set_mutation_type("BINARY_EXPONENTIAL")
EA.evolution_inst.set_mutation_probability(0.25)
EA.evolution_inst.binary_exponential_mutation_precision = 10
EA.evolution_inst.set_parent_selection_tournament_size(4)

# ---------------------------
# CSV output setup
# ---------------------------
output_dir = Path("EA_results")
output_dir.mkdir(parents=True, exist_ok=True)

csv_path = output_dir / f"results_{EA.circuit_inst.circuit_name}.csv"
write_header = not csv_path.exists()   # ✅ fix: define it

# ---------------------------
# Multi-run execution
# ---------------------------
num_runs = 5

print(f"Starting {num_runs} runs for {EA.circuit_inst.circuit_name} "
      f"({EA.number_of_generation} generations each)...")

with csv_path.open(mode="a", newline="") as f:
    writer = csv.writer(f)

    if write_header:
        writer.writerow([
            "run_idx",
            "seed",
            "Best Individual",
            "# generations",
            "Best Fitness",
            "Fitness Values",
            "Time (s)"
        ])

    for run_idx in range(1, num_runs + 1):
        # Reset state so runs are independent
        reset_ea_run_state(EA)

        # Seed per run
        seed = int(time.time()) + run_idx
        np.random.seed(seed)

        print(f"\n--- Run {run_idx}/{num_runs} | seed={seed} ---")
        start_time = time.time()
        EA.run_algorithm()
        finish_time = time.time()
        elapsed_s = finish_time - start_time

        best_fit = EA.get_best_fitness_per_generation()[-1]
        best_ind = EA.get_best_individual_per_generation()[-1]

        print(f"Finished run {run_idx} in {elapsed_s/60:.2f} minutes.")
        print("Best fitness:", best_fit)
        print("Best individual:", best_ind)

        # Serialize results
        best_individual_serialized = json.dumps(best_ind.tolist())
        fitness_values_serialized = json.dumps(EA.get_best_fitness_per_generation())

        # Sanity check (optional)
        if len(EA.get_best_fitness_per_generation()) != EA.number_of_generation:
            print("⚠ Warning: best fitness history length does not match # generations:",
                  len(EA.get_best_fitness_per_generation()), "vs", EA.number_of_generation)

        # Append row to CSV
        writer.writerow([
            run_idx,
            seed,
            best_individual_serialized,
            EA.number_of_generation,
            best_fit,
            fitness_values_serialized,
            elapsed_s
        ])

print(f"\n✅ All runs saved to: {csv_path}")
