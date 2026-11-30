import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ---------------------------------------------------------------
# Step 1: Load the table
# ---------------------------------------------------------------

def load_table():
    values = pd.read_csv("data/sat_water_SI.csv")

    T_temp = []
    P_temp = []
    vf_temp = []
    vg_temp = []

    T_press = []
    P_press = []
    vf_press = []
    vg_press = []

    for x in range(len(values)):
        if values["table"][x] == "A-2":
            T_temp.append(values["T_C"][x])
            P_temp.append(values["P_bar"][x])
            vf_temp.append(values["vf_m3_per_kg"][x])
            vg_temp.append(values["vg_m3_per_kg"][x])
        elif values["table"][x] == "A-3":
            T_press.append(values["T_C"][x])
            P_press.append(values["P_bar"][x])
            vf_press.append(values["vf_m3_per_kg"][x])
            vg_press.append(values["vg_m3_per_kg"][x])

    #dictionary
    table = {"temperature": {"T": np.array(T_temp), "P": np.array(P_temp), "vf": np.array(vf_temp), "vg": np.array(vg_temp)},
             "pressure": {"T": np.array(T_press), "P": np.array(P_press), "vf": np.array(vf_press), "vg": np.array(vg_press)}}

    #critical values
    table["T_crit"] = T_press[-1]
    table["P_crit"] = P_press[-1]
    table["v_crit"] = vf_press[-1]

    return table


# ---------------------------------------------------------------
# Step 2: Interpolation and saturation look-ups
# ---------------------------------------------------------------

def linear_interpolation(x, x_data, y_data):
    if x < x_data[0] or x > x_data[-1]:
        print(f"{x} is outside the table range")
        exit()

    for i in range(len(x_data) - 1):
        if x >= x_data[i] and x <= x_data[i + 1]:
            x_1 = x_data[i]
            x_2 = x_data[i + 1]
            y_1 = y_data[i]
            y_2 = y_data[i + 1]
            return (x - x_1) / (x_2 - x_1) * (y_2 - y_1) + y_1


def P_lookup(table, P, column):
    if P >= table["pressure"]["P"][0]:
        return linear_interpolation(P, table["pressure"]["P"], table["pressure"][column])
    else:
        return linear_interpolation(P, table["temperature"]["P"], table["temperature"][column])


def Tsat(table, P):
    return P_lookup(table, P, "T")


def Psat(table, T):
    return linear_interpolation(T, table["temperature"]["T"], table["temperature"]["P"])


def vf_at_P(table, P):
    return P_lookup(table, P, "vf")


def vg_at_P(table, P):
    return P_lookup(table, P, "vg")


def vf_at_T(table, T):
    return linear_interpolation(T, table["temperature"]["T"], table["temperature"]["vf"])


def vg_at_T(table, T):
    return linear_interpolation(T, table["temperature"]["T"], table["temperature"]["vg"])


# ---------------------------------------------------------------
# Step 3: Decide the state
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
# Step 4: Estimated lines (finding v)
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
        # Superheated: ideal-gas estimate starting from vg (see data.py)
        return superheated_volume(table, P1, T1)


# ---------------------------------------------------------------
# Step 5: Curve fitting for the vapor dome
# ---------------------------------------------------------------

def quadratic_fit(x, y):
    """Least-squares quadratic y = a x² + b x + c (same steps as lecture_wk9_2.py)."""
    n = len(x)

    # Summations
    x4_sum = np.sum(x**4)
    x3_sum = np.sum(x**3)
    x2_sum = np.sum(x**2)
    x_sum = np.sum(x)
    x2y_sum = np.sum(x**2 * y)
    xy_sum = np.sum(x * y)
    y_sum = np.sum(y)

    # A matrix and b vector
    Amat = np.array([
        [x4_sum, x3_sum, x2_sum],
        [x3_sum, x2_sum, x_sum],
        [x2_sum, x_sum, n],
    ])
    b_vec = np.array([x2y_sum, xy_sum, y_sum])

    # Solve for a, b, c
    coeffs = np.linalg.solve(Amat, b_vec)
    return coeffs[0], coeffs[1], coeffs[2]


def fit_curve(x, v, points_per_piece=5):
    """Piecewise quadratic fit of ln(v) against x.

    x: pressures (for the p-v dome) or temperatures (for the T-v dome)
    v: vf or vg values from the same table rows

    Returns the "model": a list of pieces, each piece is
        [x_start, x_end, a, b, c]   meaning   ln(v) = a x² + b x + c   on that range
    """
    ln_v = np.log(v)
    n = len(x)
    pieces = []

    start = 0
    while start < n - 1:
        end = start + points_per_piece - 1      # index of the last point in this piece
        if end > n - 1:                          # don't run past the end of the table
            end = n - 1

        # Always fit with points_per_piece points (the last piece borrows
        # some earlier points so it still has enough to fit a quadratic).
        first = end - points_per_piece + 1
        if first < 0:
            first = 0

        a, b, c = quadratic_fit(x[first:end + 1], ln_v[first:end + 1])
        pieces.append([x[start], x[end], a, b, c])

        start = end                              # next piece starts where this one ended

    return pieces


def evaluate_curve(model, x_new):
    """Evaluate the fitted model at one value x_new. Returns v."""
    for piece in model:
        x_start = piece[0]
        x_end = piece[1]
        if x_new >= x_start and x_new <= x_end:
            a = piece[2]
            b = piece[3]
            c = piece[4]
            return np.exp(a * x_new**2 + b * x_new + c)

    print(f"{x_new} is outside the fitted range")
    exit()


def curve_points(model, points_per_piece=30):
    """Return smooth x and v arrays along the whole fitted curve (for plotting)."""
    x_list = []
    v_list = []
    for piece in model:
        x_values = np.linspace(piece[0], piece[1], points_per_piece)
        for x in x_values:
            x_list.append(x)
            v_list.append(evaluate_curve(model, x))
    return np.array(x_list), np.array(v_list)


def dome_curve(x, vf, vg, cap_points=1):
    """Smooth curve for the whole vapor dome, ready to plot.

    x:  pressures (p-v dome) or temperatures (T-v dome) from one table,
        smallest to largest, with the critical point as the last row
    vf, vg: the matching saturated-liquid and saturated-vapor volumes
    cap_points: how many points below the critical point (on each side)
        go into the cap fit

    Returns v_dome, x_dome: the dome traced from the bottom of the liquid
    side, over the top, and down the vapor side.
    """
    n = len(x)
    split = n - 1 - cap_points        # index where the sides end and the cap starts

    # ---- 1. The two sides: piecewise fits of ln(v) against x ----
    liquid_model = fit_curve(x[:split + 1], vf[:split + 1])
    vapor_model = fit_curve(x[:split + 1], vg[:split + 1])
    x_liquid, v_liquid = curve_points(liquid_model)
    x_vapor, v_vapor = curve_points(vapor_model)

    # ---- 2. The cap: x as a quadratic in ln(v), using points from both sides ----
    ln_v_cap = []
    x_cap = []
    for i in range(split, n):          # liquid side, going up to the critical point
        ln_v_cap.append(np.log(vf[i]))
        x_cap.append(x[i])
    for i in range(split, n - 1):      # vapor side (critical point already added)
        ln_v_cap.append(np.log(vg[i]))
        x_cap.append(x[i])
    a, b, c = quadratic_fit(np.array(ln_v_cap), np.array(x_cap))

    # Evaluate the cap from where the liquid side ends to where the vapor side ends
    ln_v_values = np.linspace(np.log(v_liquid[-1]), np.log(v_vapor[-1]), 60)
    v_top = np.exp(ln_v_values)
    x_top = a * ln_v_values**2 + b * ln_v_values + c

    # ---- 3. Join: liquid side (bottom -> top), cap, vapor side (top -> bottom) ----
    v_list = []
    x_list = []
    for i in range(len(v_liquid)):
        v_list.append(v_liquid[i])
        x_list.append(x_liquid[i])
    for i in range(len(v_top)):
        v_list.append(v_top[i])
        x_list.append(x_top[i])
    for i in range(len(v_vapor) - 1, -1, -1):      # backwards: top -> bottom
        v_list.append(v_vapor[i])
        x_list.append(x_vapor[i])

    return np.array(v_list), np.array(x_list)


# ---------------------------------------------------------------
# Step 6: Isotherm (p-v) and isobar (T-v)
# ---------------------------------------------------------------

N_POINTS = 100   # points per part of each curve


def isotherm_pv(table, T1):
    """Return v and P arrays for the isotherm at temperature T1 (p-v diagram)."""
    P_lowest = table["temperature"]["P"][0]   # lowest pressure in the tables
    P_crit = table["P_crit"]

    v_list = []
    P_list = []

    if T1 < table["T_crit"]:
        P_sat = Psat(table, T1)
        vf = vf_at_T(table, T1)
        vg = vg_at_T(table, T1)

        # 1. Liquid part: liquid is almost incompressible, so v stays ≈ vf
        #    as P goes up. That's a vertical line from P_crit down to P_sat.
        for P in np.linspace(P_crit, P_sat, N_POINTS):
            v_list.append(vf)
            P_list.append(P)

        # 2. Flat part: inside the dome P stays at P_sat while v goes vf -> vg
        v_list.append(vg)
        P_list.append(P_sat)

        P_vapor_start = P_sat
    else:
        # Above the critical temperature there is no dome crossing:
        # the isotherm is all vapor.
        P_vapor_start = P_crit

    # 3. Vapor part: from where the vapor starts down to the lowest table pressure.
    #    Spread the points evenly in ln(P) so the low pressures (which are
    #    bunched up on the plot) still get enough points.
    for lnP in np.linspace(np.log(P_vapor_start), np.log(P_lowest), N_POINTS):
        P = np.exp(lnP)
        # exp(log(P)) can come back a hair off (round-off error, Week 5),
        # e.g. 220.9000000000001, which is "outside the table". Clamp it.
        if P > P_vapor_start:
            P = P_vapor_start
        if P < P_lowest:
            P = P_lowest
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

    # 1. Liquid part: compressed liquid has v ≈ vf at the same T,
    #    so this part follows the liquid side of the dome up to T_sat.
    for T in np.linspace(T_lowest, T_sat, N_POINTS):
        v_list.append(vf_at_T(table, T))
        T_list.append(T)

    # 2. Flat part: inside the dome T stays at T_sat while v goes vf -> vg
    v_list.append(vg_at_P(table, P1))
    T_list.append(T_sat)

    # 3. Vapor part: ideal-gas estimate from vg up to T_top
    for T in np.linspace(T_sat, T_top, N_POINTS):
        v_list.append(superheated_volume(table, P1, T))
        T_list.append(T)

    return np.array(v_list), np.array(T_list)


# ---------------------------------------------------------------
# Step 7: Plotting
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

    # 3. Isotherm for T1
    v_iso, P_iso = isotherm_pv(table, T1)
    plt.semilogx(v_iso, P_iso, 'm-', label=f'Isotherm T1 = {T1} °C')

    # 4. The point (P1, T1)
    plt.semilogx(v1, P1, 'mo', markersize=9, label='(P1, T1)')

    # 5. Labels, state of water, legend
    plt.xlabel('Specific volume v [m³/kg]')
    plt.ylabel('Pressure P [bar]')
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

    # 3. Isobar for P1, drawn up to a bit above T1 or the critical point
    if T1 > table["T_crit"]:
        T_top = 1.15 * T1
    else:
        T_top = 1.15 * table["T_crit"]
    v_bar, T_bar = isobar_tv(table, P1, T_top)
    plt.semilogx(v_bar, T_bar, 'm-', label=f'Isobar P1 = {P1} bar')

    # 4. The point (P1, T1)
    plt.semilogx(v1, T1, 'mo', markersize=9, label='(P1, T1)')

    # 5. Labels, state of water, legend
    plt.xlabel('Specific volume v [m³/kg]')
    plt.ylabel('Temperature T [°C]')
    plt.title(f'T-v diagram:  {state_name}')
    plt.legend()
    plt.grid(True)


def show_plots(table, P1, T1, state_name):
    """Create both plots side by side and show them."""
    v1 = specific_volume(table, P1, T1, state_name)

    plt.figure(figsize=(14, 6))

    plt.subplot(1, 2, 1)
    plot_pv(table, P1, T1, v1, state_name)

    plt.subplot(1, 2, 2)
    plot_tv(table, P1, T1, v1, state_name)

    plt.show()


# ---------------------------------------------------------------
# Step 8: Main program
# ---------------------------------------------------------------

def ask_number(prompt):
    """Keep asking until the user types a valid number."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a number.")


def main():
    # 1. Load the saturated-water tables (SI: °C, bar, m³/kg)
    table = load_table()

    P_min = table["temperature"]["P"][0]   # lowest pressure in the tables
    P_crit = table["P_crit"]
    T_min = table["temperature"]["T"][0]

    # 2. Pressure: must be inside the tables and below the critical point
    P1 = ask_number(f"Enter a pressure P1 [bar] ({P_min} to {P_crit}): ")
    while P1 < P_min or P1 >= P_crit:
        P1 = ask_number(f"Invalid. P1 must be from {P_min} up to (not including) {P_crit}: ")

    # 3. Temperature: can't be below the lowest table temperature
    T1 = ask_number(f"Enter a temperature T1 [°C] (at least {T_min}): ")
    while T1 < T_min:
        T1 = ask_number(f"Invalid. T1 must be at least {T_min}: ")

    # 4. Find the state of the water
    state_name = find_state(table, P1, T1)
    print("State of water:", state_name)

    # 5. Draw the p-v and T-v plots
    show_plots(table, P1, T1, state_name)


main()
