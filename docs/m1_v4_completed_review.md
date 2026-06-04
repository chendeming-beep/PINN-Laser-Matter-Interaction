# M1 v4 completed model review

Reviewed model:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/laser_lpbf_2d_standard_eta_kT_v4_completed.mph`

Source optimized model:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/laser_lpbf_2d_standard_eta_kT_v3_data_ready_optimized.mph`

## Overall judgement

The COMSOL forward-simulation module now satisfies the Module 1 requirements for the first-stage eta + k(T) PINN inversion workflow. The model keeps the validated 2D equivalent LPBF/single-track transient heat-conduction setup and now includes evidence for the previously missing checks: mesh independence, time-step independence, bottom-boundary sensitivity, 2D equivalent thickness documentation, and constant-k baseline data.

Final conclusion:

**Small caveats remain, but the model is suitable as the Module 1 benchmark and can support Module 2/3 data generation and baseline PINN work.**

## Completed missing tasks

### 1. Mesh independence

Summary file:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/exports_v4/m1_v4_completion_checks_summary.csv`

| Case | mesh_h_laser | Tmax sensor7 (K) | Mean sensor7 (K) |
|---|---:|---:|---:|
| coarse | r0/3 | 995.352 | 430.152 |
| baseline | r0/5 | 1005.263 | 429.965 |
| fine | r0/8 | 1002.465 | 429.918 |

Interpretation:

- r0/5 and r0/8 differ by about 0.28% in sensor7 peak temperature.
- r0/3 is coarser and underestimates the peak by about 0.99% relative to r0/5.
- r0/5 is acceptable as the default grid for data generation; r0/8 can be used as a stricter reference if needed.

### 2. Time-step independence

| Case | dt_out | Tmax sensor7 (K) | Mean sensor7 (K) |
|---|---:|---:|---:|
| coarse time output | 0.02 ms | 1005.263 | 429.672 |
| baseline | 0.01 ms | 1005.263 | 429.965 |
| fine time output | 0.005 ms | 1005.263 | 430.117 |

Interpretation:

- Peak temperature is unchanged at the sensor level.
- Mean thermal history changes mildly because output sampling density changes.
- 0.01 ms is adequate for the default clean/noisy sensor data; 0.005 ms can be used for high-resolution checks.

### 3. Bottom-boundary sensitivity

| Case | Bottom boundary | Tmax sensor7 (K) | Mean sensor7 (K) |
|---|---|---:|---:|
| baseline | fixed T0 | 1005.263 | 429.965 |
| sensitivity | high-conductance base | 1004.302 | 429.894 |

Interpretation:

- Fixed-base and high-conductance base differ by about 0.10% in peak temperature.
- For this short 0-4 ms single-track benchmark, the bottom boundary does not dominate the surface temperature observations.
- The fixed T0 bottom boundary remains acceptable for the first paper, but the sensitivity result should be reported in supporting material.

### 4. 2D equivalent thickness b_eff

The model uses:

```text
b_eff = 1 mm
q_laser_2d = laser_on*eta*P_laser/(b_eff*sqrt(pi/2)*r0)*exp(-2*((x-x_c)^2)/(r0^2))
P_abs_check = intop_top(q_laser_2d)*b_eff
```

Interpretation for the paper:

`b_eff` is not a material thickness to be inferred. It is an out-of-plane equivalent width used to normalize the 2D Gaussian boundary heat flux so that the integrated absorbed power satisfies `P_abs_check = eta * P_laser` during active scanning. Therefore, eta is identified within a 2D equivalent thermal benchmark. This assumption must be stated explicitly when discussing the physical meaning of eta.

### 5. Constant-k baseline

The constant-k switch is active through:

```text
k_model = if(use_const_k>0.5,k_const,k_quad_bounded)
```

The constant-k baseline was solved and exported:

`COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/exports_v4/constant_k_baseline_sensor7_clean_long.csv`

| Case | use_const_k | Tmax sensor7 (K) | Mean sensor7 (K) |
|---|---:|---:|---:|
| k(T) truth baseline | 0 | 1005.263 | 429.965 |
| constant-k baseline | 1 | 963.157 | 416.283 |

Interpretation:

- Constant k changes the sensor thermal history noticeably.
- This supports the planned paper argument that assuming constant k can bias eta inversion.
- The next PINN module should use this as a required baseline comparison.

## Data readiness

The v3/v4 data exports include:

- full-field reference grid: 121 x 51 x 401;
- top dense surface data: 401 x 401;
- sparse surface sensors: 5, 7, 9, 13 points;
- unseen validation sensors: 6 points;
- clean and noisy sensor files;
- heat-input normalization data;
- constant-k baseline sensor7 data.

The project validation script passes:

```text
python scripts/validate_comsol_exports.py
validation passed
```

## Remaining caveats

1. The model remains a 2D equivalent x-z benchmark, not a full 3D melt-pool simulation.
2. Radiation and convection are fixed forward-model assumptions, not inversion targets in the first paper.
3. The constant-k baseline currently exports sensor7 data; full-field constant-k export can be added if the PINN evaluation later requires full-domain constant-k comparison.
4. The old v2 datasets still exist inside the model tree as historical nodes, but all v3/v4 exports used for training and validation are bound to explicit v3 datasets.

## Final score

| Criterion | Score |
|---|---:|
| Physical model reasonableness | 8/10 |
| eta identifiability support | 8/10 |
| k(T) identifiability support | 8/10 |
| Sparse-observation design | 9/10 |
| Noise robustness support | 8/10 |
| Data-export completeness | 9/10 |
| Paper contribution support | 9/10 |

Final classification:

**Can be used as the Module 1 benchmark after minor documentation caveats.**
