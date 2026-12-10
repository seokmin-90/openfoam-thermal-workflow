Case 02-A: Semiconductor Cooling CFD

1. Project Objective

Develop a parametric CFD workflow to evaluate the forced-convection cooling performance of a simplified semiconductor heat sink using OpenFOAM.

The model will investigate the effects of heat generation, inlet air velocity, and heat sink fin spacing on thermal and aerodynamic performance.

2. Model Configuration

* Model type: 2D simplified cross-sectional model
* Flow type: Steady-state, incompressible, forced convection
* Working fluid: Air
* Heat source: Uniform prescribed heat flux on heated heat sink surfaces
* Heat sink: Simplified base plate with rectangular fins
* Thermal model: Fluid-only energy calculation with prescribed wall heat flux
* Gravity/buoyancy: Neglected in the initial forced-convection model

Note: Solid heat conduction is not included in this stage. It will be introduced in Case 02-B using conjugate heat transfer (CHT).

3. Design Parameters

Parameter	Symbol	Initial range
Inlet velocity	U_in	1, 2, 3, 4 m/s
Heat flux	q’’	5, 10, 15 kW/m²
Fin spacing	S	3, 5, 7 mm

The final parameter ranges will be checked against the selected geometry and mesh.

4. Key Performance Indicators

1. Maximum heat sink surface temperature
2. Average heated wall temperature
3. Outlet air temperature
4. Pressure drop across the heat sink
5. Temperature distribution
6. Air velocity distribution

5. Simulation Workflow

1. Generate geometry and mesh.
2. Configure air properties and boundary conditions.
3. Run steady-state CFD simulation.
4. Check residuals and convergence.
5. Extract temperature and pressure/velocity data.
6. Run parametric studies.
7. Export summary results to CSV.
8. Generate temperature contours and velocity visualizations.

6. Automation

Reuse the existing Tkinter GUI and Python parametric workflow where practical.

Expected user inputs:

* Inlet velocity
* Heat flux
* Fin spacing

Expected outputs:

* Case-specific result directory
* Summary CSV
* Temperature contour
* Velocity field
* Pressure drop comparison

7. Validation

* Mesh refinement study
* Mass conservation check
* Energy balance check
* Residual and convergence assessment
* Physical plausibility of temperature and pressure-drop trends

8. Future Development: Case 02-B

Extend the fluid-only model to a conjugate heat transfer model by introducing:

* Semiconductor die
* Package/substrate
* Thermal interface material (TIM)
* Heat sink solid region
* Coupled solid-fluid heat transfer

The objective is to evaluate the complete thermal resistance path from the semiconductor die to the cooling air.
