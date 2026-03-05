import pytest
import logging
import sys
import os
import numpy as np
from circuits.components import *
from scipy import signal


def test_trans_utils_trim_no_leading_zeros():
    p = np.array([1.0, 2.0, 3.0])
    result = trim(p)
    np.testing.assert_array_equal(result, p)

def test_trans_utils_trim_with_leading_zeros():
    p = np.array([0.0, 0.0, 1.0, 2.0, 3.0])
    result = trim(p)
    np.testing.assert_array_equal(result, np.array([1.0, 2.0, 3.0]))

def test_trans_utils_trim_all_zeros():
    p = np.array([0.0, 0.0, 0.0])
    result = trim(p)
    assert result[-1] == 0.0

def test_trans_utils_trim_with_tolerance():
    p = np.array([0.1, 0.05, 1.0, 2.0])
    result = trim(p, tol=0.1)
    np.testing.assert_array_equal(result, np.array([0.1, 0.05, 1.0, 2.0]))

def test_trans_utils_tf_mul_identity():
    num1, den1 = np.array([1.0, 1.0]), np.array([1.0, 2.0])
    num2, den2 = np.array([1.0, 2.0]), np.array([1.0, 1.0])
    num, den = tf_mul(num1, den1, num2, den2)
    assert len(num) > 0 and len(den) > 0

def test_trans_utils_tf_add_same_denominator():
    num1, den1 = np.array([1.0]), np.array([1.0, 1.0])
    num2, den2 = np.array([2.0]), np.array([1.0, 1.0])
    num, den = tf_add(num1, den1, num2, den2)
    assert isinstance(num, np.ndarray) and isinstance(den, np.ndarray)
    assert len(num) > 0 and len(den) > 0

def test_trans_utils_tf_div_simple():
    num1, den1 = np.array([1.0, 1.0]), np.array([1.0, 2.0])
    num2, den2 = np.array([1.0, 3.0]), np.array([1.0, 4.0])
    num, den = tf_div(num1, den1, num2, den2)
    assert isinstance(num, np.ndarray) and isinstance(den, np.ndarray)
    assert len(num) == 3 and len(den) == 3

def test_trans_utils_tf_inv_simple():
    num, den = np.array([1.0, 2.0]), np.array([3.0, 4.0])
    inv_num, inv_den = tf_inv(num, den)
    np.testing.assert_array_equal(inv_num, den)
    np.testing.assert_array_equal(inv_den, num)

def test_trans_utils_Z_R():
    R = 100.0
    num, den = Z_R(R)
    assert isinstance(num, np.ndarray) and isinstance(den, np.ndarray)
    assert num[0] == R
    np.testing.assert_array_equal(den, np.array([1.0]))

def test_trans_utils_Z_L():
    L = 0.5
    num, den = Z_L(L)
    assert isinstance(num, np.ndarray) and isinstance(den, np.ndarray)
    assert len(num) == 2 and num[0] == L and num[1] == 0.0
    np.testing.assert_array_equal(den, np.array([1.0]))

def test_trans_utils_Z_C():
    C = 1e-6
    num, den = Z_C(C)
    assert isinstance(num, np.ndarray) and isinstance(den, np.ndarray)
    np.testing.assert_array_equal(num, np.array([1.0]))
    assert len(den) == 2 and den[0] == C and den[1] == 0.0

def test_trans_utils_series_two_resistors():
    R1, R2 = 100.0, 200.0
    result = series(Z_R(R1), Z_R(R2))
    num, den = result
    assert isinstance(num, np.ndarray) and isinstance(den, np.ndarray)
    assert np.isclose(num[0], R1 + R2)

def test_trans_utils_parallel_two_resistors():
    R1, R2 = 100.0, 200.0
    num, den = parallel(Z_R(R1), Z_R(R2))
    assert isinstance(num, np.ndarray) and isinstance(den, np.ndarray)
    assert len(num) > 0 and len(den) > 0

def test_trans_utils_divider_simple():
    Z_top = Z_R(100.0)
    Z_bottom = Z_R(200.0)
    num, den = divider(Z_top, Z_bottom)
    assert isinstance(num, np.ndarray) and isinstance(den, np.ndarray)
    assert np.isclose(num[0] / den[0], 2.0 / 3.0)

def test_trans_utils_to_transfer_function():
    num = np.array([1.0, 2.0])
    den = np.array([1.0, 3.0, 2.0])
    tf = to_transfer_function(num, den)
    assert isinstance(tf, signal.TransferFunction)
    np.testing.assert_array_equal(tf.num, num)
    np.testing.assert_array_equal(tf.den, den)

def test_trans_utils_multiply_transfer_functions():
    tf1 = signal.TransferFunction([1.0], [1.0, 1.0])
    tf2 = signal.TransferFunction([1.0], [1.0, 2.0])
    tf_result = multiply_transfer_functions(tf1, tf2)
    assert isinstance(tf_result, signal.TransferFunction)
    expected_den = np.convolve([1.0, 1.0], [1.0, 2.0])
    np.testing.assert_array_equal(tf_result.den, expected_den)

def test_trans_utils_rc_lowpass_response():
    R, C = 1000.0, 1e-6
    num, den = divider(Z_R(R), Z_C(C))
    tf = to_transfer_function(num, den)
    w, h = signal.freqs(tf.num, tf.den, worN=[0.1])
    assert np.isclose(np.abs(h[0]), 1.0, rtol=0.01)
    w_c = 1.0 / (R * C)
    _, h_c = signal.freqs(tf.num, tf.den, worN=[w_c])
    expected_mag = 1.0 / np.sqrt(2)
    assert np.isclose(np.abs(h_c[0]), expected_mag, rtol=0.01)

def test_trans_utils_rc_highpass_response():
    R, C = 1000.0, 1e-6
    num, den = divider(Z_C(C), Z_R(R))
    tf = to_transfer_function(num, den)
    w_high = 1e6
    _, h_high = signal.freqs(tf.num, tf.den, worN=[w_high])
    assert np.isclose(np.abs(h_high[0]), 1.0, rtol=0.01)
    _, h_dc = signal.freqs(tf.num, tf.den, worN=[0.1])
    assert np.isclose(np.abs(h_dc[0]), 0.0, atol=0.01)
