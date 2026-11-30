"""Loads the saturated water tables and looks up values in them."""
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# gas constant of water vapor: bar*m^3/(kg*K) for SI, psia*ft^3/(lb*R) for Imperial
GAS_CONSTANT = {"SI": 0.004615, "Imperial": 0.5956}

# add this to get absolute temperature: C -> K, F -> R
T_CONVERSION = {"SI": 273.15, "Imperial": 459.67}


def load_table(units):
    """Returns T, P, vf and vg from the temperature table and the pressure table."""
    if units == "SI":
        df = pd.read_csv(DATA_DIR / "sat_water_SI.csv")
    else:
        df = pd.read_csv(DATA_DIR / "sat_water_English.csv")

    # only need the first 5 columns, the names have units in them so rename them
    df = df.iloc[:, 0:5]
    df.columns = ["table", "T", "P", "vf", "vg"]

    temp_rows = df[df["table"].isin(["A-2", "A-2E"])]
    pres_rows = df[df["table"].isin(["A-3", "A-3E"])]

    table = {
        "temperature": {},
        "pressure": {},
        "units": units,
        "R": GAS_CONSTANT[units],
        "T_conversion": T_CONVERSION[units],
    }
    for col in ["T", "P", "vf", "vg"]:
        table["temperature"][col] = temp_rows[col].to_numpy()
        table["pressure"][col] = pres_rows[col].to_numpy()

    # last row of the pressure table is the critical point
    table["T_crit"] = table["pressure"]["T"][-1]
    table["P_crit"] = table["pressure"]["P"][-1]
    table["v_crit"] = table["pressure"]["vf"][-1]

    return table


def linear_interpolation(x, x_data, y_data):
    """Finds y at x by drawing a straight line between the two table rows around x."""
    if x < x_data[0] or x > x_data[-1]:
        raise ValueError(f"{x} is outside the table range {x_data[0]} to {x_data[-1]}")

    for i in range(len(x_data) - 1):
        if x_data[i] <= x <= x_data[i + 1]:
            x0, x1 = x_data[i], x_data[i + 1]
            y0, y1 = y_data[i], y_data[i + 1]
            return y0 + (x - x0) / (x1 - x0) * (y1 - y0)


def Tsat(table, P):
    """Saturation temperature at pressure P.

    Uses the pressure table, but that table doesn't go as low as the temperature
    table, so very low pressures use the temperature table instead.
    """
    pres = table["pressure"]
    temp = table["temperature"]
    if P >= pres["P"][0]:
        return linear_interpolation(P, pres["P"], pres["T"])
    else:
        return linear_interpolation(P, temp["P"], temp["T"])


def Psat(table, T):
    """Saturation pressure at temperature T."""
    temp = table["temperature"]
    return linear_interpolation(T, temp["T"], temp["P"])


def vf_at_T(table, T):
    """Saturated liquid specific volume at temperature T."""
    temp = table["temperature"]
    return linear_interpolation(T, temp["T"], temp["vf"])


def vg_at_T(table, T):
    """Saturated vapor specific volume at temperature T."""
    temp = table["temperature"]
    return linear_interpolation(T, temp["T"], temp["vg"])
