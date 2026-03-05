import numpy as np
from enum import Enum


class Crossover_Selection_Type(Enum):
    ELITISM = 'elitism'
    ROULETTE_WHEEL = 'roulette_wheel'
    TOURNAMENT = 'tournament'

class Crossing_Type(Enum):
    MEAN = 'mean'
    UNIFORM = 'uniform'
    RANDOM_BETWEEN_PARENTS = 'random_between_parents'

class Mutation_Type(Enum):
    NORMAL = 'normal'
    BINARY_EXPONENTIAL = 'binary_exponential'

class Evolution:

    def __init__(self):
        self.parent_proportion = 0.5
        self.parent_selection_type = Crossover_Selection_Type.TOURNAMENT
        self.parent_selection_wheel_replace = False
        self.parent_selection_tournament_size = 2
        self.crossing_type = Crossing_Type.MEAN
        self.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
        self.seed = None
        self.crossing_probability = 0.7
        self.mutation_probability = 0.05
        self.binary_exponential_mutation_range = None
        self.binary_exponential_mutation_precision = 5
        self.normal_mutation_std = None

        pass

    def set_parent_selection_tournament_size(self, tournament_size: int):
        """Set the tournament size for tournament selection.

        Input:
            tournament_size: An integer representing the tournament size.
        """
        if not isinstance(tournament_size, int):
            raise ValueError("tournament_size must be a positive integer.")
        if tournament_size < 1:
            raise ValueError("tournament_size must be at least 1.")
        self.parent_selection_tournament_size = tournament_size

    def get_parent_selection_tournament_size(self) -> int:
        """Get the current tournament size for tournament selection.

        Output:
            An integer representing the current tournament size.
        """
        return self.parent_selection_tournament_size

    def set_parent_selection_type(self, crossover_selection_type: str):
        """Set the parent selection type for the evolutionary algorithm.

        Input:
            crossover_selection_type: A string representing the selection type.
        """
        if crossover_selection_type not in Crossover_Selection_Type.__members__:
            raise ValueError(f"crossover_selection_type must be one of {list(Crossover_Selection_Type.__members__.keys())}")
        self.parent_selection_type = Crossover_Selection_Type[crossover_selection_type]

    def set_seed(self, seed: int):
        """Set the random seed for reproducibility.

        Input:
            seed: An integer value for the random seed.
        """
        if not isinstance(seed, int):
            raise ValueError("Seed must be an integer.")
        self.seed = seed
        np.random.seed(self.seed)

    def set_crossing_probability(self, crossing_probability: float):
        """Set the probability of crossover occurring.

        Input:
            crossing_probability: A float value between 0 and 1.
        """
        if not (0 <= crossing_probability <= 1):
            raise ValueError("crossing_probability must be between 0 and 1.")
        self.crossing_probability = crossing_probability

    def set_mutation_probability(self, mutation_probability: float):
        """Set the probability of mutation occurring.

        Input:
            mutation_probability: A float value between 0 and 1.
        """
        if not (0 <= mutation_probability <= 1):
            raise ValueError("mutation_probability must be between 0 and 1.")
        self.mutation_probability = mutation_probability

    def set_mutation_type(self, mutation_type: str):
        """Set the mutation type for the evolutionary algorithm.

        Input:
            mutation_type: A string representing the mutation type.
        """
        if mutation_type not in Mutation_Type.__members__:
            raise ValueError(f"mutation_type must be one of {list(Mutation_Type.__members__.keys())}")
        self.mutation_type = Mutation_Type[mutation_type]

    def get_mutation_type(self) -> str:
        """Get the current mutation type.

        Output:
            A string representing the current mutation type.
        """
        return self.mutation_type.value


    def set_crossing_type(self, crossing_type: str):
        """Set the corssing type for the evolutionary algorithm.

        Input:
            crossover_type: A string representing the crossing type.
        """
        if crossing_type not in Crossing_Type.__members__:
            print(Crossing_Type.__members__)
            raise ValueError(f"crossover_selection_type must be one of {list(Crossing_Type.__members__.keys())}")
        self.crossing_type = Crossing_Type[crossing_type]

    def set_parent_proportion(self, parent_proportion: float):
        """Set the proportion of parents selected for crossover.

        Input:
            parent_proportion: A float value between 0 and 1.
        """
        if not (0 < parent_proportion < 1):
            raise ValueError("parent_proportion must be between 0 and 1.")
        self.parent_proportion = parent_proportion

    def set_binary_exponential_mutation_params(self, mutation_range: np.ndarray, precision: int):
        """Set parameters for binary exponential mutation.

        Inputs:
            mutation_range: A numpy array representing the mutation range for each gene.
            precision: An integer representing the mutation precision.
        """
        self.binary_exponential_mutation_range = mutation_range
        self.binary_exponential_mutation_precision = precision

    def set_normal_mutation_std(self, mutation_std: np.ndarray):
        """Set standard deviations for normal mutation.

        Input:
            mutation_std: A numpy array representing the standard deviation for each gene.
        """
        self.normal_mutation_std = mutation_std

    def mutation_type(self, mutation_type: str):
        """Set the mutation type for the evolutionary algorithm.

        Input:
            mutation_type: A string representing the mutation type.
        """
        if mutation_type not in Mutation_Type.__members__:
            raise ValueError(f"mutation_type must be one of {list(Mutation_Type.__members__.keys())}")
        self.mutation_type = Mutation_Type[mutation_type]

    def get_parent_selection_type(self) -> str:
        """Get the current parent selection type.

        Output:
            A string representing the current selection type.
        """
        return self.parent_selection_type.value

    def get_seed(self) -> int:
        """Get the current random seed.

        Output:
            An integer representing the current seed.
        """
        return self.seed

    def get_crossing_probability(self) -> float:
        """Get the current crossover probability.

        Output:
            A float representing the current crossover probability.
        """
        return self.crossing_probability

    def get_mutation_probability(self) -> float:
        """Get the current mutation probability.

        Output:
            A float representing the current mutation probability.
        """
        return self.mutation_probability

    def get_crossing_type(self) -> str:
        """Get the current crossing type.

        Output:
            A string representing the current crossing type.
        """
        return self.crossing_type.value

    def get_mutation_type(self) -> str:
        """Get the current mutation type.

        Output:
            A string representing the current mutation type.
        """
        return self.mutation_type.value

    def get_binary_exponential_mutation_params(self) -> tuple:
        """Get parameters for binary exponential mutation.

        Output:
            A tuple containing the mutation range (numpy array) and precision (int).
        """
        return self.binary_exponential_mutation_range, self.binary_exponential_mutation_precision

    def get_normal_mutation_std(self) -> np.ndarray:
        """Get standard deviations for normal mutation.

        Output:
            A numpy array representing the standard deviation for each gene.
        """
        return self.normal_mutation_std

    def get_parent_proportion(self) -> float:
        """Get the current proportion of parents selected for crossover.

        Output:
            A float representing the current parent proportion.
        """
        return self.parent_proportion

# Evolutionary algorithm methods
    def mutate(self, offsprings: np.ndarray) -> np.ndarray:
        """Apply mutation to offspring chromosomes.

        Inputs:
            offsprings: Population of offspring (N x M array)
            chromosomes_std: Standard deviation for each gene (M array)

        Output:
            Mutated offspring population (N x M array)

        Mutates each gene with probability mutation_probability by adding
        Gaussian noise scaled by chromosome standard deviations.
        """
        N, M = offsprings.shape
        mutate = np.random.rand(N, M) < self.mutation_probability

        # Get mutation function
        if self.mutation_type == Mutation_Type.NORMAL:
            mutation_method = self._normal_mutation
        elif self.mutation_type == Mutation_Type.BINARY_EXPONENTIAL:
            mutation_method = self._binary_exponential_mutation
        else:
            raise ValueError(f"Unknown mutation_type: {self.mutation_type}")

        for i in range(N):
            for j in range(M):
                if mutate[i, j]:
                    offsprings[i, j] = mutation_method(offsprings[i, j], j)
        return offsprings

    def _normal_mutation(self, gene_value, j):
        return gene_value + np.random.normal(0, self.normal_mutation_std[j])

    def _binary_exponential_mutation(self, gene_value, j):
        alpha = np.random.uniform(-1, 1)
        mu = np.random.uniform(0,1)

        return gene_value + alpha * self.binary_exponential_mutation_range[j] * (2 ** (-1* mu * self.binary_exponential_mutation_precision))

    def crossover(self, parents: np.ndarray) -> np.ndarray:
        """Apply crossover to parent chromosomes to generate offspring.

        Inputs:
            parents: Population of parents (N x M array, N must be even)

        Output:
            Offspring population (N x M array)

        For each chromosome, applies crossover with probability crossing_probability.
        If crossover occurs, offspring value is the mean of parents. Otherwise,
        offspring inherits from one parent with equal probability.
        """
        N, M = parents.shape

        if N % 2 != 0:
            raise ValueError("Population size N must be even for crossover.")

        offsprings = np.zeros((N // 2, M))

        for i in range(0, N, 2):
            parent1, parent2 = parents[i], parents[i + 1]

            # TODO use matrix logic to improve efficiency.
            for j in range(M):
                if np.random.rand() < self.crossing_probability:
                    # Crossover: use mean of parents
                    offsprings[i // 2, j] = self.cross_parents(parent1[j], parent2[j])
                else:
                    # No crossover: randomly select from one parent
                    offsprings[i // 2, j] = parent1[j] if np.random.rand() < 0.5 else parent2[j]

        return offsprings

    # TODO: update function to use matrix logic.
    def cross_parents(self, parent1, parent2):
        crossed_chromosome = 0
        if self.crossing_type == Crossing_Type.MEAN:
            crossed_chromosome = self._mean_crossing(parent1, parent2)
        elif self.crossing_type == Crossing_Type.RANDOM_BETWEEN_PARENTS:
            crossed_chromosome = self._random_between_parents_crossing(parent1, parent2)
        elif self.crossing_type == Crossing_Type.UNIFORM:
            crossed_chromosome = np.random.uniform(min(parent1, parent2), max(parent1, parent2))
        else:
            raise ValueError(f"Unknown crossing_type: {self.crossing_type}")

        return crossed_chromosome

    def _mean_crossing(self, parent1, parent2):
        return (parent1 + parent2) / 2

    def _random_between_parents_crossing(self, parent1, parent2):
        lower = min(parent1, parent2)
        upper = max(parent1, parent2)
        return np.random.uniform(lower, upper)

    def _select_elitism(self, population: np.ndarray, fitness_values: np.ndarray) -> np.ndarray:
        # Placeholder for elitism selection logic
        N, M = population.shape
        num_parents = int(self.parent_proportion * len(population))
        parents = np.zeros((num_parents,M))
        if num_parents % 2 != 0:
            num_parents += 1
        top_indices = np.argsort(fitness_values)[-num_parents:]
        parents = population[top_indices]
        return parents

    def _select_roulette_wheel(self, population: np.ndarray, fitness_values: np.ndarray) -> np.ndarray:
        # Placeholder for roulette wheel selection logic
        N, M = population.shape
        num_parents = int(self.parent_proportion * len(population))
        parents = np.zeros((num_parents,M))

        if num_parents % 2 != 0:
            num_parents += 1

        # Normalize fitness values to create selection probabilities
        fitness_sum = np.sum(np.abs(fitness_values))
        probabilities = np.abs(fitness_values) / fitness_sum

        selected_indices = np.random.choice(N, size=num_parents, replace=self.parent_selection_wheel_replace , p=probabilities)
        parents = population[selected_indices]
        return parents

    def _select_tournament(self, population: np.ndarray, fitness_values: np.ndarray) -> np.ndarray:
        # Tournament selection logic using configurable tournament size
        N, M = population.shape
        num_parents = int(self.parent_proportion * len(population))
        
        if num_parents % 2 != 0:
            num_parents += 1
        
        if self.parent_selection_tournament_size > N:
            raise ValueError("Tournament size cannot be greater than the population size.")

        selected_parents = np.zeros((num_parents, M))
        
        for i in range(num_parents):
            tournament_indices = np.random.choice(N, size=self.parent_selection_tournament_size, replace=False)
            tournament_fitness = fitness_values[tournament_indices]
            winner_idx = tournament_indices[np.argmax(tournament_fitness)]
            selected_parents[i] = population[winner_idx]
        
        return selected_parents

    def select_parents(self, population: np.ndarray, fitness_values: np.ndarray) -> np.ndarray:
        if population.shape[0] != len(fitness_values):
            raise ValueError("Population size must match fitness_values length.")
        if population.shape[0] == 0:
            raise ValueError("Population cannot be empty.")

        # Placeholder for parent selection logic
        if self.parent_selection_type == Crossover_Selection_Type.ELITISM:
            parents = self._select_elitism(population, fitness_values)
        elif self.parent_selection_type == Crossover_Selection_Type.ROULETTE_WHEEL:
            parents = self._select_roulette_wheel(population, fitness_values)
        elif self.parent_selection_type == Crossover_Selection_Type.TOURNAMENT:
            parents = self._select_tournament(population, fitness_values)
        else:
            raise ValueError(f"Unknown parent_selection_type: {self.parent_selection_type}")

        if parents.shape[0] % 2 != 0:
            random_index = np.random.randint(0, parents.shape[0])
            random_parent = parents[random_index:random_index+1]
            parents = np.vstack([parents, random_parent])

        return parents



