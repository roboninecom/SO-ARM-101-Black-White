# -*- coding: utf-8 -*-
"""Servo with top/bottom disks highlighted (CAD-native); no side disks."""
import pathlib
import importlib.util
import numpy as np
import trimesh

SRC = pathlib.Path(__file__).resolve().parent
REPO = SRC.parents[1]
CACHE = SRC / 'cad_cache'
OUT = REPO / 'booklet' / 'renders'

spec = importlib.util.spec_from_file_location('re_', SRC / 'render_engine.py')
RE = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RE)

GREY = (206, 202, 196)
KRAFT = (196, 152, 84)


def mesh_tris(m):
    if hasattr(m, 'to_mesh'):
        m = m.to_mesh()
    return np.asarray(m.triangles)


def disk_icon_mesh(od=0.020, id_=0.006, thick=0.0016, holes=4, hole_r=0.0012, hole_pcd=0.012):
    outer = trimesh.creation.cylinder(radius=od / 2, height=thick, sections=48)
    inner = trimesh.creation.cylinder(radius=id_ / 2, height=thick * 1.2, sections=32)
    disk = outer.difference(inner, engine='manifold')
    for i in range(holes):
        a = 2 * np.pi * i / holes + np.pi / 4
        h = trimesh.creation.cylinder(radius=hole_r, height=thick * 1.4, sections=16)
        h.apply_translation([(hole_pcd / 2) * np.cos(a), (hole_pcd / 2) * np.sin(a), 0])
        disk = disk.difference(h, engine='manifold')
    disk.apply_translation([0, 0, -thick / 2])
    return disk


# icon (standalone disk preview)
img = RE.render(
    [('disk', mesh_tris(disk_icon_mesh()), True)], {'disk': GREY},
    az=-40, el=35, width=640, ss=3, shadow=False, pad=0.15,
)
img.save(OUT / 'icon_servo_disk.png')
print('icon_servo_disk.png')

# --- motor CAD: split, paint top/bottom disks kraft ---
sc = trimesh.load(str(CACHE / 'ref_parts' / 'motor.glb'))
motor = sc.to_mesh() if hasattr(sc, 'to_mesh') else list(sc.geometry.values())[0]
parts = motor.split(only_watertight=False)

body_tris, disk_tris = [], []
for p in parts:
    e = np.sort(p.extents)
    c = p.centroid
    # flat round plates (~Ø20mm) at the dual-axis ends (±Z on this STEP)
    is_disk = (
        e[0] < 0.004          # thin
        and 0.016 < e[1] < 0.028
        and 0.016 < e[2] < 0.028
        and abs(c[2]) > 0.012  # near top/bottom of servo
    )
    t = mesh_tris(p)
    if len(t) == 0:
        continue
    (disk_tris if is_disk else body_tris).append(t)

print('disk chunks', len(disk_tris), 'body chunks', len(body_tris))
body = np.concatenate(body_tris) if body_tris else np.zeros((0, 3, 3))
disks = np.concatenate(disk_tris) if disk_tris else np.zeros((0, 3, 3))

scene = [('body', body, True), ('disks', disks, True)]
colors = {'body': GREY, 'disks': KRAFT}
img = RE.render(scene, colors, az=-55, el=28, width=1400, ss=3, pad=0.12)
img.save(OUT / 'servo_disks.png')
print('servo_disks.png')

# inset: focus on top disk (positive Z)
top_c = disks.reshape(-1, 3).mean(0) if len(disks) else np.zeros(3)
# prefer the +Z disk centroid
if len(disk_tris):
    cents = [t.reshape(-1, 3).mean(0) for t in disk_tris]
    top_c = max(cents, key=lambda c: c[2])
img = RE.render(
    scene, colors, az=-25, el=40, width=800, ss=3,
    focus=(*top_c.tolist(), 0.018), shadow=False, pad=0.10,
)
img.save(OUT / 'servo_disks_inset.png')
print('servo_disks_inset.png')
