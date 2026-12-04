import numpy as np

def quadratic_fit(x, y):
    # from lecture
    n = len(x)

    # summations
    x4_sum = np.sum(x**4)
    x3_sum = np.sum(x**3)
    x2_sum = np.sum(x**2)
    x_sum = np.sum(x)
    x2y_sum = np.sum(x**2 * y)
    xy_sum = np.sum(x * y)
    y_sum = np.sum(y)

    # a matrix and b vector
    Amat = np.array([
        [x4_sum, x3_sum, x2_sum],
        [x3_sum, x2_sum, x_sum],
        [x2_sum, x_sum, n]])
    b_vec = np.array([x2y_sum, xy_sum, y_sum])

    # solve for a, b, c
    coeffs = np.linalg.solve(Amat, b_vec)
    return coeffs[0], coeffs[1], coeffs[2]


def fit_curve(x, v, points_per_piece = 5):
    # fits ln(v) instead of v, v changes a lot (almost 200000x) across the table,
    # but ln(v) changes smoothly, so the quadratics follow it much better
    ln_v = np.log(v)
    n = len(x)
    pieces = []

    start = 0
    while start < n - 1:
        end = start + points_per_piece - 1      # index of the last point in this piece
        if end > n - 1:                          # don't run past the end of the table
            end = n - 1

        # fits with points_per_piece points (the last piece borrows
        # some earlier points so it still has enough to fit a quadratic)
        first = end - points_per_piece + 1
        if first < 0:
            first = 0

        a, b, c = quadratic_fit(x[first:end + 1], ln_v[first:end + 1])
        pieces.append([x[start], x[end], a, b, c])

        start = end                              # next piece starts where this one ended

    return pieces


def evaluate_curve(model, x_new):
    # evaluates the fitted model at x_new
    for piece in model:
        x_start = piece[0]
        x_end = piece[1]
        if x_new >= x_start and x_new <= x_end:
            a = piece[2]
            b = piece[3]
            c = piece[4]
            return np.exp(a * x_new**2 + b * x_new + c)   # undo the ln to get v back

    raise ValueError(f"{x_new} is outside the fitted range")


def curve_points(model, points_per_piece=30):
    # returns smooth x and v arrays along the whole fitted curve (for plotting)
    x_list = []
    v_list = []
    for piece in model:
        x_values = np.linspace(piece[0], piece[1], points_per_piece)
        for x in x_values:
            x_list.append(x)
            v_list.append(evaluate_curve(model, x))
    return np.array(x_list), np.array(v_list)
