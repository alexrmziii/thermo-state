"""Curve fitting from class, used to draw the "best fit" vapor dome.

v changes by a lot (1000x) across the dome, so we fit ln(v) instead of v.
One quadratic can't follow the whole side of the dome, so the data is split
into pieces at the "breaks" and each piece gets its own quadratic.
"""
import numpy as np


def quadratic_fit(x, y):
    """Least squares fit of y = a*x^2 + b*x + c (normal equations from class)."""
    n = len(x)
    A = np.array([
        [np.sum(x**4), np.sum(x**3), np.sum(x**2)],
        [np.sum(x**3), np.sum(x**2), np.sum(x)],
        [np.sum(x**2), np.sum(x),    n],
    ])
    b = np.array([np.sum(x**2 * y), np.sum(x * y), np.sum(y)])
    a, b, c = np.linalg.solve(A, b)
    return a, b, c


def fit_curve(x, v, breaks, log_x = False):
    """Piecewise quadratic fit of ln(v) against x (or ln(x) if log_x is True).

    x has to be sorted from low to high.
    breaks: x values where one piece ends and the next one starts.
    Returns a list of pieces, each one is [x_low, x_high, a, b, c].
    """
    edges = [x[0]] + list(breaks) + [x[-1]]
    pieces = []

    for i in range(len(edges) - 1):
        x_low = edges[i]
        x_high = edges[i + 1]

        # points on the break are used by both pieces so they meet up better
        in_piece = (x >= x_low) & (x <= x_high)
        X = x[in_piece]
        if log_x:
            X = np.log(X)

        a, b, c = quadratic_fit(X, np.log(v[in_piece]))
        pieces.append([x_low, x_high, a, b, c])

    return pieces


def evaluate_curve(pieces, x, log_x = False):
    """v from the fitted curve at one value of x."""
    # find which piece x is in (anything past the end uses the last piece)
    for piece in pieces:
        if x <= piece[1]:
            break

    a, b, c = piece[2], piece[3], piece[4]
    if log_x:
        x = np.log(x)
    return np.exp(a * x**2 + b * x + c)


def fit_dome(x, vf, vg, breaks, v_crit, log_x = False, n = 300):
    """Fits both sides of the dome and returns one curve going up the liquid
    side and back down the vapor side.

    x is P (for the p-v plot) or T (for the T-v plot).
    """
    liquid = fit_curve(x, vf, breaks, log_x)
    vapor = fit_curve(x, vg, breaks, log_x)

    # pressure covers a huge range so space those points out evenly on a log scale
    if log_x:
        x_new = np.geomspace(x[0], x[-1], n)
    else:
        x_new = np.linspace(x[0], x[-1], n)

    v_liquid = []
    v_vapor = []
    for xi in x_new:
        v_liquid.append(evaluate_curve(liquid, xi, log_x))
        v_vapor.append(evaluate_curve(vapor, xi, log_x))

    # make both sides meet exactly at the critical point
    v_liquid[-1] = v_crit
    v_vapor[-1] = v_crit

    # liquid side going up, then vapor side going back down
    v_curve = np.concatenate([v_liquid, v_vapor[::-1]])
    x_curve = np.concatenate([x_new, x_new[::-1]])

    return v_curve, x_curve
