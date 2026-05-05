"""Create a Zenodo draft record and upload packaged dataset files.

Set a Zenodo access token first:

    $env:ZENODO_TOKEN = "your-token"

Use --sandbox for testing. The script creates a draft by default. Add
--publish only when the metadata and uploaded files have been checked.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import quote

import requests


ZENODO_API = "https://zenodo.org/api"
SANDBOX_API = "https://sandbox.zenodo.org/api"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True, help="Folder containing ZIPs, manifest, and checksums.")
    parser.add_argument("--metadata", type=Path, required=True, help="Zenodo metadata JSON file.")
    parser.add_argument("--receipt", type=Path, default=Path("zenodo_upload_receipt.json"), help="Upload receipt path.")
    parser.add_argument("--sandbox", action="store_true", help="Upload to sandbox.zenodo.org instead of production Zenodo.")
    parser.add_argument("--publish", action="store_true", help="Publish after upload. Irreversible for files after publication.")
    return parser.parse_args()


def request(method: str, url: str, token: str, **kwargs) -> requests.Response:
    headers = kwargs.pop("headers", {})
    headers["Authorization"] = f"Bearer {token}"
    response = requests.request(method, url, headers=headers, timeout=300, **kwargs)
    if response.status_code >= 400:
        print(response.text)
        response.raise_for_status()
    return response


def upload_file(bucket_url: str, path: Path, token: str) -> dict:
    upload_url = f"{bucket_url}/{quote(path.name)}"
    print(f"Uploading {path.name} ({path.stat().st_size:,} bytes)")
    with path.open("rb") as handle:
        response = request("PUT", upload_url, token, data=handle)
    return response.json()


def main() -> None:
    args = parse_args()
    token = os.environ.get("ZENODO_TOKEN")
    if not token:
        sys.exit("ZENODO_TOKEN is not set. Create a Zenodo token and set it before uploading.")

    package_dir = args.package
    metadata_path = args.metadata
    if not package_dir.exists():
        raise FileNotFoundError(f"Package folder does not exist: {package_dir}")
    if not metadata_path.exists():
        raise FileNotFoundError(f"Metadata file does not exist: {metadata_path}")

    files = sorted(
        path
        for path in package_dir.iterdir()
        if path.is_file() and path.suffix.lower() in {".zip", ".csv", ".txt", ".json"}
    )
    if not files:
        raise RuntimeError(f"No upload files found in {package_dir}")

    api = SANDBOX_API if args.sandbox else ZENODO_API
    deposition = request("POST", f"{api}/deposit/depositions", token, json={}).json()
    deposition_id = deposition["id"]
    bucket_url = deposition["links"]["bucket"]

    print(f"Created Zenodo draft deposition {deposition_id}")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    request(
        "PUT",
        f"{api}/deposit/depositions/{deposition_id}",
        token,
        json=metadata,
        headers={"Content-Type": "application/json"},
    )

    uploaded = [upload_file(bucket_url, path, token) for path in files]

    latest = request("GET", f"{api}/deposit/depositions/{deposition_id}", token).json()
    receipt = {
        "sandbox": args.sandbox,
        "published": False,
        "deposition_id": deposition_id,
        "draft_url": latest["links"].get("html"),
        "api_url": latest["links"].get("self"),
        "uploaded_files": uploaded,
    }

    if args.publish:
        published = request("POST", f"{api}/deposit/depositions/{deposition_id}/actions/publish", token).json()
        receipt.update(
            {
                "published": True,
                "record_id": published.get("record_id"),
                "doi": published.get("doi"),
                "record_url": published.get("links", {}).get("html"),
            }
        )

    args.receipt.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(f"Wrote receipt to {args.receipt}")
    print(f"Draft URL: {receipt.get('draft_url')}")
    if receipt["published"]:
        print(f"DOI: {receipt.get('doi')}")


if __name__ == "__main__":
    main()
