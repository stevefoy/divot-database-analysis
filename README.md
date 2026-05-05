# Divot Database Analysis

Research workspace for analysing generated turfgrass/divot image crops and quality metrics.

This repository is intended to keep the analysis code, provenance notes, tables, and figures for PhD research. Large image folders should remain outside git on the local dataset drive.

## Known Dataset Location

The currently inspected generated crops are stored at:

```text
D:\datasets\Divots_Simon\Analysis_FID_SSIM_PSNR
```

The folder contains scale-specific crop outputs:

```text
out_scale0.1
out_scale0.2
out_scale0.3
out_scale0.4
out_scale0.5
out_scale0.6
out_scale0.7
out_scale0.8
out_scale0.9
out_scale1.0
```

The image filenames follow this pattern:

```text
20230210_152530_scaled_0.2_crop_0_0.jpg
```

This suggests the data was produced by a scale-and-sliding-window crop pipeline.

## Current Provenance Clue

The closest matching existing code found locally is:

```text
C:\Users\stevf\OneDrive\Documents\Projects\turfgrass_sequoia
```

That repo contains scripts using crop folders such as `out_scale1.0_S224` and filenames with the same `*_scaled_1.0_crop_x_y` pattern.

No exact committed reference was found for:

```text
Analysis_FID_SSIM_PSNR
Divots_Simon
FID_SSIM_PSNR
scaled_0.2_crop
out_scale0.2
```

## Repository Policy

Track:

- scripts used to generate inventories and metrics
- small CSV result tables
- plots and figures for reports
- notes on dataset provenance
- environment files

Do not track:

- generated crop images
- model checkpoints
- large intermediate outputs
- local database exports
- cache folders

## First Useful Command

Create a CSV inventory of the generated crop folder:

```powershell
python scripts\inventory_analysis_folder.py --root "D:\datasets\Divots_Simon\Analysis_FID_SSIM_PSNR" --out results\analysis_folder_inventory.csv
```

The initial inventory has been generated and contains 32,186 image records.

## Suggested Next Steps

1. Record the original source database and capture dates.
2. Reconstruct or rewrite the crop-generation script.
3. Add metric scripts for FID, SSIM, and PSNR.
4. Save summary CSVs and review figures under `results`.
5. Keep large images on `D:\datasets` and reference them by path in documentation.
