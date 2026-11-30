# Loads the saturated water tables and looks up values from them

import numpy as np
import pandas as pd


# ---------------------------------------------------------------
# Loads the thermo tables
# ---------------------------------------------------------------

# all the units for the SI and Imperial tables
UNITS = {
    "SI": {
        "file": "data/sat_water_SI.csv",
        "temp_table": "A-2", "press_table": "A-3",
        "T_col": "T_C", "P_col": "P_bar", "vf_col": "vf_m3_per_kg", "vg_col": "vg_m3_per_kg",
        "T": "°C", "P": "bar", "v": "m³/kg",
        "t_offset": 273.15,   # °C -> K
    },
    "Imperial": {
        "file": "data/sat_water_English.csv",
        "temp_table": "A-2E", "press_table": "A-3E",
        "T_col": "T_F", "P_col": "P_psia", "vf_col": "vf_ft3_per_lb", "vg_col": "vg_ft3_per_lb",
        "T": "°F", "P": "psia", "v": "ft³/lb",
        "t_offset": 459.67,   # °F -> °R
    },
}


def load_table(units="SI"):
    """Read the CSV file and split it into the temperature and pressure tables."""
    u = UNITS[units]
    values = pd.read_csv(u["file"])

    # lists for the temperature table (A-2)
    T_temp = []
    P_temp = []
    vf_temp = []
    vg_temp = []

    # lists for the pressure table (A-3)
    T_press = []
    P_press = []
    vf_press = []
    vg_press = []

    # put each row into the table it came from
    for x in range(len(values)):
        if values["table"][x] == u["temp_table"]:
            T_temp.append(values[u["T_col"]][x])
            P_temp.append(values[u["P_col"]][x])
            vf_temp.append(values[u["vf_col"]][x])
            vg_temp.append(values[u["vg_col"]][x])
        elif values["table"][x] == u["press_table"]:
            T_press.append(values[u["T_col"]][x])
            P_press.append(values[u["P_col"]][x])
            vf_press.append(values[u["vf_col"]][x])
            vg_press.append(values[u["vg_col"]][x])

    # dictionary with all table values
    table = {"temperature": {"T": np.array(T_temp), "P": np.array(P_temp), "vf": np.array(vf_temp), "vg": np.array(vg_temp)},
             "pressure": {"T": np.array(T_press), "P": np.array(P_press), "vf": np.array(vf_press), "vg": np.array(vg_press)}}

    # unit labels and absolute-temperature offset, used by state.py and plotting.py
    table["units"] = u

    # critical values (last row of the pressure table)
    table["T_crit"] = T_press[-1]
    table["P_crit"] = P_press[-1]
    table["v_crit"] = vf_press[-1]

    return table


# ---------------------------------------------------------------
# Interpolation and saturation look-ups
# ---------------------------------------------------------------

def linear_interpolation(x, x_data, y_data):
    """Find y at x by drawing a straight line between the two closest table rows."""
    # stop if x is not inside the table
    if x < x_data[0] or x > x_data[-1]:
        print(f"{x} is outside the table range")
        exit()

    # find the two rows x falls between, then interpolate
    for i in range(len(x_data) - 1):
        if x >= x_data[i] and x <= x_data[i + 1]:
            x_1 = x_data[i]
            x_2 = x_data[i + 1]
            y_1 = y_data[i]
            y_2 = y_data[i + 1]
            return (x - x_1) / (x_2 - x_1) * (y_2 - y_1) + y_1


def P_lookup(table, P, column):
    """Look up a column at pressure P.

    Uses the pressure table, but switches to the temperature table for
    pressures lower than the pressure table starts at.
    """
    if P >= table["pressure"]["P"][0]:
        return linear_interpolation(P, table["pressure"]["P"], table["pressure"][column])
    else:
        return linear_interpolation(P, table["temperature"]["P"], table["temperature"][column])


# Small look-up functions used by state.py and curves.py

def Tsat(table, P):
    # saturation temperature at pressure P
    return P_lookup(table, P, "T")


def Psat(table, T):
    # saturation pressure at temperature T
    return linear_interpolation(T, table["temperature"]["T"], table["temperature"]["P"])


def vf_at_P(table, P):
    # saturated liquid volume at pressure P
    return P_lookup(table, P, "vf")


def vg_at_P(table, P):
    # saturated vapor volume at pressure P
    return P_lookup(table, P, "vg")


def vf_at_T(table, T):
    # saturated liquid volume at temperature T
    return linear_interpolation(T, table["temperature"]["T"], table["temperature"]["vf"])


def vg_at_T(table, T):
    # saturated vapor volume at temperature T
    return linear_interpolation(T, table["temperature"]["T"], table["temperature"]["vg"])
