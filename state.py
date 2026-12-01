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

def superheated_volume(table, P, T):
    # approximates v of superheated vapor at (P, T).

    # the saturated tables don't cover superheated vapor, so we start from
    # vg at this pressure and treat the vapor as an ideal gas (Pv = RT)

    # at constant P, v is proportional to absolute temperature:
    # v = vg(P) * T_abs / Tsat_abs(P)

    # checks against the Week 2 slide table (1.5 bar, 200 °C):
    #    1.159 * (200 + 273.15) / (111.37 + 273.15) = 1.426 m³/kg   (table: 1.444)

    # the absolute offset is 273.15 for °C -> K, or 459.67 for °F -> °R.
    
    offset = table["units"]["t_offset"]
    T_abs = T + offset
    Tsat_abs = Tsat(table, P) + offset
    return vg_at_P(table, P) * T_abs / Tsat_abs


def specific_volume(table, P1, T1, state_name, x = None):
    """Pick the v used to place the point (P1, T1) on the plots."""
    if state_name == compressed:
        # liquid is almost incompressible: v ≈ vf at the same temperature
        return vf_at_T(table, T1)

    elif state_name == saturated:
        # inside the dome P and T don't fix v (it can be anywhere from vf to vg)

        # we put the point in the visual middle of the line
        
        # The v-axis is logarithmic, so the middle is the mean sqrt(vf * vg).
        vf = vf_at_P(table, P1)
        vg = vg_at_P(table, P1)
        if x is None:
            return np.sqrt(vf * vg) # no quality -> point at middle
        return vf + x * (vg - vf) # equation: v = vf + x(vg - vf)
    else:
        # superheated: ideal-gas estimate starting from vg (see superheated_volume)
        return superheated_volume(table, P1, T1)
