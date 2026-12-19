# Archived SO-ARM101 booklet v1.6

This directory preserves the v1.6 workflow. The [current build](../../../illustrations/README.md) runs independently.

3D models (`cad_step`):

- `SO101 Screws Follower.STEP` — follower assembly steps
- `SO101 Screws Leader.STEP` — leader handle and trigger
- `motor.step` — servo disks

Pictograms are the `icon_*.png` files in `renders`, plus the cover image, screwdriver, and logo.

From `src` (after `pip install -r requirements.txt`):

```
python build_booklet.py --layout-only
```

That reuses the renders and writes `SO-ARM101_assembly_A5_v1.6.pdf`. Drop `--layout-only` to reconvert the STEP files and re-render the 3D pages.
