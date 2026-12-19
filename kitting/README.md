# SO-ARM101 kitting instruction

Source for the box-in-box packing sheet used at the Dongguan warehouse.

Current sheet: `SO-ARM101_KITTING_BOXES_v0.7.pdf` (English, with simplified Chinese).

## What is in this folder

- `build_kitting_instruction.py` — builds the PDF
- `kitting_zh.py` — simplified Chinese strings
- `Kitting 101.xlsx` — part list and quantities
- `parts-icons/` — part thumbnails
- `box-packing/` — photos of how parts sit in each inner box
- `pages/` — the nine sheets as images, plus the outer-carton layout and the sticker preview
- `archive/` — earlier sheets and the sample the layout was based on

## Rebuild

Windows, with Segoe UI and Microsoft YaHei installed:

```
pip install pymupdf pillow fonttools
python build_kitting_instruction.py
```

Tested with PyMuPDF 1.28.0 and Pillow 12.3.0. The script writes `SO-ARM101_KITTING_BOXES_v0.7.pdf` next to itself.
