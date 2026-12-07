# OpenFOAM Thermal Workflow

Python GUI and automation scripts for running OpenFOAM thermal-fluid benchmark cases and analyzing parametric results.

## Repository Structure

* `cases/` — Benchmark thermal-fluid simulation cases (`0/`, `constant/`, `system/`, `Allrun`, `Allclean`)
  * `01_channel_heated_block/` — 2D channel forced convection with a localized heated wall section
* `gui/` — Tkinter-based GUI (`main_gui.py`) for parameter input, case execution, and log monitoring
* `scripts/` — Automation and post-processing scripts
  * `run_parametric.py` — Automated sweep over inlet velocity (`U_in`) and heat flux (`q''`)
  * `post_process.py` — Extracts heated-wall temperature statistics and initial residuals into `docs/parametric_summary.csv`
* `docs/` — Case descriptions, modeling assumptions, and summary outputs

## Quick Start

1. **Run a single case via GUI**
   ```bash
   python3 gui/main_gui.py
   ```
   Set `U_in`, `q''`, and `endTime`, apply them to the case dictionaries, and run `Allrun`.

2. **Run a parametric sweep**
   ```bash
   python3 scripts/run_parametric.py
   ```

3. **Summarize results**
   ```bash
   python3 scripts/post_process.py
   ```

## Planned Benchmark Cases

* `01_channel_heated_block` — 2D channel flow with heated wall section (current)
* `02_natural_convection_cavity` — Differentially heated cavity natural convection (planned)
* `03_pin_fin_heatsink` — Pin-fin heatsink thermal-hydraulic trade-off study (planned)
