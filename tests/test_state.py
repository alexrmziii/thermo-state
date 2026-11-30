"""Run with:  python -m pytest"""
import numpy as np
import pytest
import matplotlib
matplotlib.use("Agg")   # don't open plot windows during tests
import matplotlib.pyplot as plt

from thermo_state.curves import isobar_tv, isotherm_pv
from thermo_state.data import Tsat, load_table
from thermo_state.fitting import fit_curve, evaluate_curve, quadratic_fit
from thermo_state.plotting import BREAKS, plot_pv, plot_tv
from thermo_state.state import COMPRESSED, SATURATED, SUPERHEATED, SUPERCRITICAL, find_state


# ---- data ----

def test_tsat_matches_table():
    table = load_table("SI")
    assert abs(Tsat(table, 10.0) - 179.9) < 0.1      # Table A-3: 10 bar


def test_tsat_below_pressure_table():
    # 0.02 bar is below the pressure table, so it has to use the temperature table
    table = load_table("SI")
    assert 17 < Tsat(table, 0.02) < 18


# ---- state ----

@pytest.mark.parametrize("units, P1, T1, expected", [
    ("SI", 1.0, 20, COMPRESSED),
    ("SI", 1.0, 99.63, SATURATED),
    ("SI", 1.0, 200, SUPERHEATED),
    ("SI", 10, 400, SUPERHEATED),        # above T_crit, below P_crit
    ("SI", 250, 100, COMPRESSED),        # above P_crit, below T_crit
    ("SI", 250, 400, SUPERCRITICAL),
    ("Imperial", 14.696, 212, SATURATED),
    ("Imperial", 14.696, 70, COMPRESSED),
    ("Imperial", 14.696, 400, SUPERHEATED),
])
def test_find_state(units, P1, T1, expected):
    assert find_state(load_table(units), P1, T1) == expected


# 1% of Tsat in absolute temperature:
#   SI:       1 bar,      Tsat = 99.63 C = 372.78 K  ->  +-3.73 C
#   Imperial: 14.696 psia, Tsat = 212 F  = 671.67 R  ->  +-6.72 F
@pytest.mark.parametrize("units, P1, T1, expected", [
    ("SI", 1.0, 99.63 + 3.7, SATURATED),
    ("SI", 1.0, 99.63 - 3.7, SATURATED),
    ("SI", 1.0, 99.63 + 3.8, SUPERHEATED),
    ("SI", 1.0, 99.63 - 3.8, COMPRESSED),
    ("Imperial", 14.696, 212 + 6.7, SATURATED),
    ("Imperial", 14.696, 212 - 6.7, SATURATED),
    ("Imperial", 14.696, 212 + 6.8, SUPERHEATED),
    ("Imperial", 14.696, 212 - 6.8, COMPRESSED),
])
def test_one_percent_tolerance(units, P1, T1, expected):
    assert find_state(load_table(units), P1, T1) == expected


def test_below_table_raises():
    with pytest.raises(ValueError):
        find_state(load_table("SI"), 0.001, 20)


# ---- curve fitting ----

def test_quadratic_fit_exact():
    # points right on y = 2x^2 - 3x + 1 should give back exactly 2, -3, 1
    x = np.array([0.0, 1, 2, 3, 4])
    a, b, c = quadratic_fit(x, 2 * x**2 - 3 * x + 1)
    assert np.allclose([a, b, c], [2, -3, 1])


@pytest.mark.parametrize("units", ["SI", "Imperial"])
def test_dome_fit_close_to_table(units):
    # with the chosen breaks every table point should be within 5% of the fit
    # (check_breaks.py gets 1.5% to 4.5% depending on the table)
    table = load_table(units)
    for name, tab, log_x in [("P", table["pressure"], True), ("T", table["temperature"], False)]:
        for col in ["vf", "vg"]:
            pieces = fit_curve(tab[name], tab[col], BREAKS[units][name], log_x)
            for x, v in zip(tab[name], tab[col]):
                assert abs(evaluate_curve(pieces, x, log_x) / v - 1) < 0.05


# ---- isotherm and isobar ----

@pytest.mark.parametrize("T1", [20, 99.63, 200, 400])        # below and above T_crit
def test_isotherm_runs(T1):
    v, P = isotherm_pv(load_table("SI"), T1, v_max = 200, P_max = 660)
    assert len(v) == len(P) and np.all(v > 0) and np.all(P > 0)


@pytest.mark.parametrize("P1", [1.0, 10, 250])               # below and above P_crit
def test_isobar_runs(P1):
    v, T = isobar_tv(load_table("SI"), P1, v_max = 200, T_max = 520)
    assert len(v) == len(T)
    assert np.all(v[~np.isnan(v)] > 0)                         # NaN is the gap above P_crit


def test_isobar_flat_at_tsat():
    v, T = isobar_tv(load_table("SI"), 1.0, v_max = 200, T_max = 520)
    assert abs(T.max() - 520) < 1 and np.any(np.isclose(T, 99.63, atol = 0.05))


# ---- plots ----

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
