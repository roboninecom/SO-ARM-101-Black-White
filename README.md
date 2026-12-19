# Robonine SO-ARM101 Black & White

3D printing projects and packaging drawings for Robonine’s black-and-white version of the SO-ARM101 robot arm.

## 3D printing

Open the `.3mf` projects in Bambu Studio. Check the printer and filament settings before slicing.

| Project | File |
| --- | --- |
| Leader arm | [SO-ARM101_Leader_Robo9.3mf](printing_parts/3mf/SO-ARM101_Leader_Robo9.3mf) |
| Follower arm | [SO-ARM101_Follower_Robo9.3mf](printing_parts/3mf/SO-ARM101_Follower_Robo9.3mf) |
| Robonine logo with a black base | [logo_black_base.3mf](printing_parts/3mf/logo_black_base.3mf) |
| Robonine logo with a white base | [logo_white_base.3mf](printing_parts/3mf/logo_white_base.3mf) |
| Colored figures | [colored_figures.3mf](printing_parts/3mf/colored_figures.3mf) |
| ArUco cube | [aruco_cube.3mf](printing_parts/3mf/aruco_cube.3mf) |

![Preview of the SO-ARM101 print projects](printing_parts/3mf/3mf%20files%20preview.PNG)

## Assembly instruction

### SO-ARM101 Leader + Follower v1.7

[Combined 32-page A5 PDF](assembly-booklet/SO-ARM101_assembly_A5_v1.7.pdf) and [page images](assembly-booklet/leader-follower/pages/). Page image numbers match the PDF, including the cover. Printed numbers start on PDF page 2.

The [build](illustrations/README.md) uses [two assemblies](step/README.md) and the [v1.5 layout](booklet/SO-ARM101_assembly_A5_v1.5.pdf). The [Excel step list](steps.xlsx) is automatically refreshed from JSON during every build. Run python illustrations/sync_steps.py --watch for live updates while editing. The current illustrated steps and quantities are in [steps.json](steps.json).

### Archived v1.6 workflow

Source for the A5 booklet (v1.6) is in [booklet](booklet). It keeps only the models and pictograms the pages use.

3D models (`booklet/cad_step`):

- `SO101 Screws Follower.STEP` — follower assembly steps
- `SO101 Screws Leader.STEP` — leader handle and trigger
- `motor.step` — servo disks

Pictograms are the `icon_*.png` files in `booklet/renders`, plus the cover image, screwdriver, and logo.

From `booklet/src` (after `pip install -r requirements.txt`):

```
python build_booklet.py --layout-only
```

That reuses the renders and writes `booklet/SO-ARM101_assembly_A5_v1.6.pdf`. Drop `--layout-only` to reconvert the STEP files and re-render the 3D pages.

## Packaging

- [Packaging layout (R3)](packing/SO-ARM101%20Visual%20layout%20R3.pdf)
- [Box dimensions (R2)](packing/SO-ARM101%20Box%20sizes%20R2.pdf)
- [EPE foam tray dimensions (R2)](packing/EPE%20SO-ARM101%20tray%20dimensions%20R2.png)

## Kitting

Warehouse box-in-box packing sheet and its source are in [kitting](kitting). Current sheet: [SO-ARM101_KITTING_BOXES_v0.7.pdf](kitting/SO-ARM101_KITTING_BOXES_v0.7.pdf).
