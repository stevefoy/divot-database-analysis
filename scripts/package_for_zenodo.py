"""Package the generated crop dataset for Zenodo upload.

The script creates one ZIP archive per top-level scale folder, plus a manifest
and SHA-256 checksum file. This keeps the Zenodo record below the 100-file
limit while avoiding a single fragile monolithic archive.

Example:
    python scripts/package_for_zenodo.py ^
        --root "D:/datasets/Divots_Simon/Analysis_FID_SSIM_PSNR" ^
        --out "D:/datasets/Divots_Simon/zenodo_package"
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path


IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".tif", ".tiff"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Dataset root to package.")
    parser.add_argument("--out", type=Path, required=True, help="Output package folder.")
    parser.add_argument("--prefix", default="divots_simon", help="Archive filename prefix.")
    parser.add_argument("--overwrite", action="store_true", help="Replace existing archives.")
    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def iter_files(folder: Path) -> list[Path]:
    return sorted(path for path in folder.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES)


def write_zip(source_folder: Path, archive_path: Path, root: Path) -> int:
    files = iter_files(source_folder)
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in files:
            archive.write(path, path.relative_to(root).as_posix())
    return len(files)


def main() -> None:
    args = parse_args()
    root = args.root
    out = args.out

    if not root.exists():
        raise FileNotFoundError(f"Dataset root does not exist: {root}")

    out.mkdir(parents=True, exist_ok=True)
    folders = sorted(path for path in root.iterdir() if path.is_dir())

    manifest_rows = []
    for folder in folders:
        image_count = len(iter_files(folder))
        if image_count == 0:
            continue

        archive_name = f"{args.prefix}_{folder.name}.zip"
        archive_path = out / archive_name
        if archive_path.exists() and not args.overwrite:
            print(f"Keeping existing archive: {archive_path}")
        else:
            print(f"Writing {archive_path} from {image_count} images")
            write_zip(folder, archive_path, root)

        manifest_rows.append(
            {
                "archive": archive_name,
                "source_folder": folder.name,
                "image_count": image_count,
                "size_bytes": archive_path.stat().st_size,
                "sha256": sha256_file(archive_path),
            }
        )

    manifest_path = out / "manifest.csv"
    with manifest_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["archive", "source_folder", "image_count", "size_bytes", "sha256"])
        writer.writeheader()
        writer.writerows(manifest_rows)

    checksums_path = out / "SHA256SUMS.txt"
    with checksums_path.open("w", encoding="utf-8") as handle:
        for row in manifest_rows:
            handle.write(f"{row['sha256']}  {row['archive']}\n")
        handle.write(f"{sha256_file(manifest_path)}  {manifest_path.name}\n")

    package_summary = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_root": str(root),
        "archive_count": len(manifest_rows),
        "image_count": sum(row["image_count"] for row in manifest_rows),
        "package_files": [row["archive"] for row in manifest_rows] + [manifest_path.name, checksums_path.name],
    }
    summary_path = out / "package_summary.json"
    summary_path.write_text(json.dumps(package_summary, indent=2), encoding="utf-8")

    print(f"Wrote package summary to {summary_path}")


if __name__ == "__main__":
    main()
