# M1-standard-clean model validation

Validated model:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/laser_lpbf_2d_standard_eta_kT_clean.mph`

Builder script:

`scripts/build_m1_standard_clean.py`

## Reason for clean rebuild

The original M1-standard file

`laser_lpbf_2d_standard_eta_kT.mph`

failed to load in COMSOL 6.4 through MPh/MCP with:

```text
初始化物理场接口失败
```

Static inspection showed unwanted radiation/obsolete/tissue-related internal fields, such as `incidentradiation_disc`, `discontinuousdamagedtissueindicator_disc`, and obsolete radiation property nodes.

The clean model keeps the M1-standard geometry, LPBF-scale parameters, normalized Gaussian heat input, bounded quadratic `k(T)`, convection/radiation heat loss, mesh target, study, and export nodes, but expresses heat conduction through COMSOL core `CoefficientFormPDE` instead of the unstable `HeatTransfer` interface.

## Key model settings

- Geometry: `Lx = 2.8 mm`, `Lz = 1.0 mm`
- Track: `x_start = 0.65 mm`, `x_end = 2.15 mm`, `scan_len = 1.5 mm`
- Laser: `P_laser = 150 W`, `eta = 0.40`, `r0 = 75 um`, `v_scan = 0.8 m/s`
- Time: `t_end = 4 ms`, `dt_out = 0.01 ms`
- Material: 316L-like `rho`, `Cp0`, bounded quadratic `k(T)`
- Top boundary: normalized laser input plus algebraic convection/radiation loss
- Side boundaries: convection loss
- Bottom boundary: fixed `T0` through PDE Dirichlet boundary
- Mesh target: `mesh_h_laser = r0/5`

## Verification results

The clean model loads successfully in COMSOL 6.4 through MPh:

```text
loaded laser_lpbf_2d_standard_eta_kT_clean 6.4
params 26
physics ['M1-standard clean coefficient-form heat equation']
studies ['M1-standard clean transient study - manual compute']
exports ['Full-field T//k//q export after manual solve', 'Heat input normalization export after manual solve']
```

Full 0-4 ms transient solve succeeded:

```text
solved_seconds 9.12
T_last_minmax 293.15 398.142 K
```

Heat-input normalization during active scanning:

| Inner index | P_abs_check (W) | P_target_abs (W) | P_norm_error | Tmax (K) |
|---:|---:|---:|---:|---:|
| 1 | 60.000000 | 60.000000 | 1.18e-16 | 293.95 |
| 50 | 60.000000 | 60.000000 | -4.74e-16 | 978.97 |
| 100 | 60.000000 | 60.000000 | 2.37e-16 | 975.78 |
| 150 | 60.000000 | 60.000000 | -1.18e-16 | 977.27 |
| 187 | 60.000000 | 60.000000 | 3.55e-16 | 948.85 |
| 200 | 0.000000 | 60.000000 | -1.00 | 608.50 |
| 300 | 0.000000 | 60.000000 | -1.00 | 433.15 |
| 400 | 0.000000 | 60.000000 | -1.00 | 398.35 |

Interpretation:

- During active scanning, `P_abs_check` matches `eta*P_laser = 60 W` to numerical precision.
- After the scan ends, `laser_on` switches off, so `P_abs_check = 0` and `P_norm_error = -1` are expected.
- The temperature field remains physically bounded; the final field cools to `293.15-398 K`.

## Current status

The clean model satisfies the current M1-standard forward-model requirements as a stable, paper-facing 2D equivalent LPBF/single-track thermal conduction benchmark for later `eta + k(T)` PINN inversion.

Next recommended checks before data generation:

- Run mesh independence: `r0/3`, `r0/5`, `r0/8`.
- Run time-step independence: `0.02 ms`, `0.01 ms`, `0.005 ms`.
- Export full-field and top-surface temperature data for Module 2.
