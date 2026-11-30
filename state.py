import numpy as np

from data import Tsat, vf_at_P, vg_at_P, vf_at_T


# ---------------------------------------------------------------
# Decide the state
# ---------------------------------------------------------------

compressed = "compressed liquid"
saturated = "sat. liquid-vapor"
superheated = "superheated vapor"

margin_of_error = 0.1


def find_state(table, P, T):
    T_sat = Tsat(table, P)

    if abs(T - T_sat) <= margin_of_error:
        return saturated
    elif T < T_sat:
        return compressed
    else:
        return superheated


# ---------------------------------------------------------------
# Estimated lines (finding v)
# ---------------------------------------------------------------

# Kelvin = °C + 273.15 (absolute temperature, used in the ideal-gas estimate)
KELVIN_OFFSET = 273.15


def superheated_volume(table, P, T):
    """Approximate v of superheated vapor at (P, T).

    The saturated tables don't cover superheated vapor, so we start from
    vg at this pressure and treat the vapor as an ideal gas (Pv = RT).
    At constant P, v is proportional to absolute temperature:

        v = vg(P) * T_abs / Tsat_abs(P)

    Check against the Week 2 slide table (1.5 bar, 200 °C):
        1.159 * (200 + 273.15) / (111.37 + 273.15) = 1.426 m³/kg   (table: 1.444)
    """
    T_abs = T + KELVIN_OFFSET
    Tsat_abs = Tsat(table, P) + KELVIN_OFFSET
    return vg_at_P(table, P) * T_abs / Tsat_abs


def specific_volume(table, P1, T1, state_name):
    """Pick the v used to place the point (P1, T1) on the plots."""
    if state_name == compressed:
        # Liquid is almost incompressible: v ≈ vf at the same temperature
        return vf_at_T(table, T1)

    elif state_name == saturated:
        # Inside the dome P and T don't fix v (it can be anywhere from vf to vg).
        # We put the point in the visual middle of the line. The v-axis is
        # logarithmic, so the middle is the geometric mean sqrt(vf * vg).
        return np.sqrt(vf_at_P(table, P1) * vg_at_P(table, P1))

    else:
        # Superheated: ideal-gas estimate starting from vg (see superheated_volume)
        return superheated_volume(table, P1, T1)
