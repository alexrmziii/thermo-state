# Project Thermo State

Draws the vapor dome of water on a **p–v** and a **T–v** diagram.

The user enters a pressure p₁ and a temperature T₁ for water, in SI units (°C, bar, m³/kg).
The program then

1. plots the saturated-water table data points and a best-fit curve through them (the vapor dome),
2. draws the isotherm for T₁ on the p–v plot and the isobar for p₁ on the T–v plot,
3. marks the point (p₁, T₁) and displays the state of the water.

![Project sketch](docs/project_sketch.png)

## Setup

Requires Python 3.9+.

```
git clone https://github.com/<your-username>/thermo-state.git
cd thermo-state
pip install -r requirements.txt
python main.py
```

Run it from the repo root so it can find `data/sat_water_SI.csv`.

## How the state is decided

T₁ is compared with Tsat(p₁). If T₁ is within 0.1 °C of Tsat it counts as a saturated
liquid-vapor mixture; below that it is compressed liquid, above it superheated vapor.

## Fitting the dome

Each side of the dome is fit with quadratics of ln(v), 5 table points per piece. Near the
critical point, where v changes very fast, a separate cap is fit with T (or p) as a
quadratic of ln(v), using points from both sides.

## Project layout

| File | What goes in it |
|---|---|
| `main.py` | User input and the overall steps (run this) |
| `data.py` | Load the CSV table; interpolation, Tsat(p), Psat(T), vf and vg look-ups |
| `state.py` | State of water at (p₁, T₁) and the v used to place the point |
| `fitting.py` | Curve-fitting methods from class; the vapor-dome fit |
| `curves.py` | Isotherm (p–v) and isobar (T–v) |
| `plotting.py` | The two plots |
| `data/` | Saturated water tables as CSV (Moran, Tables A-2/A-3 and A-2E/A-3E) |

## Data

`data/sat_water_SI.csv` and `data/sat_water_English.csv` each hold the temperature
table and the pressure table; the `table` column says which one a row is from.
`vf` in the SI file is in m³/kg (the book prints vf × 10³). Values are as printed in
the book. The program currently only reads the SI file.

## Working together

- Make a branch for each task: `git checkout -b fitting`
- Commit, push (`git push -u origin fitting`), and open a Pull Request on GitHub.
- A teammate reviews, then merges. Before starting new work: `git checkout main` and `git pull`.
