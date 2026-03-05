import argparse
import ast
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path



def parse_fitness_values(value):
    """
    Robust parser for Fitness Values column.
    Handles:
    - string "[...]" lists
    - actual lists
    - single floats
    - NaN / empty cells
    """

    # Case 1: missing / NaN
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return []

    # Case 2: already a list
    if isinstance(value, list):
        return [float(v) for v in value]

    # Case 3: single float (bad CSV but recoverable)
    if isinstance(value, (int, float)):
        return [float(value)]

    # Case 4: string representation of list
    if isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
            if isinstance(parsed, list):
                return [float(v) for v in parsed]
            else:
                return [float(parsed)]
        except Exception as e:
            raise ValueError(f"Could not parse Fitness Values string: {value}") from e

    raise TypeError(f"Unsupported type for Fitness Values: {type(value)}")


def main(csv_path, out_path):
    csv_path = Path(csv_path)
    out_path = Path(out_path)

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    # Read CSV
    df = pd.read_csv(csv_path)

    if "Fitness Values" not in df.columns:
        raise ValueError("Column 'Fitness Values' not found in CSV")

    plt.figure(figsize=(10, 6))

    # Plot each run
    for idx, row in df.iterrows():
        fitness_values = parse_fitness_values(row["Fitness Values"])
        generations = range(len(fitness_values))

        label = f"Seed {row.get('seed', idx)}"
        plt.plot(generations, fitness_values, alpha=0.8, label=label)

    plt.xlabel("Generation")
    plt.ylabel("Fitness Value")
    plt.title("Fitness Evolution per Run")
    plt.grid(True, linestyle="--", alpha=0.5)

    # Only show legend if number of runs is reasonable
    if len(df) <= 10:
        plt.legend()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()

    print(f"Fitness plot saved to: {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Plot Fitness Values from evolutionary algorithm CSV"
    )
    parser.add_argument(
        "--csv_path",
        default = "/home/julian/dev/genic/EA_results/results_Banpa_Bandgap_Reference.csv",
        help="Path to input CSV file"
    )
    parser.add_argument(
        "--out_path",
        default="fitness_plot.png",
        help="Path where the output image will be saved (e.g., plot.png)"
    )

    args = parser.parse_args()
    main(args.csv_path, args.out_path)
