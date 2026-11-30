import matplotlib.pyplot as plt

from state import specific_volume
from fitting import dome_curve
from curves import isotherm_pv, isobar_tv


# ---------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------

def plot_pv(table, P1, T1, v1, state_name):
    """Draw the p-v diagram in the current subplot."""
    P_data = table["pressure"]["P"]
    vf_data = table["pressure"]["vf"]
    vg_data = table["pressure"]["vg"]

    # 1. Table data points (pressure table)
    plt.semilogx(vf_data, P_data, 'g*', label='Table data')
    plt.semilogx(vg_data, P_data, 'g*')

    # 2. Best-fit dome (fitting.py)
    v_dome, P_dome = dome_curve(P_data, vf_data, vg_data)
    plt.semilogx(v_dome, P_dome, 'r-', linewidth=2, label='Best fit (vapor dome)')

    # 3. Isotherm for T1 (curves.py)
    v_iso, P_iso = isotherm_pv(table, T1)
    u = table["units"]
    plt.semilogx(v_iso, P_iso, 'm-', label=f'Isotherm T1 = {T1} {u["T"]}')

    # 4. The point (P1, T1)
    plt.semilogx(v1, P1, 'mo', markersize=9, label='(P1, T1)')

    # 5. Labels, state of water, legend
    plt.xlabel(f'Specific volume v [{u["v"]}]')
    plt.ylabel(f'Pressure P [{u["P"]}]')
    plt.title(f'p-v diagram:  {state_name}')
    plt.legend()
    plt.grid(True)


def plot_tv(table, P1, T1, v1, state_name):
    """Draw the T-v diagram in the current subplot."""
    T_data = table["temperature"]["T"]
    vf_data = table["temperature"]["vf"]
    vg_data = table["temperature"]["vg"]

    # 1. Table data points (temperature table)
    plt.semilogx(vf_data, T_data, 'g*', label='Table data')
    plt.semilogx(vg_data, T_data, 'g*')

    # 2. Best-fit dome (fitting.py)
    v_dome, T_dome = dome_curve(T_data, vf_data, vg_data)
    plt.semilogx(v_dome, T_dome, 'b-', linewidth=2, label='Best fit (vapor dome)')

    # 3. Isobar for P1 (curves.py), drawn up to a bit above T1 or the critical point
    if T1 > table["T_crit"]:
        T_top = 1.15 * T1
    else:
        T_top = 1.15 * table["T_crit"]
    v_bar, T_bar = isobar_tv(table, P1, T_top)
    u = table["units"]
    plt.semilogx(v_bar, T_bar, 'm-', label=f'Isobar P1 = {P1} {u["P"]}')

    # 4. The point (P1, T1)
    plt.semilogx(v1, T1, 'mo', markersize=9, label='(P1, T1)')

    # 5. Labels, state of water, legend
    plt.xlabel(f'Specific volume v [{u["v"]}]')
    plt.ylabel(f'Temperature T [{u["T"]}]')
    plt.title(f'T-v diagram:  {state_name}')
    plt.legend()
    plt.grid(True)


def show_plots(table, P1, T1, state_name, x = None):
    """Create both plots side by side and show them."""
    v1 = specific_volume(table, P1, T1, state_name, x)

    plt.figure(figsize=(14, 6))

    plt.subplot(1, 2, 1)
    plot_pv(table, P1, T1, v1, state_name)

    plt.subplot(1, 2, 2)
    plot_tv(table, P1, T1, v1, state_name)

    plt.show()
