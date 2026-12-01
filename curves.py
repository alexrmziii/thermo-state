import numpy as np

from data import Tsat, Psat, vf_at_T, vg_at_T, vg_at_P
from state import superheated_volume


N_POINTS = 100   # total amount of points per curve


def isotherm_pv(table, T1):
    P_lowest = table["temperature"]["P"][0]   # lowest pressure in the tables
    P_crit = table["P_crit"]

    v_list = []
    P_list = []

    if T1 < table["T_crit"]:
        P_sat = Psat(table, T1)
        vf = vf_at_T(table, T1)
        vg = vg_at_T(table, T1)

        # liquid part
        for P in np.linspace(P_crit, P_sat, N_POINTS):
            v_list.append(vf)
            P_list.append(P)

        # saturated part
        v_list.append(vg)
        P_list.append(P_sat)

        P_vapor_start = P_sat
    else:
        # at the top of dome
        P_vapor_start = P_crit

    # superheated vapor section 
    for P in np.linspace(P_vapor_start, P_lowest, N_POINTS):
        v_list.append(superheated_volume(table, P, T1))
        P_list.append(P)

    return np.array(v_list), np.array(P_list)


def isobar_tv(table, P1, T_top):
    """Return v and T arrays for the isobar at pressure P1 (T-v diagram).

    T_top: highest temperature to draw the vapor part up to.
    """
    T_lowest = table["temperature"]["T"][0]
    T_sat = Tsat(table, P1)

    v_list = []
    T_list = []

    # Liquid part
    for T in np.linspace(T_lowest, T_sat, N_POINTS):
        v_list.append(vf_at_T(table, T))
        T_list.append(T)

    # 2. saturated part
    v_list.append(vg_at_P(table, P1))
    T_list.append(T_sat)

    # 3. Superheated vapor section
    for T in np.linspace(T_sat, T_top, N_POINTS):
        v_list.append(superheated_volume(table, P1, T))
        T_list.append(T)

    return np.array(v_list), np.array(T_list)
