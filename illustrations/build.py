"""Build the combined SO-ARM101 v1.7 A5 booklet."""
import argparse
from sync_steps import sync
import os
from pathlib import Path
import subprocess

from booklet import build_booklet
from views import render

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "_preview"
FREECAD = os.getenv("FREECAD_PYTHON", r"C:\Program Files\FreeCAD 1.1\bin\python.exe")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--refresh", action="store_true", help="Rebuild both STEP caches")
    modes.add_argument("--reuse-views", "--layout-only", action="store_true", help="Use rendered geometry")
    parser.add_argument("--publish", action="store_true", help="Write the versioned PDF and page PNGs")
    args = parser.parse_args()
    steps = sync()
    if not args.reuse_views:
        for arm, rows in steps.items():
            folder = OUT / "views" / arm
            folder.mkdir(parents=True, exist_ok=True)
            source = ROOT / "step" / f"SO101 {arm}.STEP"
            cache = folder / "parts.npz"
            if args.refresh or any(not f.exists() or source.stat().st_mtime_ns > f.stat().st_mtime_ns
                                   for f in (cache,folder/"shells.npz")):
                subprocess.run([FREECAD,str(HERE/"extract.py"),str(source),str(cache)],check=True)
            render(folder,arm,rows)
    build_booklet(ROOT,steps,ROOT/"assembly-booklet" if args.publish else OUT/"v1.7")


if __name__ == "__main__":
    main()
