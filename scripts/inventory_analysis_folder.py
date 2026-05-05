"""Create a CSV inventory for generated crop folders.

Example:
    python scripts/inventory_analysis_folder.py \
        --root "D:/datasets/Divots_Simon/Analysis_FID_SSIM_PSNR" \
        --out results/analysis_folder_inventory.csv
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


FILENAME_PATTERN = re.compile(
    r"^(?P<source>.+)_scaled_(?P<scale>[0-9.]+)_crop_(?P<x>\d+)_(?P<y>\d+)\.(?P<ext>jpg|jpeg|png|tif|tiff)$",
    re.IGNORECASE,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Root analysis folder to inventory.")
    parser.add_argument("--out", type=Path, required=True, help="Output CSV path.")
    return parser.parse_args()


def iter_image_rows(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".tif", ".tiff"}:
            continue

        match = FILENAME_PATTERN.match(path.name)
        row = {
            "relative_path": str(path.relative_to(root)),
            "folder": path.parent.name,
            "filename": path.name,
            "extension": path.suffix.lower().lstrip("."),
            "size_bytes": path.stat().st_size,
            "modified_time": path.stat().st_mtime,
            "source_id": "",
            "scale": "",
            "crop_x": "",
            "crop_y": "",
            "filename_parse_status": "unparsed",
        }

        if match:
            row.update(
                {
                    "source_id": match.group("source"),
                    "scale": match.group("scale"),
                    "crop_x": match.group("x"),
                    "crop_y": match.group("y"),
                    "filename_parse_status": "parsed",
                }
            )

        yield row


def main() -> None:
    args = parse_args()
    root = args.root
    out = args.out

    if not root.exists():
        raise FileNotFoundError(f"Root folder does not exist: {root}")

    rows = list(iter_image_rows(root))
    out.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "relative_path",
        "folder",
        "filename",
        "extension",
        "size_bytes",
        "modified_time",
        "source_id",
        "scale",
        "crop_x",
        "crop_y",
        "filename_parse_status",
    ]

    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
