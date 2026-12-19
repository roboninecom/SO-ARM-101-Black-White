# SO-ARM101 combined A5 assembly instruction v1.7

The renderer adapts the [SO-ARM102 projection and depth test](https://github.com/roboninecom/SO-ARM-102-Kitting-Assembly-Instruction/tree/97e3c93/illustrations) to the two [SO101 STEP assemblies](../step/README.md). It writes PNG directly. The layout uses the [v1.5 PDF](assets/SO-ARM101_assembly_A5_v1.5.pdf), the existing Robonine wordmark and the previous mounting illustration in `mount.png`. The [archived v1.6 project](../assembly-booklet/archive/booklet/) is independent. The current build reads the wordmark and [part icons](assets/icons/) from `illustrations/assets/`.

## Rebuild

Use Python 3.10 or later, Node.js on PATH and FreeCAD 1.1 with Python, Part and NumPy. Set FREECAD_PYTHON if the interpreter differs from C:\Program Files\FreeCAD 1.1\bin\python.exe. Run from the repository root.

```powershell
python -m pip install -r requirements.txt
python illustrations/build.py
```

The preview is in `_preview/v1.7`. Use `--refresh` after a STEP re-export. Check the new solid IDs and surfaces against `views.py` before relying on the result. The two assemblies have different indexing, even for shared operations. Extraction saves solids in parts.npz and open surfaces in shells.npz. IDs from 300 refer to surfaces.

## Revise a page

- Edit `views.py` for individual parts, camera position, explosion distances, arrows or close-ups. Use `python illustrations/views.py F9b L8` to rerender selected steps with existing caches. Pass `overview` to regenerate the complete arms, servo views and motor coordinates. Pass `disks` to regenerate the two disk thumbnails.
- Edit `booklet.py` for page layout, callouts, card crops or labels. Use `python illustrations/build.py --reuse-views` to preview the layout after rendering.
- Run `python illustrations/build.py --reuse-views --publish` to update the [PDF](../assembly-booklet/SO-ARM101_assembly_A5_v1.7.pdf) and [32 page images](../assembly-booklet/leader-follower/pages/). Numbered files match PDF positions. Printed page numbers are one lower, with the cover excluded.

| PDF pages | Content |
| --- | --- |
| 1–4 | Cover, power and tools, inventory, legend |
| 5–6 | Follower motor IDs, setup QR code and servo preparation |
| 7–18 | Follower F1–F9, F9b, F10 (board), F11 (logo) |
| 19 | Leader motor IDs and model numbers |
| 20–30 | Leader L1–L9, L10 (board), L11 (logo) |
| 31 | Mounting |
| 32 | Software and contacts |

## Source details

### Excel synchronization

Keep `steps.xlsx` in the root as the formatted workbook. Every build runs
`python illustrations/sync_steps.py` before rendering, including layout-only builds.
For immediate updates on save, run `python illustrations/sync_steps.py --watch`
while editing. Stop with Ctrl+C. Close Excel to allow a pending replacement.
Use `--force` for a manual refresh. The exporter uses Node and
`@oai/artifact-tool` from the Codex runtime or the local Node installation.
Each export replaces the workbook only after the new file has been written.

The printed step number follows row order. The JSON IDs are stable even when
they differ from printed numbers. Column T counts preparation screws once per
servo. Add these to the hardware in columns J–O for the full inventory.

The [step list](../steps.json) supplies IDs, parts and fastener counts. The workbook is generated from JSON during builds. The parts cards use the original SO-ARM101 icons, two disk views from STEP and logo thumbnails from kitting. The inventory shows twelve M3×6 servo kit screws, including ten for IDs 1–4 and 6 on both arms. The two ID5 screws appear separately in step 8 of each arm. Each arm uses four M2.5×6 board screws and four M2×6 self-tapping logo screws.

Motor IDs follow the gear ratio order in v1.5. Model numbers and ratings come from the kitting v0.7 servo list. The setup QR code points to the same motor ID tool as SO-ARM102. The 5V and 12V tags identify the two kit power supplies.

The servo preparation screw and the ID5 centre screws use an axial fastener from the assemblies for illustration. The supplied STEP exports have pre-offset fasteners. The renderer aligns them before applying each illustrated separation. Fastener guides follow the normal to a head or shoulder face. The target is the installed part for a joint crossing the separation, or the displaced part when assembling a separate unit.
