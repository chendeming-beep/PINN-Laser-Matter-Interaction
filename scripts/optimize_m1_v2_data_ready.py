from __future__ import annotations

import json
from pathlib import Path

import mph


ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = (
    ROOT
    / "COMSOL_Multiphysics_MCP"
    / "comsol_models"
    / "laser_lpbf_2d_standard_eta_kT"
)
SRC = MODEL_DIR / "laser_lpbf_2d_standard_eta_kT_v2_data_ready.mph"
OUT = MODEL_DIR / "laser_lpbf_2d_standard_eta_kT_v3_data_ready_optimized.mph"
EXPORT_DIR = MODEL_DIR / "exports_v3"


SENSOR_LAYOUTS = {
    "5": ["0.80[mm]", "1.10[mm]", "1.40[mm]", "1.70[mm]", "2.00[mm]"],
    "7": [
        "0.80[mm]",
        "1.00[mm]",
        "1.20[mm]",
        "1.40[mm]",
        "1.60[mm]",
        "1.80[mm]",
        "2.00[mm]",
    ],
    "9": [
        "0.80[mm]",
        "0.95[mm]",
        "1.10[mm]",
        "1.25[mm]",
        "1.40[mm]",
        "1.55[mm]",
        "1.70[mm]",
        "1.85[mm]",
        "2.00[mm]",
    ],
    "13": [
        "0.70[mm]",
        "0.825[mm]",
        "0.95[mm]",
        "1.075[mm]",
        "1.20[mm]",
        "1.325[mm]",
        "1.45[mm]",
        "1.575[mm]",
        "1.70[mm]",
        "1.825[mm]",
        "1.95[mm]",
        "2.075[mm]",
        "2.20[mm]",
    ],
}

UNSEEN_SENSOR_X = ["0.90[mm]", "1.10[mm]", "1.30[mm]", "1.50[mm]", "1.70[mm]", "1.90[mm]"]
FULL_GRID_NX = 121
FULL_GRID_NZ = 51


def safe(label: str, func):
    try:
        return func()
    except Exception as exc:
        print(f"[warn] {label}: {exc}")
        return None


def tags(container) -> set[str]:
    return set(container.tags())


def ensure_cut_point_dataset(result, tag: str, label: str, pointx: list[str]) -> None:
    datasets = result.dataset()
    dataset = datasets.create(tag, "CutPoint2D") if tag not in tags(datasets) else result.dataset(tag)
    dataset.label(label)
    dataset.set("pointx", pointx)
    dataset.set("pointy", ["Lz"] * len(pointx))
    safe(f"set {tag} method", lambda: dataset.set("method", "coords"))


def ensure_top_dense_point_dataset(result) -> None:
    tag = "cpt_top_dense_401_v3"
    datasets = result.dataset()
    dataset = datasets.create(tag, "CutPoint2D") if tag not in tags(datasets) else result.dataset(tag)
    dataset.label("Top-surface dense points, 401 points (v3)")
    pointx = [f"{2.8 * i / 400:.8g}[mm]" for i in range(401)]
    dataset.set("pointx", pointx)
    dataset.set("pointy", ["Lz"] * len(pointx))
    safe(f"set {tag} method", lambda: dataset.set("method", "coords"))


def ensure_full_field_reference_grid(result) -> None:
    tag = "cpt_full_grid_121x51"
    datasets = result.dataset()
    dataset = datasets.create(tag, "CutPoint2D") if tag not in tags(datasets) else result.dataset(tag)
    dataset.label("Full-field reference grid, 121 x 51 points")

    pointx: list[str] = []
    pointy: list[str] = []
    for iz in range(FULL_GRID_NZ):
        z_mm = 1.0 * iz / (FULL_GRID_NZ - 1)
        for ix in range(FULL_GRID_NX):
            x_mm = 2.8 * ix / (FULL_GRID_NX - 1)
            pointx.append(f"{x_mm:.8g}[mm]")
            pointy.append(f"{z_mm:.8g}[mm]")

    dataset.set("pointx", pointx)
    dataset.set("pointy", pointy)
    safe(f"set {tag} method", lambda: dataset.set("method", "coords"))


def ensure_power_check_point(result) -> None:
    tag = "cpt_power_check"
    datasets = result.dataset()
    dataset = datasets.create(tag, "CutPoint2D") if tag not in tags(datasets) else result.dataset(tag)
    dataset.label("Single evaluation point for global power-check expressions")
    dataset.set("pointx", ["0"])
    dataset.set("pointy", ["Lz"])
    safe(f"set {tag} method", lambda: dataset.set("method", "coords"))


def ensure_export(result, tag: str, label: str, data: str, expr: list[str], filename: Path) -> None:
    export = result.export()
    node = export.create(tag, "Data") if tag not in tags(export) else result.export(tag)
    node.label(label)
    node.set("data", data)
    node.set("expr", expr)
    node.set("filename", str(filename))
    safe(f"{tag} overwrite existing files", lambda: node.set("ifexists", "overwrite"))
    safe(f"{tag} include header", lambda: node.set("header", "on"))
    safe(f"{tag} full precision", lambda: node.set("fullprec", "on"))


def write_metadata() -> None:
    metadata = {
        "model_file": str(OUT),
        "source_model_file": str(SRC),
        "model_version": "3_data_ready_optimized",
        "purpose": "Module 1/2 COMSOL forward-data generator for eta and k(T) PINN inversion.",
        "coordinate_mapping": {"x": "COMSOL x", "z": "COMSOL y exported as z_phys"},
        "sensor_layouts": SENSOR_LAYOUTS,
        "unseen_sensor_x": UNSEEN_SENSOR_X,
        "noise_levels_to_generate_downstream": {
            "absolute_K": [0.5, 1.0, 2.0],
            "relative_percent": [1.0, 3.0, 5.0],
        },
        "fixed_first_paper_parameters": ["P_laser", "r0", "v_scan", "rho", "Cp0", "h_top", "h_side"],
        "inversion_targets": ["eta", "k_model via k_a0/k_a1/k_a2"],
        "notes": [
            "Full-field export uses a structured 121 x 51 reference grid, not the sparse sensor dataset.",
            "Power-check export uses one evaluation point carrying global integration expressions.",
            "Sparse sensor exports are clean truth data; noisy T_obs files are generated downstream.",
            "use_const_k=1 enables the constant-k baseline after a separate solve/export.",
        ],
    }
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    (EXPORT_DIR / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    client = mph.Client(cores=8)
    model = client.load(str(SRC))
    jm = model.java
    model.rename("laser_lpbf_2d_standard_eta_kT_v3_data_ready_optimized")

    result = jm.result()

    for count, xs in SENSOR_LAYOUTS.items():
        ensure_cut_point_dataset(
            result,
            f"cpt_top_sensor{count}_v3",
            f"Top-surface sparse sensors, {count} points (v3)",
            xs,
        )
    ensure_cut_point_dataset(
        result,
        "cpt_top_unseen6_v3",
        "Top-surface unseen validation sensors, 6 points (v3)",
        UNSEEN_SENSOR_X,
    )
    ensure_top_dense_point_dataset(result)
    ensure_full_field_reference_grid(result)
    ensure_power_check_point(result)

    ensure_export(
        result,
        "data_full_T",
        "Full-field reference-grid x/z/t/T/k/q export after manual solve",
        "cpt_full_grid_121x51",
        ["x", "z_phys", "t", "T", "k_model", "k_raw", "q_laser_2d"],
        EXPORT_DIR / "m1_v3_full_field_xzt_T_k_q.csv",
    )
    ensure_export(
        result,
        "data_power_check",
        "Heat input normalization export after manual solve",
        "cpt_power_check",
        ["t", "P_abs_check", "P_target_abs", "P_norm_error"],
        EXPORT_DIR / "m1_v3_power_check.csv",
    )

    for count in ["5", "7", "9", "13"]:
        ensure_export(
            result,
            f"data_sensor{count}_clean_v3",
            f"Clean sparse top sensors, {count} points (v3)",
            f"cpt_top_sensor{count}_v3",
            ["x", "z_phys", "t", "T"],
            EXPORT_DIR / f"m1_v3_sensor{count}_clean.csv",
        )

    ensure_export(
        result,
        "data_sensor_unseen6_clean_v3",
        "Clean unseen top sensors, 6 points (v3)",
        "cpt_top_unseen6_v3",
        ["x", "z_phys", "t", "T"],
        EXPORT_DIR / "m1_v3_sensor_unseen6_clean.csv",
    )
    ensure_export(
        result,
        "data_top_dense_clean_v3",
        "Clean dense top-surface points, 401 points (v3)",
        "cpt_top_dense_401_v3",
        ["x", "z_phys", "t", "T", "q_laser_2d"],
        EXPORT_DIR / "m1_v3_top_surface_dense_clean.csv",
    )

    write_metadata()
    model.save(str(OUT))

    for tag in [
        "data_sensor5_clean_v3",
        "data_sensor7_clean_v3",
        "data_sensor9_clean_v3",
        "data_sensor13_clean_v3",
        "data_sensor_unseen6_clean_v3",
        "data_top_dense_clean_v3",
        "data_power_check",
        "data_full_T",
    ]:
        print(f"[export] {tag}")
        jm.result().export(tag).run()

    model.save(str(OUT))
    print(OUT)


if __name__ == "__main__":
    main()
