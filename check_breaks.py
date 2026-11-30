"""Finds the best break points for the piecewise dome fit.

Run with:  python check_breaks.py

For every way of picking the breaks from the table values, it fits the dome
and finds the worst mismatch, which is the bigger of:
    - the error between the fit and a table point (in % of v)
    - the jump where two pieces meet at a break (in % of v)
Then it prints the breaks with the smallest worst mismatch.
Takes a minute or two since it tries tens of thousands of combinations.
"""
from itertools import combinations
import numpy as np

from thermo_state.data import load_table
from thermo_state.fitting import fit_curve, evaluate_curve
from thermo_state.plotting import BREAKS

N_BREAKS = 3
MIN_POINTS = 3      # a quadratic needs at least 3 points in each piece


def piece_value(piece, x, log_x):
    """v from one piece (even if x isn't in its range), used to find jumps."""
    a, b, c = piece[2], piece[3], piece[4]
    if log_x:
        x = np.log(x)
    return np.exp(a * x**2 + b * x + c)


def worst_mismatch(x, vf, vg, breaks, log_x):
    """Worst % error or % jump for both sides of the dome."""
    worst = 0
    for v in [vf, vg]:
        pieces = fit_curve(x, v, breaks, log_x)

        # error at each table point
        for xi, vi in zip(x, v):
            error = abs(evaluate_curve(pieces, xi, log_x) / vi - 1)
            worst = max(worst, error)

        # jump at each break (end of one piece vs start of the next)
        for i in range(len(breaks)):
            v_left = piece_value(pieces[i], breaks[i], log_x)
            v_right = piece_value(pieces[i + 1], breaks[i], log_x)
            worst = max(worst, abs(v_left / v_right - 1))

    return worst * 100


def best_breaks(x, vf, vg, log_x):
    n = len(x)
    best_score = None
    best = None

    # breaks are picked by their row number in the table
    for rows in combinations(range(1, n - 1), N_BREAKS):
        # every piece needs MIN_POINTS rows (the break row counts for both sides)
        edges = [0] + list(rows) + [n - 1]
        too_small = False
        for i in range(len(edges) - 1):
            if edges[i + 1] - edges[i] + 1 < MIN_POINTS:
                too_small = True
        if too_small:
            continue

        breaks = [float(x[r]) for r in rows]
        score = worst_mismatch(x, vf, vg, breaks, log_x)
        if best_score is None or score < best_score:
            best_score = score
            best = breaks

    return best, best_score


def main():
    for units in ["SI", "Imperial"]:
        table = load_table(units)
        # p-v dome is fit against ln(P), T-v dome against T
        for name, tab, log_x in [("P", table["pressure"], True), ("T", table["temperature"], False)]:
            x, vf, vg = tab[name], tab["vf"], tab["vg"]

            current = BREAKS[units][name]
            current_score = worst_mismatch(x, vf, vg, current, log_x)
            best, best_score = best_breaks(x, vf, vg, log_x)

            print(f"{units} {name}:")
            print(f"    breaks in plotting.py: {current}  worst mismatch {current_score:.2f}%")
            print(f"    best breaks found:     {best}  worst mismatch {best_score:.2f}%")


if __name__ == "__main__":
    main()
