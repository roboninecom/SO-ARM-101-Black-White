"""Refresh steps.xlsx once or after each saved change to steps.json."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "steps.json"
TARGET = ROOT / "steps.xlsx"
EXPORT = ROOT / "illustrations/steps.mjs"
NODE = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe"


def sync(force=False):
    raw = SOURCE.read_bytes()
    steps = json.loads(raw)
    digest = hashlib.sha256(raw + EXPORT.read_bytes()).hexdigest().encode()
    with zipfile.ZipFile(TARGET) as book:
        if not force and book.comment == digest:
            return steps
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        result = Path(folder) / "steps.xlsx"
        subprocess.run([str(NODE) if NODE.exists() else "node", str(EXPORT), str(result)],
                       cwd=ROOT, check=True)
        final = Path(folder) / "final.xlsx"
        with zipfile.ZipFile(result) as source, zipfile.ZipFile(final, "w") as book:
            if "xl/worksheets/sheet1.xml" not in source.namelist():
                raise ValueError("Invalid Excel export")
            for item in source.infolist():
                data = source.read(item)
                if item.filename == "xl/workbook.xml" and b'calcPr' not in data:
                    data = data.replace(b'</x:workbook>', b'<x:calcPr calcMode="autoNoTable" '
                                        b'iterate="1" iterateCount="100" iterateDelta="0.001"/></x:workbook>')
                book.writestr(item, data)
            book.comment = digest
        if SOURCE.read_bytes() != raw:
            raise ValueError("steps.json changed during export")
        final.replace(TARGET)
    print("Updated steps.xlsx", flush=True)
    return steps


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if not args.watch:
        sync(args.force)
    else:
        previous = None
        while True:
            try:
                current = SOURCE.read_bytes()
                if previous != current:
                    sync()
                    previous = current
            except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
                print(f"Excel sync pending: {error}", flush=True)
                time.sleep(4)
            time.sleep(1)
