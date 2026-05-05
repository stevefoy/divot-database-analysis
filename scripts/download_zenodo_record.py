"""Download files from a Zenodo record and optionally extract ZIP archives.

Examples:
    python scripts/download_zenodo_record.py --record 12345678 --out downloads/divots_simon
    python scripts/download_zenodo_record.py --record https://zenodo.org/records/12345678 --out downloads/divots_simon --extract
"""

from __future__ import annotations

import argparse
import hashlib
import re
import zipfile
from pathlib import Path

import requests


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", required=True, help="Zenodo record id, DOI, or record URL.")
    parser.add_argument("--out", type=Path, required=True, help="Download destination folder.")
    parser.add_argument("--extract", action="store_true", help="Extract downloaded ZIP files after download.")
    parser.add_argument("--overwrite", action="store_true", help="Re-download existing files.")
    return parser.parse_args()


def extract_record_id(value: str) -> str:
    match = re.search(r"zenodo\.(\d+)", value)
    if match:
        return match.group(1)

    match = re.search(r"records/(\d+)", value)
    if match:
        return match.group(1)

    if value.isdigit():
        return value

    raise ValueError(f"Could not determine Zenodo record id from: {value}")


def md5_file(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def checksum_matches(path: Path, checksum: str | None) -> bool:
    if not checksum:
        return True
    algorithm, _, value = checksum.partition(":")
    if algorithm.lower() != "md5" or not value:
        return True
    return md5_file(path) == value


def main() -> None:
    args = parse_args()
    record_id = extract_record_id(args.record)
    args.out.mkdir(parents=True, exist_ok=True)

    record = requests.get(f"https://zenodo.org/api/records/{record_id}", timeout=60)
    record.raise_for_status()
    data = record.json()

    for file_info in data["files"]:
        filename = file_info["key"]
        url = file_info["links"].get("self") or file_info["links"].get("download")
        checksum = file_info.get("checksum")
        destination = args.out / filename

        if destination.exists() and not args.overwrite:
            print(f"Keeping existing file: {destination}")
        else:
            print(f"Downloading {filename}")
            with requests.get(url, stream=True, timeout=300) as response:
                response.raise_for_status()
                with destination.open("wb") as handle:
                    for chunk in response.iter_content(chunk_size=1024 * 1024):
                        if chunk:
                            handle.write(chunk)

        if not checksum_matches(destination, checksum):
            raise RuntimeError(f"Checksum failed for {destination}")

        if args.extract and destination.suffix.lower() == ".zip":
            print(f"Extracting {destination.name}")
            with zipfile.ZipFile(destination, "r") as archive:
                archive.extractall(args.out / "extracted")

    print(f"Finished Zenodo download into {args.out}")


if __name__ == "__main__":
    main()
