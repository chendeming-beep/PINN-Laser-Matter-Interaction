"""Validate COMSOL export CSV files for the eta + k(T) PINN benchmark."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


EXPECTED_TIME_STEPS = 401
EXPECTED_SENSOR_COUNTS = {5, 7, 9, 13}
EXPECTED_FULL_POINTS = 121 * 51
EXPECTED_TOP_POINTS = 401


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]], list[str]]:
    if not path.exists():
        return [], [], [f"missing file: {path}"]
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames or []
        rows = list(reader)
    if not rows:
        return fieldnames, rows, [f"{path.name} is empty"]
    return fieldnames, rows, []


def require_columns(path: Path, fieldnames: list[str], columns: set[str]) -> list[str]:
    missing = columns.difference(fieldnames)
    return [f"{path.name} missing columns: {sorted(missing)}"] if missing else []


def validate_sensor(path: Path, expected_count: int, noisy: bool = False) -> list[str]:
    fieldnames, rows, issues = read_csv(path)
    if issues:
        return issues
    required = {"sensor_id", "x_m", "z_m", "t_s"}
    required |= {"T_obs_K", "T_true_K", "noise_K", "noise_level"} if noisy else {"T_true_K"}
    issues.extend(require_columns(path, fieldnames, required))
    if issues:
        return issues

    sensor_count = len({row["sensor_id"] for row in rows})
    if sensor_count != expected_count:
        issues.append(f"{path.name} has {sensor_count} sensors, expected {expected_count}")
    expected_rows = expected_count * EXPECTED_TIME_STEPS
    if len(rows) != expected_rows:
        issues.append(f"{path.name} has {len(rows)} rows, expected {expected_rows}")
    times = [float(row["t_s"]) for row in rows]
    if abs(min(times)) > 1e-12 or abs(max(times) - 0.004) > 1e-12:
        issues.append(f"{path.name} time range is [{min(times)}, {max(times)}], expected [0, 0.004]")
    temps = [float(row["T_true_K"]) for row in rows]
    if min(temps) < 250 or max(temps) > 2000:
        issues.append(f"{path.name} has suspicious temperature range [{min(temps)}, {max(temps)}] K")
    return issues


def validate_field(path: Path, expected_points: int, required: set[str]) -> list[str]:
    fieldnames, rows, issues = read_csv(path)
    if issues:
        return issues
    issues.extend(require_columns(path, fieldnames, required))
    if issues:
        return issues
    expected_rows = expected_points * EXPECTED_TIME_STEPS
    if len(rows) != expected_rows:
        issues.append(f"{path.name} has {len(rows)} rows, expected {expected_rows}")
    temps = [float(row["T_true_K"]) for row in rows]
    if min(temps) < 250 or max(temps) > 2000:
        issues.append(f"{path.name} has suspicious temperature range [{min(temps)}, {max(temps)}] K")
    return issues


def validate_power(path: Path) -> list[str]:
    fieldnames, rows, issues = read_csv(path)
    if issues:
        return issues
    issues.extend(require_columns(path, fieldnames, {"t_s", "P_abs_check_W", "P_target_abs_W", "P_norm_error"}))
    if issues:
        return issues
    if len(rows) != EXPECTED_TIME_STEPS:
        issues.append(f"{path.name} has {len(rows)} rows, expected {EXPECTED_TIME_STEPS}")
    active = [row for row in rows if float(row["t_s"]) <= 0.00186]
    if active:
        errors = [abs(float(row["P_norm_error"])) for row in active]
        if max(errors) > 1e-10:
            issues.append(f"{path.name} active-scan max normalization error is {max(errors)}")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--long-dir",
        default=(
            "COMSOL_Multiphysics_MCP/comsol_models/"
            "laser_lpbf_2d_standard_eta_kT/exports_v3/long_format"
        ),
    )
    args = parser.parse_args()
    long_dir = Path(args.long_dir)

    issues: list[str] = []
    for count in sorted(EXPECTED_SENSOR_COUNTS):
        issues.extend(validate_sensor(long_dir / f"m1_v3_sensor{count}_clean_long.csv", count))
        for suffix in ["abs0p5K", "abs1K", "abs2K", "rel1pct", "rel3pct", "rel5pct"]:
            issues.extend(validate_sensor(long_dir / f"m1_v3_sensor{count}_{suffix}.csv", count, noisy=True))
    issues.extend(validate_sensor(long_dir / "m1_v3_sensor_unseen6_clean_long.csv", 6))
    issues.extend(
        validate_field(
            long_dir / "m1_v3_top_surface_dense_clean_long.csv",
            EXPECTED_TOP_POINTS,
            {"x_m", "z_m", "t_s", "T_true_K", "q_laser_2d"},
        )
    )
    issues.extend(
        validate_field(
            long_dir / "m1_v3_full_field_xzt_T_k_q_long.csv",
            EXPECTED_FULL_POINTS,
            {"x_m", "z_m", "t_s", "T_true_K", "k_model_W_mK", "k_raw_W_mK", "q_laser_2d"},
        )
    )
    issues.extend(validate_power(long_dir / "m1_v3_power_check_long.csv"))

    if issues:
        print("validation failed:")
        for issue in issues:
            print(f"- {issue}")
        return 1
    print("validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
