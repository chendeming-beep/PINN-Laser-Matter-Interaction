# M1-standard v2 data-ready model validation

Validated model:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/laser_lpbf_2d_standard_eta_kT_v2_data_ready.mph`

Builder script:

`scripts/build_m1_standard_v2_data_ready.py`

Previous baseline retained:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/laser_lpbf_2d_standard_eta_kT_clean.mph`

## Purpose

This v2 model is the data-ready successor of the clean M1-standard model. It keeps the validated 2D equivalent LPBF/single-track transient heat-conduction benchmark, while adding the minimum model-side support needed by Module 2 and Module 3:

- sparse top-surface sensor datasets;
- unseen top-surface validation sensor dataset;
- dense top-surface line dataset;
- full-field `x/z/t/T/k/q` export;
- heat-input normalization export;
- constant-k baseline switch for later comparison with the temperature-dependent `k(T)` truth model.

## Key settings retained from v1 clean

- Geometry: `Lx = 2.8 mm`, `Lz = 1.0 mm`.
- Track: `x_start = 0.65 mm`, `x_end = 2.15 mm`, `scan_len = 1.5 mm`.
- Laser: `P_laser = 150 W`, `eta = 0.40`, `r0 = 75 um`, `v_scan = 0.8 m/s`.
- Time: `t_end = 4 ms`, `dt_out = 0.01 ms`.
- Thermal model: coefficient-form PDE with `da = rho*Cp_T`, `c = k_model`, `f = 0`.
- Boundary conditions: top normalized laser input plus convection/radiation, side convection, bottom fixed `T0`.
- Heat-input check: `P_abs_check = intop_top(q_laser_2d)*b_eff`.

## v2 additions

### Conductivity benchmark switch

The model now uses:

```text
k_model = if(use_const_k>0.5,k_const,k_quad_bounded)
```

Default:

```text
use_const_k = 0
```

This preserves the temperature-dependent truth model. Setting `use_const_k = 1` enables the constant-k baseline without rebuilding the geometry or physics.

### Data-ready datasets

The model includes three result datasets:

- `Top-surface sparse sensors, 7 points`
- `Top-surface unseen validation sensors, 6 points`
- `Top-surface dense line, x from 0 to Lx`

The COMSOL coordinate `y` is explicitly mapped to physical depth coordinate `z` through:

```text
z_phys = y
```

### Data exports

The model includes five export nodes:

- `Full-field x//z//t//T//k//q export after manual solve`
- `Heat input normalization export after manual solve`
- `Clean sparse top sensors, 7 points`
- `Clean unseen top sensors, 6 points`
- `Clean dense top-surface line`

Default export directory:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/exports`

## Verification performed

The model was loaded successfully in COMSOL 6.4 through MCP:

```text
model: laser_lpbf_2d_standard_eta_kT_v2_data_ready
parameters: 31
datasets: 3
exports: 5
physics: M1 v2 coefficient-form heat equation
study: M1 v2 transient study - manual compute
```

Full transient solve completed successfully.

Heat-input normalization after solve:

```text
P_abs_check = 60.00000000000001 W
P_norm_error = 1.1842378929335003e-16
```

The following export nodes were tested and completed:

- `Clean sparse top sensors, 7 points`
- `Clean dense top-surface line`
- `Heat input normalization export after manual solve`

## Remaining required checks

Before using this model as the final Module 2 data generator, still run:

- mesh independence: `mesh_h_laser = r0/3`, `r0/5`, `r0/8`;
- time-step independence: `dt_out = 0.02 ms`, `0.01 ms`, `0.005 ms`;
- bottom boundary sensitivity: fixed `T0` vs high-conductance base;
- `b_eff` sensitivity or explicit paper explanation that `eta` is identified in a 2D equivalent model;
- scripted noisy sensor data generation outside COMSOL.

## Status

The v2 data-ready model is suitable as the next Module 1 baseline for Module 2 data-interface development. It should replace the clean v1 model for future data export work, while v1 remains as the stable minimal forward-model reference.
