import numpy as np

def quadratic_fit(x, y):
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
        [x2_sum, x_sum, n]])
    b_vec = np.array([x2y_sum, xy_sum, y_sum])

    # Solve for a, b, c
    coeffs = np.linalg.solve(Amat, b_vec)
    return coeffs[0], coeffs[1], coeffs[2]


def fit_curve(x, v, points_per_piece=5):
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

        a, b, c = quadratic_fit(x[first:end + 1], v[first:end + 1])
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
            return a * x_new**2 + b * x_new + c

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
