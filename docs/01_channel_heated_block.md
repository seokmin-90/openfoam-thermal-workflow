# Case 01: 2D Channel with Heated Wall Section

## Overview

Steady-state thermal-fluid benchmark of air flowing through a 2D rectangular channel (`L = 0.20 m`, `H = 0.02 m`) with a localized heating patch (`heated_wall`, `x = 0.08–0.12 m`) along the bottom boundary.

## Geometry & Mesh (`system/blockMeshDict`)

* Divided into three streamwise blocks (`40`, `30`, and `50` cells along `x`; `25` cells along `y`; `1` cell along `z` as `empty` for 2D).
* Boundary patches: `inlet`, `outlet`, `heated_wall`, `adiabatic_walls`, and `frontAndBack`.

## Physics & Boundary Conditions

* **Solver**: `buoyantSimpleFoam` (`steadyState`), `laminar` by default, constant `Cp = 1005 J/(kg·K)`, `mu = 1.85e-5 Pa·s`, `Pr = 0.71`.
* **Velocity (`0/U`)**: Uniform inlet velocity (`(1.0 0 0) m/s` by default), `zeroGradient` at outlet, `noSlip` on walls.
* **Pressure (`0/p_rgh`, `0/p`)**: Fixed outlet reference pressure (`101325 Pa`), `zeroGradient` on walls/inlet.
* **Temperature (`0/T`)**: Inlet `300 K`, `fixedHeatFlux` (`5000 W/m^2` by default) on `heated_wall`, `zeroGradient` (adiabatic) on `adiabatic_walls`.

## Controls & Automation

* **GUI (`gui/main_gui.py`)**: Updates `U_in`, `q''`, and `endTime`, then triggers `Allrun` or `Allclean` with live log streaming.
* **Parametric Sweep (`scripts/run_parametric.py`)**: Clones the base case under `results_parametric/<tag>/` across `(U_in, q'')` combinations and executes `Allclean` + `Allrun`.
* **Post-Processing (`scripts/post_process.py`)**: Parses `heatedWallStats`, `heatedWallMaxT`, and final initial residuals into `docs/parametric_summary.csv`.
