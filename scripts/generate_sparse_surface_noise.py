"""Generate noisy sparse surface temperature observations.

Input files are expected in exports/ with columns:
sensor_id,x,y,t,T_clean
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path


POINT_FILES = {
    5: "sparse_surface_T_5pts_clean.csv",
    9: "sparse_surface_T_9pts_clean.csv",
    13: "sparse_surface_T_13pts_clean.csv",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", default="exports")
    parser.add_argument("--output-dir", default="exports")
    parser.add_argument("--seed", type=int, default=20260603)
    parser.add_argument("--noise", type=float, nargs="+", default=[0.5, 1.0, 2.0])
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)

    required = {"sensor_id", "x", "y", "t", "T_clean"}
    written: list[Path] = []

    for npts, filename in POINT_FILES.items():
        source = input_dir / filename
        if not source.exists():
            print(f"skip missing clean file: {source}")
            continue

        with source.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            missing = required.difference(fieldnames)
            if missing:
                raise ValueError(f"{source} missing columns: {sorted(missing)}")
            rows = list(reader)

        if not rows:
            print(f"skip empty clean file: {source}")
            continue

        missing = required.difference(fieldnames)
        if missing:
            raise ValueError(f"{source} missing columns: {sorted(missing)}")

        for noise_std in args.noise:
            target = output_dir / f"sparse_surface_T_{npts}pts_noise_{noise_std:g}K.csv"
            out_fields = list(fieldnames)
            for name in ("noise_std", "T_noisy"):
                if name not in out_fields:
                    out_fields.append(name)
            with target.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=out_fields)
                writer.writeheader()
                for row in rows:
                    clean = float(row["T_clean"])
                    row = dict(row)
                    row["noise_std"] = f"{noise_std:g}"
                    row["T_noisy"] = f"{clean + rng.gauss(0.0, noise_std):.10g}"
                    writer.writerow(row)
            written.append(target)

    if not written:
        print("no noisy files generated; provide clean sparse CSV files first")
        return 1

    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
