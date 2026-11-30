"""Isotherm for the p-v plot and isobar for the T-v plot.

Each line has 3 parts:
    liquid (left of the dome)
    mixture (flat line inside the dome)
    vapor (right of the dome)
"""
import numpy as np
from thermo_state.data import Psat, Tsat, vf_at_T, vg_at_T


def isotherm_pv(table, T1, v_max, P_max, n = 100):
    """Returns v and P arrays for the isotherm at T1 (p-v diagram)."""
    R = table["R"]
    T_abs = T1 + table["T_conversion"]

    # above the critical temperature it's all gas: Pv = RT
    if T1 >= table["T_crit"]:
        v = np.geomspace(R * T_abs / P_max, v_max, n)
        P = R * T_abs / v
        return v, P

    P_sat = Psat(table, T1)
    vf = vf_at_T(table, T1)
    vg = vg_at_T(table, T1)

    # liquid: straight up and down at vf
    v_liquid = [vf, vf]
    P_liquid = [P_max, P_sat]

    # vapor: ideal gas at constant T so P*v stays the same as at (Psat, vg)
    # the flat mixture part is just the line from (vf, Psat) to (vg, Psat)
    v_vapor = np.geomspace(vg, v_max, n)
    P_vapor = P_sat * vg / v_vapor

    v = np.concatenate([v_liquid, v_vapor])
    P = np.concatenate([P_liquid, P_vapor])
    return v, P


def isobar_tv(table, P1, v_max, T_max, n = 100):
    """Returns v and T arrays for the isobar at P1 (T-v diagram)."""
    R = table["R"]
    conversion = table["T_conversion"]
    T_min = table["temperature"]["T"][0]
    T_crit = table["T_crit"]

    # above the critical pressure: liquid up to T_crit, then ideal gas.
    # the two don't line up, so leave a gap (NaN) instead of faking a join
    if P1 >= table["P_crit"]:
        T_liquid = np.linspace(T_min, T_crit, n)
        v_liquid = []
        for T in T_liquid:
            v_liquid.append(vf_at_T(table, T))

        T_gas = np.linspace(T_crit, T_max, n)
        v_gas = R * (T_gas + conversion) / P1

        v = np.concatenate([v_liquid, [np.nan], v_gas])
        T = np.concatenate([T_liquid, [np.nan], T_gas])
        return v, T

    T_sat = Tsat(table, P1)

    # liquid: v is about vf(T), so it follows the left side of the dome up to Tsat
    T_liquid = np.linspace(T_min, T_sat, n)
    v_liquid = []
    for T in T_liquid:
        v_liquid.append(vf_at_T(table, T))

    # vapor: ideal gas at constant P, v goes up with absolute T
    vg = vg_at_T(table, T_sat)
    T_vapor = np.linspace(T_sat, T_max, n)
    v_vapor = vg * (T_vapor + conversion) / (T_sat + conversion)

    # stop at the right edge of the plot
    keep = v_vapor <= v_max
    v = np.concatenate([v_liquid, v_vapor[keep]])
    T = np.concatenate([T_liquid, T_vapor[keep]])
    return v, T
