# M1-standard COMSOL model notes

Model file:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/laser_lpbf_2d_standard_eta_kT.mph`

Purpose:

This is the upgraded 2D equivalent LPBF/single-track thermal conduction model for the `eta + k(T)` inversion workflow. It is intended as the paper-facing forward model, while the previous 10 mm x 2 mm model remains a basic debug benchmark.

Main settings:

- Geometry: 2D x-z domain, `Lx = 2.8 mm`, `Lz = 1.0 mm`
- Laser track: `x_start = 0.65 mm`, `x_end = 2.15 mm`, `scan_len = 1.5 mm`
- Laser: `P_laser = 150 W`, `eta = 0.40`, `r0 = 75 um`, `v_scan = 0.8 m/s`
- Time: `t_end = 4 ms`, output step `dt_out = 0.01 ms`
- Heat source: energy-normalized 2D Gaussian with effective thickness `b_eff = 1 mm`
- Material: 316L-like `rho`, known `Cp0`, bounded quadratic `k(T)`
- Boundaries: top laser plus convection/radiation, side convection, bottom fixed `T0`
- Mesh: medium setting with target `mesh_h_laser = r0/5`

COMSOL nodes to inspect:

- Parameters: LPBF geometry, laser, material, mesh, and time-step values
- Component 1 > Variables: `q_laser_2d`, `k_T`, `P_abs_check`, `P_norm_error`
- Boundary selections:
  - `TOP: laser + convection + radiation, boundary 3`
  - `BOTTOM: fixed base temperature, boundary 2`
  - `SIDES: convection cooling, boundaries 1 and 4`
- Study: `M1-standard transient study - NOT solved by MCP`
- Results:
  - `Temperature field T, after manual solve`
  - `Top-surface temperature profile, after manual solve`
  - `Heat input normalization: P_abs_check / etaP`

Important:

The model was created and saved without running the solver. Open it in COMSOL and click Compute manually when ready.
