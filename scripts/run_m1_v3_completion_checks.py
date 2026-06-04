from __future__ import annotations

import csv
from pathlib import Path

import mph


ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = (
    ROOT
    / "COMSOL_Multiphysics_MCP"
    / "comsol_models"
    / "laser_lpbf_2d_standard_eta_kT"
)
SRC = MODEL_DIR / "laser_lpbf_2d_standard_eta_kT_v3_data_ready_optimized.mph"
OUT = MODEL_DIR / "laser_lpbf_2d_standard_eta_kT_v4_completed.mph"
EXPORT_DIR = MODEL_DIR / "exports_v4"
SUMMARY = EXPORT_DIR / "m1_v4_completion_checks_summary.csv"


def safe(label: str, func):
    try:
        return func()
    except Exception as exc:
        print(f"[warn] {label}: {exc}")
        return None


def tags(container) -> set[str]:
    return set(container.tags())


def ensure_export(result, tag: str, label: str, data: str, expr: list[str], filename: Path) -> None:
    export = result.export()
    node = export.create(tag, "Data") if tag not in tags(export) else result.export(tag)
    node.label(label)
    node.set("data", data)
    node.set("expr", expr)
    node.set("filename", str(filename))
    safe(f"{tag} overwrite", lambda: node.set("ifexists", "overwrite"))
    safe(f"{tag} header", lambda: node.set("header", "on"))
    safe(f"{tag} full precision", lambda: node.set("fullprec", "on"))


def configure_bottom_mode(model, mode: str) -> None:
    comp = model.java.component("comp1")
    phys = comp.physics("c")
    var = comp.variable("var1")
    if mode == "fixed_T0":
        if "flux_base_v4" in tags(phys.feature()):
            phys.feature().remove("flux_base_v4")
        if "dir_base" not in tags(phys.feature()):
            base = phys.create("dir_base", "DirichletBoundary", 1)
            base.label("BOTTOM: fixed base temperature")
            base.selection().named("sel_bottom_fixed_base")
            base.set("r", "T0")
        return

    if mode == "high_conductance":
        if "dir_base" in tags(phys.feature()):
            phys.feature().remove("dir_base")
        var.set("q_base_loss", "h_base*(T0-T)", "High-conductance base sensitivity flux, inward sign")
        if "flux_base_v4" not in tags(phys.feature()):
            base_flux = phys.create("flux_base_v4", "FluxBoundary", 1)
            base_flux.label("BOTTOM: high-conductance base sensitivity")
            base_flux.selection().named("sel_bottom_fixed_base")
        phys.feature("flux_base_v4").set("g", "q_base_loss")
        return

    raise ValueError(f"Unknown bottom mode: {mode}")


def set_parameters(model, *, mesh_h: str | None = None, dt_out: str | None = None, use_const_k: str = "0") -> None:
    params = model.java.param()
    if mesh_h is not None:
        params.set("mesh_h_laser", mesh_h)
    if dt_out is not None:
        params.set("dt_out", dt_out)
    params.set("use_const_k", use_const_k)


def rebuild_mesh(model) -> None:
    model.java.component("comp1").mesh("mesh1").run()


def solve(model) -> None:
    model.solve()


def export_node(model, tag: str) -> None:
    model.java.result().export(tag).run()


def read_long_sensor(path: Path) -> tuple[float, float, float]:
    temps: list[float] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if "T_true_K" in (reader.fieldnames or []):
            key = "T_true_K"
        else:
            key = "T"
        for row in reader:
            if key in row and row[key]:
                temps.append(float(row[key]))
    return min(temps), max(temps), sum(temps) / len(temps)


def completion_case(
    client,
    case_id: str,
    *,
    mesh_h: str,
    dt_out: str,
    bottom_mode: str,
    use_const_k: str = "0",
    export_sensor7: bool = False,
) -> dict[str, str | float]:
    print(f"[case] {case_id}")
    model = client.load(str(SRC))
    model.rename(f"m1_v4_{case_id}")
    set_parameters(model, mesh_h=mesh_h, dt_out=dt_out, use_const_k=use_const_k)
    configure_bottom_mode(model, bottom_mode)
    rebuild_mesh(model)
    solve(model)

    export_path = EXPORT_DIR / f"{case_id}_sensor7_clean.csv"
    ensure_export(
        model.java.result(),
        "data_case_sensor7",
        f"{case_id} sensor7 clean",
        "cpt_top_sensor7_v3",
        ["x", "z_phys", "t", "T"],
        export_path,
    )
    export_node(model, "data_case_sensor7")

    long_path = EXPORT_DIR / f"{case_id}_sensor7_clean_long.csv"
    # Reuse the project postprocessor shape locally for this single file.
    from postprocess_m1_v3_exports import convert_wide_to_long

    convert_wide_to_long(
        export_path,
        long_path,
        ["x_m", "z_m", "t_s", "T_true_K"],
        ["x_m", "z_m", "t_s", "T_true_K"],
        sensor_rows=True,
    )
    tmin, tmax, tmean = read_long_sensor(long_path)

    if export_sensor7:
        const_path = EXPORT_DIR / "constant_k_baseline_sensor7_clean.csv"
        const_long = EXPORT_DIR / "constant_k_baseline_sensor7_clean_long.csv"
        export_path.replace(const_path)
        long_path.replace(const_long)

    result = {
        "case_id": case_id,
        "mesh_h_laser": mesh_h,
        "dt_out": dt_out,
        "bottom_mode": bottom_mode,
        "use_const_k": use_const_k,
        "Tmin_sensor7_K": tmin,
        "Tmax_sensor7_K": tmax,
        "Tmean_sensor7_K": tmean,
    }
    client.remove(model)
    return result


def main() -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    client = mph.Client(cores=8)

    cases = [
        ("mesh_r0_over_3", "r0/3", "0.01[ms]", "fixed_T0", "0"),
        ("mesh_r0_over_5", "r0/5", "0.01[ms]", "fixed_T0", "0"),
        ("mesh_r0_over_8", "r0/8", "0.01[ms]", "fixed_T0", "0"),
        ("dt_0p02ms", "r0/5", "0.02[ms]", "fixed_T0", "0"),
        ("dt_0p01ms", "r0/5", "0.01[ms]", "fixed_T0", "0"),
        ("dt_0p005ms", "r0/5", "0.005[ms]", "fixed_T0", "0"),
        ("bottom_fixed_T0", "r0/5", "0.01[ms]", "fixed_T0", "0"),
        ("bottom_high_conductance", "r0/5", "0.01[ms]", "high_conductance", "0"),
        ("constant_k_baseline", "r0/5", "0.01[ms]", "fixed_T0", "1"),
    ]

    rows = []
    for case_id, mesh_h, dt_out, bottom_mode, use_const_k in cases:
        rows.append(
            completion_case(
                client,
                case_id,
                mesh_h=mesh_h,
                dt_out=dt_out,
                bottom_mode=bottom_mode,
                use_const_k=use_const_k,
                export_sensor7=(case_id == "constant_k_baseline"),
            )
        )

    with SUMMARY.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    final = client.load(str(SRC))
    final.rename("laser_lpbf_2d_standard_eta_kT_v4_completed")
    final.save(str(OUT))
    print(SUMMARY)
    print(OUT)


if __name__ == "__main__":
    main()
