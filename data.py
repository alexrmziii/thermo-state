import numpy as np
import pandas as pd


# ---------------------------------------------------------------
# Load the table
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
# Interpolation and saturation look-ups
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
