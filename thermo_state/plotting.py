"""Draws the two plots: p-v and T-v."""
import matplotlib.pyplot as plt

from thermo_state.curves import isobar_tv, isotherm_pv
from thermo_state.fitting import fit_dome

AXIS_LABELS = {
    "SI": {"P": "p [bar]", "T": "T [°C]", "v": "v [m^3/kg]"},
    "Imperial": {"P": "p [psia]", "T": "T [°F]", "v": "v [ft^3/lb]"},
}

# where the dome fit switches to a new piece (see fitting.py)
# picked by running check_breaks.py. The last piece is short on purpose,
# v changes really fast near the critical point so it needs its own piece
BREAKS = {
    "SI": {"P": [15, 90, 190], "T": [85, 190, 340]},
    "Imperial": {"P": [200, 1300, 2750], "T": [212, 450, 680]},
}


def plot_limits(table, P1, T1, v1):
    """Axis limits big enough for the dome and the user's point."""
    pres = table["pressure"]
    temp = table["temperature"]
    T_low = temp["T"][0]

    return {
        "v_min": min(temp["vf"].min(), v1) * 0.8,
        "v_max": max(temp["vg"].max(), v1) * 1.5,
        "P_min": min(pres["P"].min(), P1) * 0.5,
        "P_max": max(table["P_crit"], P1) * 2,
        "T_min": T_low - 0.05 * (table["T_crit"] - T_low),
        "T_max": max(table["T_crit"], T1) * 1.15,
    }


def add_state_box(ax, state_name):
    """Writes the state of the water in a box at the bottom of the plot."""
    ax.text(0.5, 0.04, state_name, transform = ax.transAxes, ha = "center", va = "bottom",
            color = "purple", fontweight = "bold",
            bbox = dict(facecolor = "white", edgecolor = "black", linewidth = 1.5))


def plot_pv(ax, table, P1, T1, v1, state_name):
    """Draws the p-v diagram on ax."""
    pres = table["pressure"]
    units = table["units"]
    lim = plot_limits(table, P1, T1, v1)

    # table data
    ax.plot(pres["vf"], pres["P"], "x", color = "green", markersize = 5, label = "Table data")
    ax.plot(pres["vg"], pres["P"], "x", color = "green", markersize = 5)

    # best fit dome
    v_dome, P_dome = fit_dome(pres["P"], pres["vf"], pres["vg"], BREAKS[units]["P"],
                              table["v_crit"], log_x = True)
    ax.plot(v_dome, P_dome, color = "red", label = "Best fit")

    # isotherm
    v_iso, P_iso = isotherm_pv(table, T1, lim["v_max"], lim["P_max"])
    ax.plot(v_iso, P_iso, color = "purple", label = f"Isotherm T1 = {T1:g}")

    # user's point
    ax.plot(v1, P1, "o", color = "purple", markersize = 8, label = "(p1, T1)")
    add_state_box(ax, state_name)

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lim["v_min"], lim["v_max"])
    ax.set_ylim(lim["P_min"], lim["P_max"])
    ax.set_xlabel(AXIS_LABELS[units]["v"])
    ax.set_ylabel(AXIS_LABELS[units]["P"])
    ax.set_title("p-v diagram")
    ax.grid(True, alpha = 0.3)
    ax.legend(loc = "upper right", fontsize = 8)


def plot_tv(ax, table, P1, T1, v1, state_name):
    """Draws the T-v diagram on ax."""
    temp = table["temperature"]
    units = table["units"]
    lim = plot_limits(table, P1, T1, v1)

    ax.plot(temp["vf"], temp["T"], "x", color = "green", markersize = 5, label = "Table data")
    ax.plot(temp["vg"], temp["T"], "x", color = "green", markersize = 5)

    v_dome, T_dome = fit_dome(temp["T"], temp["vf"], temp["vg"], BREAKS[units]["T"],
                              table["v_crit"])
    ax.plot(v_dome, T_dome, color = "blue", label = "Best fit")

    v_bar, T_bar = isobar_tv(table, P1, lim["v_max"], lim["T_max"])
    ax.plot(v_bar, T_bar, color = "purple", label = f"Isobar p1 = {P1:g}")

    ax.plot(v1, T1, "o", color = "purple", markersize = 8, label = "(p1, T1)")
    add_state_box(ax, state_name)

    ax.set_xscale("log")
    ax.set_xlim(lim["v_min"], lim["v_max"])
    ax.set_ylim(lim["T_min"], lim["T_max"])
    ax.set_xlabel(AXIS_LABELS[units]["v"])
    ax.set_ylabel(AXIS_LABELS[units]["T"])
    ax.set_title("T-v diagram")
    ax.grid(True, alpha = 0.3)
    ax.legend(loc = "upper right", fontsize = 8)


def show_plots(table, P1, T1, v1, state_name):
    """Puts both plots side by side and shows them."""
    fig, (ax_pv, ax_tv) = plt.subplots(1, 2, figsize = (13, 6))
    plot_pv(ax_pv, table, P1, T1, v1, state_name)
    plot_tv(ax_tv, table, P1, T1, v1, state_name)

    fig.suptitle(f"Water at p1 = {P1:g}, T1 = {T1:g}", fontweight = "bold")
    fig.tight_layout()
    plt.show()
