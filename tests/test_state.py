""" Tests created by __. Checks to run once the functions are written:  python -m pytest

Will add more.
"""
import numpy as np
import pytest
import matplotlib
matplotlib.use("Agg") # prevents opening a new window
import matplotlib.pyplot as plt

from thermo_state.data import Tsat, load_table
from thermo_state.state import COMPRESSED, SATURATED, SUPERHEATED, SUPERCRITICAL, find_state

from thermo_state.curves import isobar_tv, isotherm_pv
from thermo_state.data import load_table

from thermo_state.plotting import plot_pv, plot_tv


def test_tsat_matches_table():
    table = load_table("SI")
    assert abs(Tsat(table, 10.0) - 179.9) < 0.1      # Table A-3: 10 bar


def test_states_at_1_bar():
    table = load_table("SI")
    assert find_state(table, 1.0, 20) == COMPRESSED
    assert find_state(table, 1.0, 99.63) == SATURATED
    assert find_state(table, 1.0, 200) == SUPERHEATED

@pytest.mark.parametrize("units, P1, T1, expected", [
    ("SI", 1.0, 20, COMPRESSED),
    ("SI", 1.0, 99.63, SATURATED),
    ("SI", 1.0, 200, SUPERHEATED),
    ("SI", 10, 400, SUPERHEATED),        # above T_crit, below P_crit
    ("SI", 250, 100, COMPRESSED),        # above P_crit, below T_crit
    ("SI", 250, 400, SUPERCRITICAL),
    ("Imperial", 14.696, 212, SATURATED),
])
def test_find_state(units, P1, T1, expected):
    assert find_state(load_table(units), P1, T1) == expected


def test_below_table_raises():
    with pytest.raises(ValueError):
        find_state(load_table("SI"), 0.001, 20)


"""Checks for the isotherm and isobar."""
@pytest.mark.parametrize("T1", [20, 99.63, 200, 400])        # below and above T_crit
def test_isotherm_runs(T1):
    v, P = isotherm_pv(load_table("SI"), T1, v_max=200, P_max=660)
    assert len(v) == len(P) and np.all(v > 0) and np.all(P > 0)


@pytest.mark.parametrize("P1", [1.0, 10, 250])               # below and above P_crit
def test_isobar_runs(P1):
    v, T = isobar_tv(load_table("SI"), P1, v_max=200, T_max=520)
    assert len(v) == len(T)
    assert np.all(v[~np.isnan(v)] > 0)                         # NaN marks the gap above P_crit


def test_isobar_flat_at_tsat():
    v, T = isobar_tv(load_table("SI"), 1.0, v_max=200, T_max=520)
    assert abs(T.max() - 520) < 1 and np.any(np.isclose(T, 99.63, atol=0.05))


@pytest.mark.parametrize("units, P1, T1, v1, state", [
    ("SI", 1.0, 20, 0.0010018, COMPRESSED),
    ("SI", 250, 400, 0.0124, SUPERCRITICAL),
    ("Imperial", 14.696, 300, 30.3, SUPERHEATED),
])


def test_plots_draw(units, P1, T1, v1, state):
    table = load_table(units)
    fig, (ax_pv, ax_tv) = plt.subplots(1, 2)
    plot_pv(ax_pv, table, P1, T1, v1, state)
    plot_tv(ax_tv, table, P1, T1, v1, state)
    plt.close(fig)