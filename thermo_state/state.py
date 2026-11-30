"""Finds the state of water at the user's pressure P1 and temperature T1."""
from thermo_state.data import Tsat, vf_at_T, vg_at_T

COMPRESSED = "COMPRESSED LIQUID"
SATURATED = "SAT. LIQUID-VAPOR"
SUPERHEATED = "SUPERHEATED VAPOR"
SUPERCRITICAL = "ABOVE CRITICAL POINT"

# T1 counts as saturated if it is within 1% of Tsat
SAT_TOLERANCE = 0.01


def find_state(table, P1, T1):
    """Compares T1 with Tsat(P1):
        T1 < Tsat  ->  compressed liquid
        T1 = Tsat  ->  saturated mixture (within 1%)
        T1 > Tsat  ->  superheated vapor
    """
    T_crit = table["T_crit"]
    P_crit = table["P_crit"]
    P_min = table["temperature"]["P"][0]
    T_min = table["temperature"]["T"][0]

    if P1 < P_min or T1 < T_min:
        raise ValueError(f"Input is below the table range (P >= {P_min}, T >= {T_min})")

    # at or above the critical point there is no dome to compare with
    if T1 >= T_crit and P1 >= P_crit:
        return SUPERCRITICAL
    if T1 >= T_crit:
        return SUPERHEATED
    if P1 >= P_crit:
        return COMPRESSED

    # the 1% has to be taken from absolute temperature (K or R), otherwise
    # SI and Imperial would give different answers for the same water
    T_sat = Tsat(table, P1)
    T1_abs = T1 + table["T_conversion"]
    T_sat_abs = T_sat + table["T_conversion"]

    if abs(T1_abs - T_sat_abs) <= SAT_TOLERANCE * T_sat_abs:
        return SATURATED
    elif T1 < T_sat:
        return COMPRESSED
    else:
        return SUPERHEATED


def specific_volume(table, P1, T1, state, x = None):
    """Specific volume v1 used to put the point (P1, T1) on the plots."""
    R = table["R"]
    conversion = table["T_conversion"]

    if state == COMPRESSED:
        # liquid barely compresses, so v is about vf at the same T
        return vf_at_T(table, T1)

    if state == SATURATED:
        # quality x: v = vf + x(vg - vf)
        vf = vf_at_T(table, T1)
        vg = vg_at_T(table, T1)
        return vf + x * (vg - vf)

    if state == SUPERHEATED and T1 < table["T_crit"]:
        # ideal gas at constant P, starting from the saturated vapor point:
        # v / T stays the same, so v = vg * T / Tsat (absolute temperatures)
        T_sat = Tsat(table, P1)
        vg = vg_at_T(table, T_sat)
        return vg * (T1 + conversion) / (T_sat + conversion)

    # hotter than the critical point: plain ideal gas, v = RT/P
    return R * (T1 + conversion) / P1
