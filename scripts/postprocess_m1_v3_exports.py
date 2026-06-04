from __future__ import annotations

import csv
import random
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPORT_DIR = (
    ROOT
    / "COMSOL_Multiphysics_MCP"
    / "comsol_models"
    / "laser_lpbf_2d_standard_eta_kT"
    / "exports_v3"
)
OUT_DIR = EXPORT_DIR / "long_format"
RNG_SEED = 20260604


def find_header_and_rows(path: Path) -> tuple[list[str], list[list[str]]]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    header_idx = None
    for idx, line in enumerate(lines):
        if line.startswith("% X,Y,"):
            header_idx = idx
            break
    if header_idx is None:
        raise ValueError(f"No COMSOL data header found in {path}")

    header_line = lines[header_idx][2:]
    header = next(csv.reader([header_line]))
    rows = list(csv.reader(lines[header_idx + 1 :]))
    rows = [row for row in rows if row]
    return header, rows


def convert_wide_to_long(
    src: Path,
    dst: Path,
    expr_names: list[str],
    output_columns: list[str],
    sensor_rows: bool = False,
) -> None:
    header, rows = find_header_and_rows(src)
    expr_count = len(expr_names)
    value_columns = len(header) - 2
    if value_columns % expr_count != 0:
        raise ValueError(f"Unexpected column count in {src}: {len(header)} columns for {expr_count} expressions")
    time_count = value_columns // expr_count

    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if sensor_rows:
            writer.writerow(["sensor_id", *output_columns])
        else:
            writer.writerow(output_columns)

        for row_idx, row in enumerate(rows, start=1):
            if len(row) < len(header):
                continue
            for time_idx in range(time_count):
                base = 2 + time_idx * expr_count
                values = row[base : base + expr_count]
                if sensor_rows:
                    writer.writerow([row_idx, *values])
                else:
                    writer.writerow(values)


def load_sensor_truth(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [row for row in reader if row]
    return header, rows


def write_noisy_sensor_files(clean_long: Path, out_prefix: str) -> None:
    header, rows = load_sensor_truth(clean_long)
    t_idx = header.index("t_s")
    true_idx = header.index("T_true_K")
    temps = [float(row[true_idx]) for row in rows]
    t0 = min(temps)
    delta_t_ref = max(temps) - t0

    rng = random.Random(RNG_SEED)
    noise_specs = [
        ("abs0p5K", 0.5),
        ("abs1K", 1.0),
        ("abs2K", 2.0),
    ]
    rel_specs = [
        ("rel1pct", 0.01 * delta_t_ref),
        ("rel3pct", 0.03 * delta_t_ref),
        ("rel5pct", 0.05 * delta_t_ref),
    ]

    for label, sigma in [*noise_specs, *rel_specs]:
        dst = OUT_DIR / f"{out_prefix}_{label}.csv"
        with dst.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["sensor_id", "x_m", "z_m", "t_s", "T_obs_K", "T_true_K", "noise_K", "noise_level"])
            for row in rows:
                true_t = float(row[true_idx])
                noise = rng.gauss(0.0, sigma)
                writer.writerow([row[0], row[1], row[2], row[t_idx], true_t + noise, true_t, noise, label])


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for count in ["5", "7", "9", "13"]:
        convert_wide_to_long(
            EXPORT_DIR / f"m1_v3_sensor{count}_clean.csv",
            OUT_DIR / f"m1_v3_sensor{count}_clean_long.csv",
            ["x_m", "z_m", "t_s", "T_true_K"],
            ["x_m", "z_m", "t_s", "T_true_K"],
            sensor_rows=True,
        )
        write_noisy_sensor_files(OUT_DIR / f"m1_v3_sensor{count}_clean_long.csv", f"m1_v3_sensor{count}")

    convert_wide_to_long(
        EXPORT_DIR / "m1_v3_sensor_unseen6_clean.csv",
        OUT_DIR / "m1_v3_sensor_unseen6_clean_long.csv",
        ["x_m", "z_m", "t_s", "T_true_K"],
        ["x_m", "z_m", "t_s", "T_true_K"],
        sensor_rows=True,
    )
    convert_wide_to_long(
        EXPORT_DIR / "m1_v3_top_surface_dense_clean.csv",
        OUT_DIR / "m1_v3_top_surface_dense_clean_long.csv",
        ["x_m", "z_m", "t_s", "T_true_K", "q_laser_2d"],
        ["x_m", "z_m", "t_s", "T_true_K", "q_laser_2d"],
    )
    convert_wide_to_long(
        EXPORT_DIR / "m1_v3_power_check.csv",
        OUT_DIR / "m1_v3_power_check_long.csv",
        ["t_s", "P_abs_check_W", "P_target_abs_W", "P_norm_error"],
        ["t_s", "P_abs_check_W", "P_target_abs_W", "P_norm_error"],
    )
    convert_wide_to_long(
        EXPORT_DIR / "m1_v3_full_field_xzt_T_k_q.csv",
        OUT_DIR / "m1_v3_full_field_xzt_T_k_q_long.csv",
        ["x_m", "z_m", "t_s", "T_true_K", "k_model_W_mK", "k_raw_W_mK", "q_laser_2d"],
        ["x_m", "z_m", "t_s", "T_true_K", "k_model_W_mK", "k_raw_W_mK", "q_laser_2d"],
    )

    print(OUT_DIR)


if __name__ == "__main__":
    main()
