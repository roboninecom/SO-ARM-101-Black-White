"""Run with FreeCAD Python. Adapted from SO-ARM102 leader_mesh.py."""
import csv
from pathlib import Path
import sys

import FreeCAD
import Part
import numpy as np


def extract(source, target):
    shape = Part.read(str(source))
    solids = shape.Solids
    if not solids:
        raise ValueError(f"No solids in {source}")
    def surfaces(node):
        if node.ShapeType == "Solid":
            return
        if node.ShapeType in ("Compound", "CompSolid"):
            for child in node.childShapes():
                yield from surfaces(child)
        else:
            box = node.BoundBox
            if max(box.XLength, box.YLength, box.ZLength) >= 4 and node.Faces:
                yield node

    data = {}
    shells = {}
    if len(solids) >= 300:
        raise ValueError("Check the solid ID map before using this export")
    with target.with_suffix(".csv").open("w", newline="") as stream:
        rows = csv.writer(stream)
        rows.writerow(["id", "x_mm", "y_mm", "z_mm", "dx_mm", "dy_mm", "dz_mm"])
        for i, solid in [*enumerate(solids), *enumerate(surfaces(shape), 300)]:
            box = solid.BoundBox
            rows.writerow([i, *np.round([*box.Center, box.XLength, box.YLength, box.ZLength], 3)])
            solid.tessellate(.04)
            points, triangles = [], []
            for face_id, face in enumerate(solid.Faces):
                vertices, indices = face.tessellate(.04)
                if indices:
                    triangles.append(np.column_stack((np.asarray(indices) + len(points),
                                                      np.full(len(indices), face_id))))
                    points.extend(list(v) for v in vertices)
            if not triangles:
                continue
            collection = data if i < 300 else shells
            collection[f"v{i}"] = np.asarray(points)
            collection[f"t{i}"] = np.vstack(triangles).astype(np.int32)
    np.savez(target.with_name("shells.npz"), **shells)
    np.savez(target, **data)
    print(f"{source.name}: {len(solids)} solids")


if __name__ == "__main__":
    extract(Path(sys.argv[1]), Path(sys.argv[2]))
