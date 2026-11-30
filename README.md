# Project Thermo State

Draws the vapor dome of water on a **p–v** and a **T–v** diagram.

At start-up the user picks SI (°C, bar, m³/kg) or Imperial (°F, psia, ft³/lb) units and
enters a pressure p₁ and a temperature T₁ for water. The program then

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

Run the tests with `python -m pytest`.

## How the state is decided

T₁ is compared with Tsat(p₁). If T₁ is within 1% of Tsat it counts as a saturated mixture
and the program asks for the quality x. The 1% is taken from absolute temperature (K or °R)
so SI and Imperial give the same answer. At 1 bar that's ±3.7 °C; at 14.696 psia it's ±6.7 °F.

## Picking the breaks for the dome fit

Each side of the dome is fit with quadratics of ln(v), one per piece. `python check_breaks.py`
tries every set of 3 breaks from the table values and keeps the one with the smallest worst
mismatch (fit error at a table point, or jump between pieces). The results are in `BREAKS`
in `plotting.py`:

| Table | Breaks | Worst mismatch |
|---|---|---|
| SI p-v | 15, 90, 190 bar | 1.5% |
| SI T-v | 85, 190, 340 °C | 3.1% |
| Imperial p-v | 200, 1300, 2750 psia | 1.5% |
| Imperial T-v | 212, 450, 680 °F | 4.5% |

With only 2 breaks the best we found was 4–12% off. Most of the error is near the critical
point, where v changes very fast, so the last piece needs to be short (3–4 table rows).

## Project layout

| File | What goes in it | Owner |
|---|---|---|
| `main.py` | User input and the overall steps | |
| `thermo_state/data.py` | Load the CSV tables; Tsat(p) and psat(T) | |
| `thermo_state/fitting.py` | Curve-fitting methods from class | |
| `thermo_state/state.py` | State of water at (p₁, T₁) | |
| `thermo_state/curves.py` | Isotherm and isobar | |
| `thermo_state/plotting.py` | The two plots | |
| `data/` | Saturated water tables as CSV (Moran, Tables A-2/A-3 and A-2E/A-3E) | |
| `check_breaks.py` | Search for the best dome-fit breaks | |
| `tests/` | Automated checks | |

## Data

`data/sat_water_SI.csv` and `data/sat_water_English.csv` each hold the temperature
table and the pressure table; the `table` column says which one a row is from.
`vf` in the SI file is in m³/kg (the book prints vf × 10³). Values are as printed in
the book.

## Working together

- Make a branch for each task: `git checkout -b fitting`
- Commit, push (`git push -u origin fitting`), and open a Pull Request on GitHub.
- A teammate reviews, then merges. Before starting new work: `git checkout main` and `git pull`.
