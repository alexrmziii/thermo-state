# Project Thermo State

Draws the vapor dome of water on a **p–v** and a **T–v** diagram.

The user picks **SI** (°C, bar, m³/kg) or **English** (°F, psia, ft³/lb) units, then enters a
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
git clone https://github.com/alexrmziii/thermo-state.git
cd thermo-state
pip install -r requirements.txt
python main.py
```

## Units

The first prompt picks the unit system. Everything after that (prompts, limits, plot labels)
uses the chosen units.

| | SI | English |
|---|---|---|
| Type at the prompt | `SI` | `English` |
| Temperature T | °C | °F |
| Pressure p | bar | psia |
| Specific volume v | m³/kg | ft³/lb |
| Absolute temperature (ideal-gas estimate) | K = °C + 273.15 | °R = °F + 459.67 |
| Data file | `data/sat_water_SI.csv` | `data/sat_water_English.csv` |
| Book tables | A-2 (temperature), A-3 (pressure) | A-2E (temperature), A-3E (pressure) |
| Lowest table point | 0.01 °C, 0.00611 bar | 32 °F, 0.0886 psia |
| Critical point | 374.1 °C, 220.9 bar | 705.44 °F, 3203.6 psia |

All the unit-specific settings live in the `UNITS` dictionary in `data.py`, so the rest of
the code works the same for both systems.

## Example runs

| State | SI input (p₁, T₁) | English input (p₁, T₁) |
|---|---|---|
| Compressed liquid | 10 bar, 150 °C | 100 psia, 300 °F |
| Saturated liquid-vapor (then enter x, e.g. 0.5) | 10 bar, 179.9 °C | 100 psia, 327.86 °F |
| Superheated vapor | 10 bar, 250 °C | 100 psia, 400 °F |

## Input checks

Every input is asked again until it is valid:

| Input | Rule | SI | English |
|---|---|---|---|
| Units | `SI` or `English`, any capitalization | | |
| p₁ | a number from the lowest table pressure up to (not including) the critical pressure | 0.00611 to 220.9 bar | 0.0886 to 3203.6 psia |
| T₁ | a number no lower than the lowest table temperature | at least 0.01 °C | at least 32 °F |
| x | a number from 0 to 1 (only asked when saturated) | | |

## How the state is decided

T₁ is compared with Tsat(p₁), found by linear interpolation in the tables. If T₁ is within
0.2° of Tsat (0.2 °C in SI, 0.2 °F in English) it counts as a saturated liquid-vapor mixture;
below that it is compressed liquid, above it superheated vapor.

## Placing the point

The plots need the specific volume v at (p₁, T₁):

- **Compressed liquid:** liquid is almost incompressible, so v ≈ vf(T₁).
- **Saturated:** v = vf + x(vg − vf), using the quality the user enters.
- **Superheated:** the tables only cover saturation, so the vapor is treated as an ideal gas.
  At constant pressure, v grows with absolute temperature: v = vg(p₁) · T_abs / Tsat_abs
  (K for SI, °R for English). Checks against the superheated tables:

  | | Input | Estimate | Table |
  |---|---|---|---|
  | SI | 1.5 bar, 200 °C | 1.426 m³/kg | 1.444 m³/kg |
  | English | 14.7 psia, 300 °F | 30.30 ft³/lb | 30.52 ft³/lb |

## Fitting the dome

Each side of the dome (vf and vg) is fit separately with a piecewise least-squares
quadratic of ln(v), 5 table rows per piece. Fitting ln(v) instead of v works much better
because v changes by a factor of about 200,000 across the table. The same fit is used for
both unit systems. Largest error at a table row:

| | Away from the critical point | Last few rows near the critical point |
|---|---|---|
| SI | about 3% | up to about 9% |
| English | about 2% | up to about 10% |

Near the critical point v changes almost vertically, which a quadratic can't follow exactly.

The v-axis on both plots is logarithmic so the whole dome is visible.

## Project layout

| File | What goes in it |
|---|---|
| `main.py` | User input, input checks, and the overall steps (run this) |
| `data.py` | Load the CSV table in SI or English units; interpolation, Tsat(p), Psat(T), vf and vg look-ups |
| `state.py` | State of water at (p₁, T₁) and the v used to place the point |
| `fitting.py` | Curve-fitting methods from class; the vapor-dome fit |
| `curves.py` | Isotherm (p–v) and isobar (T–v) |
| `plotting.py` | The two plots |
| `data/` | Saturated water tables as CSV (Moran, Tables A-2/A-3 and A-2E/A-3E) |

## Data

`data/sat_water_SI.csv` and `data/sat_water_English.csv` each hold the temperature
table and the pressure table; the `table` column says which one a row is from
(A-2/A-3 in the SI file, A-2E/A-3E in the English file). Both files have the same
columns with unit suffixes:

| SI column | English column |
|---|---|
| `T_C` | `T_F` |
| `P_bar` | `P_psia` |
| `vf_m3_per_kg`, `vg_m3_per_kg` | `vf_ft3_per_lb`, `vg_ft3_per_lb` |

`vf` in the SI file is in m³/kg (the book prints vf × 10³). Values are as printed in
the book, except the critical-point rows: the book's temperature and pressure tables round
the critical point differently (374.14 °C vs 374.1 °C; 705.4 °F, 3204 psia vs 705.44 °F,
3203.6 psia), so the last row of both tables uses the pressure-table values. Otherwise an
input just below the critical point would fall between the two tables and crash the look-ups.
The last English row also has vg = vf = 0.05053 ft³/lb (at the critical point they are equal).

## Limitations

- Superheated volumes use an ideal-gas estimate, not superheated tables (about 1% off at
  1.5 bar, 200 °C and 14.7 psia, 300 °F; less accurate at high pressure).
- The saturated state needs T₁ within 0.2° of Tsat. The same 0.2 is used for °C and °F,
  so it is a little stricter in English (0.2 °F ≈ 0.11 °C).
- The dome fit is least accurate right at the critical point.

## Working together

- Make a branch for each task: `git checkout -b fitting`
- Commit, push (`git push -u origin fitting`), and open a Pull Request on GitHub.
- A teammate reviews, then merges. Before starting new work: `git checkout main` and `git pull`.
