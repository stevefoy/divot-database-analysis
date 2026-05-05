# Zenodo Dataset Workflow

This repository keeps the analysis code. Zenodo should hold the dataset archives.

## 1. Package the Dataset

```powershell
python scripts\package_for_zenodo.py `
  --root "D:\datasets\Divots_Simon\Analysis_FID_SSIM_PSNR" `
  --out "D:\datasets\Divots_Simon\zenodo_package"
```

This creates:

```text
D:\datasets\Divots_Simon\zenodo_package\*.zip
D:\datasets\Divots_Simon\zenodo_package\manifest.csv
D:\datasets\Divots_Simon\zenodo_package\SHA256SUMS.txt
D:\datasets\Divots_Simon\zenodo_package\package_summary.json
```

## 2. Upload to Zenodo

Create a Zenodo access token with deposit permissions, then set it in the current PowerShell session:

```powershell
$env:ZENODO_TOKEN = "paste-token-here"
```

Create a draft Zenodo record:

```powershell
python scripts\upload_to_zenodo.py `
  --package "D:\datasets\Divots_Simon\zenodo_package" `
  --metadata metadata\zenodo_dataset_metadata.json `
  --receipt zenodo_upload_receipt.json
```

Open the draft URL printed by the script, check the files and metadata, then publish from the Zenodo website.

Only use this when you are ready to publish from the command line:

```powershell
python scripts\upload_to_zenodo.py `
  --package "D:\datasets\Divots_Simon\zenodo_package" `
  --metadata metadata\zenodo_dataset_metadata.json `
  --receipt zenodo_upload_receipt.json `
  --publish
```

## 3. Download Later

After publication, use the Zenodo record id, DOI, or URL:

```powershell
python scripts\download_zenodo_record.py `
  --record "https://zenodo.org/records/RECORD_ID" `
  --out "D:\datasets\Divots_Simon\downloaded_from_zenodo" `
  --extract
```

Analysis scripts can then point at:

```text
D:\datasets\Divots_Simon\downloaded_from_zenodo\extracted
```

## Notes

- The large ZIP archives are not tracked in git.
- The upload script creates a draft by default so files can be checked before publication.
- Keep `zenodo_upload_receipt.json` private until you have checked it for any details you do not want public.
