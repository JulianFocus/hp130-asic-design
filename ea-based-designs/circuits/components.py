import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
import logging
import sys

comp_logger = logging.getLogger(__name__)
comp_logger.setLevel(logging.INFO)   # or INFO, WARNING, etc.

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)
handler.setFormatter(formatter)

class Component:
    def __init__(self, name):
        self.name = name
        self.type = "Generic Component"
        self.parameters = {}
        self.number_of_parameters = 0

    def get_name(self):
        return self.name

    def Z(self):
        """
        Returns the impedance of the component in the s-domain as a tuple (numerator, denominator).
        This method should be overridden by subclasses.
        """
        raise NotImplementedError("Impedance method not implemented for base Component class.")

# Generic Components without technology associations
class Integrated_Resistor(Component):
    def __init__(self, length, length_range, square_min_width=None, square_min_length=None):
        super().__init__("Integrated_Resistor")
        self.type = "Integrated_Resistor"
        self.parameters['L'] = {"value": length, 'range': length_range}
        self.square_min_width = square_min_width # in um
        self.square_min_length = square_min_length # in um
        self.number_of_parameters = 1

class Resistor(Component):
    def __init__(self, resistance, resistance_range, resistance_per_square=None, square_min_width=None, square_min_length=None):
        super().__init__("Resistor")
        self.type = "Resistor"
        self.parameters['resistance'] = {"value": resistance, 'range': resistance_range}
        self.number_of_parameters = 1
        self.resistance_per_square = resistance_per_square  # For future use with technology files
        self.number_of_squares = None 
        self.square_min_width = square_min_width # in um
        self.square_min_length = square_min_length # in um

    def Z(self):
        R = self.parameters['resistance']['value']
        return Z_R(R)

class Capacitor(Component):
    def __init__(self, capacitance, capacitance_range):
        super().__init__("Capacitor")
        self.type = "Capacitor"
        self.parameters['capacitance'] = {"value": capacitance, 'range': capacitance_range}
        self.number_of_parameters = 1

    def Z(self):
        C = self.parameters['capacitance']['value']
        return Z_C(C)

class Inductor(Component):
    def __init__(self, inductance, inductance_range):
        super().__init__("Inductor")
        self.type = "Inductor"
        self.parameters['inductance'] = {"value": inductance, 'range': inductance_range}
        self.number_of_parameters = 1

    def Z(self):
        L = self.parameters['inductance']['value']
        return Z_L(L)

class nMOS(Component):
    def __init__(self, L, L_range, W, W_range, m, m_range):
        super().__init__("nMOS Transistor")
        self.type = "nMOS Transistor"
        self.parameters['L'] = {"value": L, 'range': L_range}
        self.parameters['W'] = {"value": W, 'range': W_range}
        self.parameters['m'] = {"value": m, 'range': m_range}
        self.number_of_parameters = 3

class pMOS(Component):
    def __init__(self, L, L_range,  W, W_range, m, m_range):
        super().__init__("pMOS Transistor")
        self.type = "pMOS Transistor"
        self.parameters['L'] = {"value": L, 'range': L_range}
        self.parameters['W'] = {"value": W, 'range': W_range}
        self.parameters['m'] = {"value": m, 'range': m_range}
        self.number_of_parameters = 3

class Constant(Component):
    def __init__(self, value, value_range):
        super().__init__("Constant")
        self.type = "Constant"
        self.parameters['value'] = {"value": value, 'range': value_range}
        self.number_of_parameters = 1

### Trasfer Functions:

def _pad_left(p, L):
    p = np.asarray(p, dtype=float)
    if len(p) >= L:
        return p
    return np.concatenate([np.zeros(L - len(p)), p])

def trim(p, tol=0.0):
    """Remove leading zeros (descending-power polys)."""
    p = np.asarray(p, dtype=float)
    if tol == 0.0:
        i = np.argmax(np.abs(p) > 0) if np.any(p != 0) else len(p) - 1
    else:
        i = np.argmax(np.abs(p) >= tol) if np.any(np.abs(p) > tol) else len(p) - 1
    return p[i:] if i > 0 else p

def tf_mul(num1, den1, num2, den2):
    return trim(np.convolve(num1, num2)), trim(np.convolve(den1, den2))

def tf_add(num1, den1, num2, den2):
    # num/den + num/den = (n1*d2 + n2*d1)/(d1*d2)
    n1d2 = np.convolve(num1, den2)
    n2d1 = np.convolve(num2, den1)
    d1d2 = np.convolve(den1, den2)
    L = max(len(n1d2), len(n2d1))
    n_sum = _pad_left(n1d2, L) + _pad_left(n2d1, L)

    return trim(n_sum), trim(d1d2)

def tf_div(num1, den1, num2, den2):
    # (n1/d1) / (n2/d2) = (n1*d2)/(d1*n2)
    return trim(np.convolve(num1, den2)), trim(np.convolve(den1, num2))

def tf_inv(num, den):
    return trim(den), trim(num)

# ---- Impedances in s-domain ----
def Z_R(R: float):
    # R = R/1
    return np.array([R], float), np.array([1.0], float)

def Z_L(L: float):
    # sL = (L*s)/1
    return np.array([L, 0.0], float), np.array([1.0], float)

def Z_C(C: float):
    # 1/(sC) = 1 / (C*s)
    return np.array([1.0], float), np.array([C, 0.0], float)

# ---- Network combiners ----
def series(*Zs):
    num, den = Zs[0]
    for n, d in Zs[1:]:
        num, den = tf_add(num, den, n, d)
    return num, den

def parallel(*Zs):
    # Z = 1 / sum(1/Zi)
    inv_sum_num = np.array([0.0], float)
    inv_sum_den = np.array([1.0], float)
    for n, d in Zs:
        inv_n, inv_d = tf_inv(n, d)              # 1/Z
        inv_sum_num, inv_sum_den = tf_add(inv_sum_num, inv_sum_den, inv_n, inv_d)
    return tf_inv(inv_sum_num, inv_sum_den)

def divider(Z_top, Z_bottom):
    # Vout/Vin = Z_bottom / (Z_top + Z_bottom)
    zsum = tf_add(Z_top[0], Z_top[1], Z_bottom[0], Z_bottom[1])
    return tf_div(Z_bottom[0], Z_bottom[1], zsum[0], zsum[1])

def to_transfer_function(num, den) -> signal.TransferFunction:
    return signal.TransferFunction(trim(num), trim(den))

def multiply_transfer_functions(tf1: signal.TransferFunction,
                            tf2: signal.TransferFunction
                            ) -> signal.TransferFunction:
    """
    Multiply (cascade) two transfer functions:
        H = H1 * H2
    """
    # Ensure both are analog or both are digital
    if getattr(tf1, "dt", None) != getattr(tf2, "dt", None):
        raise ValueError("Cannot multiply analog and digital transfer functions.")

    comp_logger.debug(f"Multiplying transfer functions:\nTF1: num={tf1.num}, den={tf1.den}\nTF2: num={tf2.num}, den={tf2.den}")

    num = np.convolve(tf1.num, tf2.num)
    den = np.convolve(tf1.den, tf2.den)

    dt1 = getattr(tf1, "dt", None)
    dt2 = getattr(tf2, "dt", None)

    # If either is discrete, require both discrete and same dt
    if (dt1 is None) != (dt2 is None):
        raise ValueError("Cannot multiply continuous-time and discrete-time transfer functions.")
    if dt1 is not None and dt1 != dt2:
        raise ValueError("Discrete-time transfer functions must have the same dt.")

    # Continuous-time: don't pass dt at all
    if dt1 is None:
        return signal.TransferFunction(num, den)

    # Discrete-time: pass dt
    return signal.TransferFunction(num, den, dt=dt1)