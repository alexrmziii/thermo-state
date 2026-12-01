# Project Thermo State
# Asks for a pressure and temperature of water, finds its state,
# and draws the p-v and T-v diagrams.
# Run with:  python main.py

from data import load_table
from state import find_state, saturated
from plotting import show_plots

# ---------------------------------------------------------------
# Main program
# ---------------------------------------------------------------

def ask_number(prompt):
    # asks until the user types a valid number
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a number.")


def ask_units():
    # asks until the user picks SI or Imperial
    while True:
        choice = input("Units? Enter SI or Imperial: ").strip().lower()
        if choice == "si":
            return "SI"
        if choice == "imperial":
            return "Imperial"
        print("Please enter SI or Imperial.")


def main():
    # 1. loads the saturated-water tables in the chosen units
    #    SI: °C, bar, m^3/kg    Imperial: °F, psia, ft^3/lb
    table = load_table(ask_units())
    u = table["units"]

    P_min = table["temperature"]["P"][0]   # lowest pressure in the tables
    P_crit = table["P_crit"]
    T_min = table["temperature"]["T"][0]

    # 2. pressure: must be inside the tables and below the critical point
    P1 = ask_number(f"Enter a pressure P1 [{u['P']}] ({P_min} to {P_crit}): ")
    while P1 < P_min or P1 >= P_crit:
        P1 = ask_number(f"Invalid. P1 must be from {P_min} up to (not including) {P_crit}: ")

    # 3. temperature: can't be below the lowest table temperature
    T1 = ask_number(f"Enter a temperature T1 [{u['T']}] (at least {T_min}): ")
    while T1 < T_min:
        T1 = ask_number(f"Invalid. T1 must be at least {T_min}: ")

    # 4. finds the state of the water
    state_name = find_state(table, P1, T1)
    print("State of water:", state_name)

    x = None
    if state_name == saturated:
        x = ask_number("Enter the quality x (0 to 1): ")
        while x < 0 or x > 1:
            x = ask_number("Invalid input. x must be from 0 to 1: ")

    # 5. draws the p-v and T-v plots
    show_plots(table, P1, T1, state_name, x)


if __name__ == "__main__":
    main()
