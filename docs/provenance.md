# Provenance Notes

## Folder Under Investigation

```text
D:\datasets\Divots_Simon\Analysis_FID_SSIM_PSNR
```

Inspected on 2026-05-05.

Observed structure:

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

Observed filename pattern:

```text
<timestamp>_scaled_<scale>_crop_<x>_<y>.jpg
```

Example:

```text
20230210_152530_scaled_0.2_crop_0_0.jpg
```

## Existing Repository Search

Closest local match:

```text
C:\Users\stevf\OneDrive\Documents\Projects\turfgrass_sequoia
```

Relevant files:

```text
src/process_slidingWin.py
src/create_embeddings.py
src/cluster_and_report.py
```

Those files reference crop folders such as:

```text
out_scale1.0_S224
out_scale1.0_S224_v2
```

They do not exactly reference `Analysis_FID_SSIM_PSNR` or `Divots_Simon`.

## Working Interpretation

The generated folder likely belongs to the same research line as `turfgrass_sequoia`, but the exact script that created this specific folder was not found in tracked local source.

The safest research workflow is to preserve the generated data in place, create a reproducible inventory, then rebuild the crop and metric pipeline in this repository.

## Initial Inventory

Generated file:

```text
results\analysis_folder_inventory.csv
```

Total records:

```text
32186
```
