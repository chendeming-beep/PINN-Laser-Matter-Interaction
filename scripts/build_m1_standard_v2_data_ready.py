from __future__ import annotations

from pathlib import Path

import mph


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = (
    ROOT
    / "COMSOL_Multiphysics_MCP"
    / "comsol_models"
    / "laser_lpbf_2d_standard_eta_kT"
)
OUT = OUT_DIR / "laser_lpbf_2d_standard_eta_kT_v2_data_ready.mph"


def safe(label: str, func):
    try:
        return func()
    except Exception as exc:
        print(f"[warn] {label}: {exc}")
        return None


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "exports").mkdir(parents=True, exist_ok=True)

    client = mph.Client(cores=8)
    model = client.create("laser_lpbf_2d_standard_eta_kT_v2_data_ready")
    jm = model.java

    params = jm.param()
    parameter_values = {
        "model_version": ("2", "M1 standard data-ready version; clean v1 is retained"),
        "Lx": ("2.8[mm]", "2D x-z equivalent domain length, literature-scale single-track window"),
        "Lz": ("1.0[mm]", "2D x-z equivalent domain depth; COMSOL coordinate y maps to physical z"),
        "scan_len": ("1.5[mm]", "Laser scan distance"),
        "x_start": ("0.65[mm]", "Laser start location"),
        "x_end": ("2.15[mm]", "Laser end location"),
        "v_scan": ("0.8[m/s]", "LPBF-scale scan speed"),
        "t_scan": ("scan_len/v_scan", "Time required to traverse scan_len"),
        "t_end": ("4[ms]", "End time including post-scan cooling"),
        "dt_out": ("0.01[ms]", "Output time step"),
        "T0": ("293.15[K]", "Initial and fixed-base temperature"),
        "Tamb": ("293.15[K]", "Ambient temperature"),
        "rho": ("7800[kg/m^3]", "316L-like density, fixed in first-paper inversion"),
        "Cp0": ("500[J/(kg*K)]", "Known heat capacity, fixed in first-paper inversion"),
        "k_a0": ("16[W/(m*K)]", "k(T) quadratic constant term at T0"),
        "k_a1": ("1.15e-2[W/(m*K^2)]", "k(T) linear coefficient"),
        "k_a2": ("-1.0e-6[W/(m*K^3)]", "k(T) quadratic coefficient"),
        "k_min": ("12[W/(m*K)]", "Lower physical guard for k(T)"),
        "k_max": ("35[W/(m*K)]", "Upper physical guard for k(T)"),
        "k_const": ("22[W/(m*K)]", "Constant-k baseline value"),
        "use_const_k": ("0", "Set to 1 for constant-k baseline, 0 for temperature-dependent k(T)"),
        "eta": ("0.40", "Absorptivity to be inferred"),
        "P_laser": ("150[W]", "Known laser power"),
        "r0": ("75[um]", "Gaussian beam radius"),
        "b_eff": ("1[mm]", "Out-of-plane equivalent thickness for 2D energy normalization"),
        "h_top": ("20[W/(m^2*K)]", "Top convection coefficient, fixed in M1/M3 baseline"),
        "h_side": ("20[W/(m^2*K)]", "Side convection coefficient, fixed in M1/M3 baseline"),
        "h_base": ("2000[W/(m^2*K)]", "Fallback base heat-transfer coefficient if Dirichlet BC is unavailable"),
        "epsilon_rad": ("0.45", "Surface emissivity, fixed in first-paper inversion"),
        "sigma_sb_user": ("5.670374419e-8[W/(m^2*K^4)]", "Stefan-Boltzmann constant"),
        "mesh_h_laser": ("r0/5", "Medium mesh target near heat source"),
    }
    for name, (value, desc) in parameter_values.items():
        params.set(name, value, desc)

    comp = jm.component().create("comp1", True)
    geom = comp.geom().create("geom1", 2)
    geom.lengthUnit("m")
    rect = geom.feature().create("r1", "Rectangle")
    rect.label("2D equivalent substrate cross-section, x-z plane")
    rect.set("size", ["Lx", "Lz"])
    rect.set("pos", ["0", "0"])
    geom.run()

    # Rectangle from (0,0) with size Lx x Lz in COMSOL 6.4:
    # boundary 1 left, 2 bottom, 3 top, 4 right.
    sel_top = comp.selection().create("sel_top_laser_radiation", "Explicit")
    sel_top.label("TOP: laser + convection + algebraic radiation, boundary 3")
    sel_top.geom("geom1", 1)
    sel_top.set([3])

    sel_bottom = comp.selection().create("sel_bottom_fixed_base", "Explicit")
    sel_bottom.label("BOTTOM: fixed base temperature, boundary 2")
    sel_bottom.geom("geom1", 1)
    sel_bottom.set([2])

    sel_side = comp.selection().create("sel_side_convection", "Explicit")
    sel_side.label("SIDES: convection cooling, boundaries 1 and 4")
    sel_side.geom("geom1", 1)
    sel_side.set([1, 4])

    var = comp.variable().create("var1")
    var.label("M1 v2 data-ready variables")
    var.set("z_phys", "y", "COMSOL y-coordinate interpreted as physical depth coordinate z")
    var.set("x_c_raw", "x_start+v_scan*t", "Unclipped moving laser center")
    var.set("x_c", "min(x_end,x_c_raw)", "Laser center clipped at track end")
    var.set("laser_on", "flc2hs(t_scan-t,dt_out)", "Smooth switch off after scan reaches x_end")
    var.set(
        "q_laser_2d",
        "laser_on*eta*P_laser/(b_eff*sqrt(pi/2)*r0)*exp(-2*((x-x_c)^2)/(r0^2))",
        "Energy-normalized 2D Gaussian heat flux; int(q)*b_eff = eta*P_laser",
    )
    var.set(
        "q_top_loss",
        "h_top*(Tamb-T)+epsilon_rad*sigma_sb_user*(Tamb^4-T^4)",
        "Top convection plus radiation, inward sign; no COMSOL radiation feature is enabled",
    )
    var.set("q_side_loss", "h_side*(Tamb-T)", "Side convection, inward sign")
    var.set("k_raw", "k_a0+k_a1*(T-T0)+k_a2*(T-T0)^2", "Quadratic temperature-dependent conductivity")
    var.set("k_quad_bounded", "max(k_min,min(k_max,k_raw))", "Bounded quadratic conductivity")
    var.set("k_model", "if(use_const_k>0.5,k_const,k_quad_bounded)", "Switchable conductivity for k(T)/constant-k benchmark")
    var.set("Cp_T", "Cp0", "Known heat capacity in M1-standard")
    var.set("P_abs_check", "intop_top(q_laser_2d)*b_eff", "Integrated absorbed power check")
    var.set("P_target_abs", "eta*P_laser", "Target absorbed laser power")
    var.set("P_norm_error", "(P_abs_check-P_target_abs)/P_target_abs", "Relative heat-input normalization error")

    intop = comp.cpl().create("intop_top", "Integration")
    intop.label("Top-boundary heat-input integral")
    intop.selection().named("sel_top_laser_radiation")

    mat = comp.material().create("mat1", "Common")
    mat.label("316L-like material, v2 switchable k model")
    pg = mat.propertyGroup("def")
    pg.set("density", "rho")
    pg.set("heatcapacity", "Cp_T")
    pg.set("thermalconductivity", "k_model")

    physics_tag = "c"
    pde = comp.physics().create(physics_tag, "CoefficientFormPDE", "geom1")
    pde.label("M1 v2 coefficient-form heat equation")
    safe("set PDE field name", lambda: pde.field("dimensionless").field("T"))
    safe("set PDE component", lambda: pde.field("dimensionless").component(["T"]))
    cfeq = pde.feature("cfeq1")
    safe("set PDE mass coefficient da", lambda: cfeq.set("da", "rho*Cp_T"))
    safe("set PDE diffusion coefficient c", lambda: cfeq.set("c", "k_model"))
    safe("set PDE source f", lambda: cfeq.set("f", "0"))
    safe("set default PDE initial value", lambda: pde.feature("init1").set("T", "T0"))

    top = pde.create("flux_top_laser_rad", "FluxBoundary", 1)
    top.label("TOP: normalized laser + convection + algebraic radiation")
    top.selection().named("sel_top_laser_radiation")
    safe("set top PDE flux", lambda: top.set("g", "q_laser_2d+q_top_loss"))

    side = pde.create("flux_side_conv", "FluxBoundary", 1)
    side.label("SIDES: convection cooling")
    side.selection().named("sel_side_convection")
    safe("set side PDE flux", lambda: side.set("g", "q_side_loss"))

    base = safe("create bottom Dirichlet boundary", lambda: pde.create("dir_base", "DirichletBoundary", 1))
    if base is not None:
        base.label("BOTTOM: fixed base temperature")
        base.selection().named("sel_bottom_fixed_base")
        safe("set bottom Dirichlet value", lambda: base.set("r", "T0"))
    else:
        var.set("q_base_loss", "h_base*(T0-T)", "High-conductance base fallback, inward sign")
        base_flux = pde.create("flux_base", "FluxBoundary", 1)
        base_flux.label("BOTTOM: high-conductance base fallback")
        base_flux.selection().named("sel_bottom_fixed_base")
        safe("set bottom fallback flux", lambda: base_flux.set("g", "q_base_loss"))

    mesh = comp.mesh().create("mesh1", "geom1")
    size = mesh.feature().create("size_laser_medium", "Size")
    size.label("Global medium refinement for LPBF heat source")
    size.set("custom", "on")
    size.set("hmaxactive", "on")
    size.set("hmax", "mesh_h_laser")
    size.set("hminactive", "on")
    size.set("hmin", "mesh_h_laser/2.4")
    size.set("hgradactive", "on")
    size.set("hgrad", "1.25")
    mesh.feature().create("ftri1", "FreeTri")
    mesh.run()

    study = jm.study().create("std1")
    study.label("M1 v2 transient study - manual compute")
    time = study.create("time", "Transient")
    time.label("Transient 0 to 4 ms")
    time.set("tlist", "range(0,dt_out,t_end)")
    safe("activate PDE", lambda: time.set("activate", [physics_tag, "on"]))

    # Data-ready result datasets. These nodes are export placeholders and are
    # evaluated after a manual solve or scripted data-generation run.
    datasets = jm.result().dataset()
    sensor_x = [
        "0.80[mm]",
        "1.00[mm]",
        "1.20[mm]",
        "1.40[mm]",
        "1.60[mm]",
        "1.80[mm]",
        "2.00[mm]",
    ]
    sensor_y = ["Lz"] * len(sensor_x)
    cpt7 = safe("create 7-point top sensor dataset", lambda: datasets.create("cpt_top_sensor7", "CutPoint2D"))
    if cpt7 is not None:
        cpt7.label("Top-surface sparse sensors, 7 points")
        safe("set sensor x", lambda: cpt7.set("pointx", sensor_x))
        safe("set sensor y", lambda: cpt7.set("pointy", sensor_y))

    unseen_x = ["0.90[mm]", "1.10[mm]", "1.30[mm]", "1.50[mm]", "1.70[mm]", "1.90[mm]"]
    unseen_y = ["Lz"] * len(unseen_x)
    cpt_unseen = safe("create unseen validation sensor dataset", lambda: datasets.create("cpt_top_unseen6", "CutPoint2D"))
    if cpt_unseen is not None:
        cpt_unseen.label("Top-surface unseen validation sensors, 6 points")
        safe("set unseen x", lambda: cpt_unseen.set("pointx", unseen_x))
        safe("set unseen y", lambda: cpt_unseen.set("pointy", unseen_y))

    cln_top = safe("create dense top-surface line dataset", lambda: datasets.create("cln_top_dense", "CutLine2D"))
    if cln_top is not None:
        cln_top.label("Top-surface dense line, x from 0 to Lx")
        safe("set top line method", lambda: cln_top.set("method", "twopoint"))
        safe("set top line x", lambda: cln_top.set("genpoints", [["0", "Lz"], ["Lx", "Lz"]]))
        safe("set top line resolution", lambda: cln_top.set("numpoints", "401"))

    export = jm.result().export()
    full = export.create("data_full_T", "Data")
    full.label("Full-field x/z/t/T/k/q export after manual solve")
    full.set("expr", ["x", "z_phys", "t", "T", "k_model", "k_raw", "q_laser_2d"])
    full.set("filename", str(OUT_DIR / "exports" / "m1_v2_full_field_xzt_T_k_q.csv"))

    pcheck = export.create("data_power_check", "Data")
    pcheck.label("Heat input normalization export after manual solve")
    pcheck.set("expr", ["t", "P_abs_check", "P_target_abs", "P_norm_error"])
    pcheck.set("filename", str(OUT_DIR / "exports" / "m1_v2_power_check.csv"))

    if cpt7 is not None:
        sensor_export = export.create("data_sensor7_clean", "Data")
        sensor_export.label("Clean sparse top sensors, 7 points")
        sensor_export.set("data", "cpt_top_sensor7")
        sensor_export.set("expr", ["x", "z_phys", "t", "T"])
        sensor_export.set("filename", str(OUT_DIR / "exports" / "m1_v2_sensor7_clean.csv"))

    if cpt_unseen is not None:
        unseen_export = export.create("data_sensor_unseen6_clean", "Data")
        unseen_export.label("Clean unseen top sensors, 6 points")
        unseen_export.set("data", "cpt_top_unseen6")
        unseen_export.set("expr", ["x", "z_phys", "t", "T"])
        unseen_export.set("filename", str(OUT_DIR / "exports" / "m1_v2_sensor_unseen6_clean.csv"))

    if cln_top is not None:
        top_export = export.create("data_top_dense_clean", "Data")
        top_export.label("Clean dense top-surface line")
        top_export.set("data", "cln_top_dense")
        top_export.set("expr", ["x", "z_phys", "t", "T", "q_laser_2d"])
        top_export.set("filename", str(OUT_DIR / "exports" / "m1_v2_top_surface_dense_clean.csv"))

    model.save(str(OUT))
    print(OUT)


if __name__ == "__main__":
    main()
