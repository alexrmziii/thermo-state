"""Project Thermo State: draws the vapor dome of water for a given p and T.

Run with:  python main.py
"""
from thermo_state.data import load_table, Psat
from thermo_state.plotting import show_plots
from thermo_state.state import SATURATED, find_state, specific_volume

UNIT_LABELS = {
    "SI": {"T": "°C", "P": "bar"},
    "Imperial": {"T": "°F", "P": "psia"},
}


def ask_units():
    answer = input("Which units are you using? (SI/Imperial): ").strip().lower()
    while answer not in ["si", "imperial"]:
        answer = input("Please type SI or Imperial: ").strip().lower()

    if answer == "si":
        return "SI"
    else:
        return "Imperial"


def ask_value(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a number.")


def ask_quality():
    while True:
        x = ask_value("Water is a saturated mixture. Enter a quality x (0 to 1): ")
        if 0 <= x <= 1:
            return x
        print("Quality has to be between 0 and 1.")


def main():
    # 1. user input
    units = ask_units()
    labels = UNIT_LABELS[units]
    P1 = ask_value(f"Enter a pressure P1 [{labels['P']}]: ")
    T1 = ask_value(f"Enter a temperature T1 [{labels['T']}]: ")

    # 2. load the table for those units
    table = load_table(units)

    # 3. state of the water
    try:
        state = find_state(table, P1, T1)
    except ValueError as error:
        print(error)
        return
    print("State of water:", state)

    # inside the dome P and T aren't independent, so we need the quality too.
    # T1 can be up to 1% off Tsat, so plot at Psat(T1) to keep the point on the isotherm
    x = None
    P_plot = P1
    if state == SATURATED:
        x = ask_quality()
        P_plot = Psat(table, T1)
        print(f"Using p = {P_plot:.4g} {labels['P']} (saturation pressure at T1)")

    v1 = specific_volume(table, P1, T1, state, x)
    print(f"Specific volume v1 = {v1:.4g}")

    # 4. plots
    show_plots(table, P_plot, T1, v1, state)


if __name__ == "__main__":
    main()
