"""Isotherm for the p-v plot and isobar for the T-v plot.

Lines are split by states:
    liquid (left of dome)
    mixture (inside the dome)
    vapor (right of dome)
"""
import numpy as np
from thermo_state.data import Psat, Tsat, vf_at_T, vg_at_T

def isotherm_pv(table, T1, v_max, P_max, n = 100):
    """Returns v and P arrays for the isotherm at temperature T1 (p-v diagram).

    Inside the dome it is a horizontal line at Psat(T1) from vf to vg.
    """
    R = table["R"]
    T_abs = T1 + table["T_conversion"]

# above critical temperature: ideal gas assumption Pv = RT
    if T1 >= table["T_crit"]:
        v = np.geomspace(R * T_abs / P_max, v_max, n)
        return v, R * T_abs / v

    P_sat = Psat(table, T1)
    vf = vf_at_T(table, T1)
    vg = vg_at_T(table, T1)

# liquid: vertical line at vf
    v_liquid = [vf, vf]
    P_liquid = [P_max, P_sat]

# vapor: ideal gas at constant T, Pv = constant = Psat * vg
    v_vapor = np.geomspace(vg, v_max, n)
    P_vapor = P_sat * vg / v_vapor

    v = np.concatenate([v_liquid, v_vapor])
    P = np.concatenate([P_liquid, P_vapor])

    return v, P


def isobar_tv(table, P1, v_max, T_max, n = 100):
    """Returns v and T arrays for the isobar at pressure P1 (T-v diagram).

    Inside the dome it is a horizontal line at Tsat(P1) from vf to vg.
    """
    R = table["R"]
    conversion = table["T_conversion"]
    T_min = table["temperature"]["T"].iloc[0]
    T_crit = table["T_crit"]

# liquid up until T_crit, then ideal gas assumption above it; leaving a gap (NaN)
# instead of a trying to fit approximations that don't meet
    if P1 >= table["P_crit"]:
        T_liquid = np.linspace(T_min, T_crit, n)
        v_liquid = [vf_at_T(table, T) for T in T_liquid]

        T_gas = np.linspace(T_crit, T_max, n)
        v_gas = R * (T_gas + conversion) / P1

        v = np.concatenate([v_liquid], [np.nan], [v_gas])
        T = np.concatenate([T_liquid, [np.nan], T_gas])

        return v, T

    T_sat = T_sat(table, P1)

    # liquid: follows vf(T) from bottom to T_sat
    T_liquid = np.linspace(T_min, T_sat, n)
    v_liquid = [vf_at_T(table, T) for T in T_liquid]

    # vapor: ideal gas at constant P; v is proportional to T (in K or R)
    vg = vg_at_T(table, T_sat)
    T_vapor = np.linspace(T_sat, T_max, n)
    v_vapor = vg * (T_vapor + conversion) / (T_sat + conversion)

    # stops at the right edge of the plot
    keep = v_vapor <= v_max
    v = np.concatenate([v_liquid, v_vapor[keep]])
    T = np.concatenate([T_liquid, T_vapor[keep]])

    return v, T
