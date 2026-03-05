import pytest
import logging
import sys
import os
import numpy as np
from pathlib import Path
from evolution.evolution import Evolution, Mutation_Type

tests_dir = Path(__file__).parent.parent
sys.path.insert(0, str(tests_dir))

test_logger = logging.getLogger(__name__)

@pytest.fixture(scope="function")
def evolution():
    evolution = Evolution()
    test_logger.info("Evolution instance created for tests.")
    return evolution

@pytest.fixture(scope="function")
def use_normal_mutation(evolution, request):
    evolution.mutation_type = Mutation_Type.NORMAL
    if hasattr(request, 'param'):
        mutate_std_dev = request.param
        evolution.normal_mutation_std = mutate_std_dev
        test_logger.info(f"Set normal mutation std dev to {mutate_std_dev}.")
    else:
        evolution.normal_mutation_std = np.array([0.1])
    test_logger.info("Configured Evolution instance to use NORMAL mutation.")

@pytest.fixture(scope="function")
def use_binary_exponential_mutation(evolution, request):
    evolution.mutation_type = Mutation_Type.BINARY_EXPONENTIAL
    if hasattr(request, 'param'):
        binary_exponential_mutation_range = request.param[0] # range
        binary_exponential_mutation_precision = request.param[1] # precision
        evolution.set_binary_exponential_mutation_params(binary_exponential_mutation_range, binary_exponential_mutation_precision)
        test_logger.info(f"Set binary exponential mutation range to {binary_exponential_mutation_range} and precision to {binary_exponential_mutation_precision}.")
    else:
        evolution.binary_exponential_mutation_range = [0.1]
        evolution.binary_exponential_mutation_precision = 5
        evolution.set_binary_exponential_mutation_params(binary_exponential_mutation_range, binary_exponential_mutation_precision)
    test_logger.info("Configured Evolution instance to use BINARY mutation.")

