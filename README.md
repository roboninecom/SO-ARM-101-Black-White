# Robonine SO-ARM101 Black & White

3D printing projects, assembly instructions and packaging drawings for Robonine’s black-and-white version of the SO-ARM101 robot arm.

[Bill of materials](docs/bom.md) · [3D printing and STEP files](docs/printing.md) · [Assembly booklet (PDF)](assembly-booklet/SO-ARM101_assembly_A5_v1.7.pdf)

## 3D printing

The [printing guide](docs/printing.md) lists every part by arm, shows the inventory page and links to both STEP assemblies. Open the `.3mf` projects in Bambu Studio and check the printer and filament settings before slicing.

| Project | File |
| --- | --- |
| Leader arm | [SO-ARM101_Leader_Robo9.3mf](printing_parts/3mf/SO-ARM101_Leader_Robo9.3mf) |
| Follower arm | [SO-ARM101_Follower_Robo9.3mf](printing_parts/3mf/SO-ARM101_Follower_Robo9.3mf) |
| Robonine logo with a black base | [logo_black_base.3mf](printing_parts/3mf/logo_black_base.3mf) |
| Robonine logo with a white base | [logo_white_base.3mf](printing_parts/3mf/logo_white_base.3mf) |
| Colored figures | [colored_figures.3mf](printing_parts/3mf/colored_figures.3mf) |
| ArUco cube | [aruco_cube.3mf](printing_parts/3mf/aruco_cube.3mf) |

![Preview of the SO-ARM101 print projects](printing_parts/3mf/3mf%20files%20preview.PNG)

## Assembly booklet v1.7

[Download the Leader + Follower booklet (A5 PDF)](assembly-booklet/SO-ARM101_assembly_A5_v1.7.pdf) or [browse the 32 page images](assembly-booklet/leader-follower/pages/).

The booklet covers both arms in 23 assembly steps. The servo ID diagrams on PDF pages 5 and 19 highlight the cables in yellow. Page 32 includes the software QR code and Robonine contact details. PNG filenames follow PDF page order. Printed page 1 follows the cover.

For a folded A5 booklet, print all 32 pages in booklet mode on eight double-sided A4 sheets.

### Build from the repository root

Use Python 3.10+, Node.js and FreeCAD 1.1. See the [build guide](illustrations/README.md) for setup and individual page edits.

```powershell
python -m pip install -r requirements.txt
python illustrations/build.py
```

Review the preview in `_preview/v1.7/`. To publish the PDF and all PNGs to [assembly-booklet](assembly-booklet/), run `python illustrations/build.py --reuse-views --publish` after rendering. After replacing either [STEP assembly](step/README.md), rebuild with `python illustrations/build.py --refresh` first.

### Edit the instructions

- Edit [steps.json](steps.json) for parts, servo IDs and hardware. Count preparation screws separately from fasteners installed during assembly.
- Each build refreshes [steps.xlsx](steps.xlsx) when the JSON changes. Run `python illustrations/sync_steps.py --watch` for live updates. The exporter requires `@oai/artifact-tool`.
- Edit [views.py](illustrations/views.py) for 3D views and [booklet.py](illustrations/booklet.py) for page layout. The [layout assets](illustrations/assets/) include the v1.5 PDF, wordmark and part icons.

The [archived v1.6 project](assembly-booklet/archive/booklet/) is independent of the current build.

## Packaging

- [Packaging layout (R3)](packing/SO-ARM101%20Visual%20layout%20R3.pdf)
- [Box dimensions (R2)](packing/SO-ARM101%20Box%20sizes%20R2.pdf)
- [EPE foam tray dimensions (R2)](packing/EPE%20SO-ARM101%20tray%20dimensions%20R2.png)

## Kitting

Warehouse box-in-box packing sheet and its source are in [kitting](kitting). Current sheet: [SO-ARM101_KITTING_BOXES_v0.7.pdf](kitting/SO-ARM101_KITTING_BOXES_v0.7.pdf).
