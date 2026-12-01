# Project Thermo State

Draws the vapor dome of water on a **p–v** and a **T–v** diagram.

The user picks **SI** (°C, bar, m³/kg) or **Imperial** (°F, psia, ft³/lb) units, then enters a
pressure p₁ and a temperature T₁ for water. The program then

1. finds the state of the water (compressed liquid, saturated liquid-vapor, or superheated vapor),
2. asks for the quality x if the water is saturated,
3. plots the saturated-water table data points and a best-fit curve through them (the vapor dome),
4. draws the isotherm for T₁ on the p–v plot and the isobar for p₁ on the T–v plot,
5. marks the point (p₁, T₁) and shows the state of the water on both plots.

![Project sketch](docs/project_sketch.png)

## Setup

Requires Python 3.9+.

```
git clone https://github.com/alexrmziii/thermo-state1.git
cd thermo-state1
pip install -r requirements.txt
python main.py
```

Run it from the repo root so it can find the CSV files in `data/`.

## Input checks

Every input is asked again until it is valid:

- units must be `SI` or `Imperial` (any capitalization),
- p₁ must be a number inside the tables and below the critical pressure (220.9 bar / 3203.6 psia),
- T₁ must be a number no lower than the lowest table temperature,
- x must be a number from 0 to 1.

## How the state is decided

T₁ is compared with Tsat(p₁), found by linear interpolation in the tables. If T₁ is within
0.1° of Tsat it counts as a saturated liquid-vapor mixture; below that it is compressed liquid,
above it superheated vapor.

## Placing the point

The plots need the specific volume v at (p₁, T₁):

- **Compressed liquid:** liquid is almost incompressible, so v ≈ vf(T₁).
- **Saturated:** v = vf + x(vg − vf), using the quality the user enters.
- **Superheated:** the tables only cover saturation, so the vapor is treated as an ideal gas.
  At constant pressure, v grows with absolute temperature: v = vg(p₁) · T_abs / Tsat_abs
  (K for SI, °R for Imperial).

## Fitting the dome

Each side of the dome (vf and vg) is fit separately with a piecewise least-squares
quadratic of ln(v), 5 table rows per piece. Fitting ln(v) instead of v works much better
because v changes by a factor of about 200,000 across the table. Away from the critical point
the fit is within about 3% of the table; in the last few rows near the critical point, where v
changes almost vertically, the error is up to about 10%.

The v-axis on both plots is logarithmic so the whole dome is visible.

## Project layout

| File | What goes in it |
|---|---|
| `main.py` | User input, input checks, and the overall steps (run this) |
| `data.py` | Load the CSV table in SI or Imperial units; interpolation, Tsat(p), Psat(T), vf and vg look-ups |
| `state.py` | State of water at (p₁, T₁) and the v used to place the point |
| `fitting.py` | Curve-fitting methods from class; the vapor-dome fit |
| `curves.py` | Isotherm (p–v) and isobar (T–v) |
| `plotting.py` | The two plots |
| `data/` | Saturated water tables as CSV (Moran, Tables A-2/A-3 and A-2E/A-3E) |

## Data

`data/sat_water_SI.csv` and `data/sat_water_English.csv` each hold the temperature
table and the pressure table; the `table` column says which one a row is from.
`vf` in the SI file is in m³/kg (the book prints vf × 10³). Values are as printed in
the book.

## Limitations

- Superheated volumes use an ideal-gas estimate, not superheated tables (about 1% off at
  1.5 bar, 200 °C; less accurate at high pressure).
- The saturated state needs T₁ within 0.1° of Tsat.
- The dome fit is least accurate right at the critical point.

## Working together

- Make a branch for each task: `git checkout -b fitting`
- Commit, push (`git push -u origin fitting`), and open a Pull Request on GitHub.
- A teammate reviews, then merges. Before starting new work: `git checkout main` and `git pull`.
