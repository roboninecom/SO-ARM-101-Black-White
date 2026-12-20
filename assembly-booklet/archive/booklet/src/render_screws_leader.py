# -*- coding: utf-8 -*-
"""Leader handle (L8) + trigger (L9) from SO101 Screws Leader with exploded screws.

Booklet pages 26–27 (v1.4).
"""
import pathlib
import re
import importlib.util
from collections import defaultdict

import numpy as np
import trimesh

SRC = pathlib.Path(__file__).resolve().parent
REPO = SRC.parents[1]
CACHE = SRC / "cad_cache"
OUT = REPO / "booklet" / "renders"

spec = importlib.util.spec_from_file_location("re_", SRC / "render_engine.py")
RE = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RE)

GREY = (206, 202, 196)
KRAFT = (196, 152, 84)
SCREW = (160, 160, 168)
MOTOR_PLAIN = re.compile(r"motor_|sts3215")


def cad_to_render(p):
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], axis=-1)


def _inst(base, n):
    return base if n == 1 else f"{base}_{n - 1}"


def m3x5(n):
    return _inst("screws M3x5 x4", n)


def din7049(n):
    return _inst(
        "sheet metal screws_din_Tapping screw DIN 7049-ST2.2x4.5-C-H-N", n
    )


# L8 (p26): hand M3×5 + single 7049 _5 → chips M3×5 ×4 + M2×6 ×1
# L9 (p27): F8-same M3×5 + 7049 _1–_4 → chips M3×5 ×4 + M2×6 ×4
L8_SCREWS = [m3x5(10), din7049(5)]
L9_SCREWS = [m3x5(9), din7049(1), din7049(2), din7049(3), din7049(4)]

FAST = re.compile(
    r"ansi b18|screws m3|7045|7046|7049|din 912|din 7991|hex nut|socket|tapping|countersunk",
    re.I,
)
SKIP_TINY = re.compile(
    r"extruded|sod323|sot-23|user_library|qfn|sop-8|dc-005|"
    r"x2564|m2\.5_ff|c_0603|r_0603|solid\^|solid_|pcb|"
    r"2_1_200|3_1_2|5_1_2|_1_1_200|_2_1_2|_7_1_2|50375033|component\d",
    re.I,
)

ARM = [
    "base",
    "motor_j1",
    "holder_j1",
    "rotation_pitch",
    "holder_j2",
    "motor_j2",
    "upper_arm",
    "motor_j3",
    "under_arm",
    "holder_j4",
    "motor_j4",
    "motor_j5",
    "wrist",
]


def part_key(g: str):
    if FAST.search(g) or SKIP_TINY.search(g):
        return None
    if g == "STS3215" or g.startswith("STS3215"):
        return "sts3215"
    if "Base_SO101" in g:
        return "base"
    if "Base_08p" in g:
        return "holder_j1"
    if "Rotation_Pitch" in g:
        return "rotation_pitch"
    if "Motor_holder_SO101_Base" in g:
        return "holder_j2"
    if "Motor_holder_SO101_Wrist" in g:
        return "holder_j4"
    if "Upper_arm" in g:
        return "upper_arm"
    if "Under_arm" in g:
        return "under_arm"
    if "Wrist_Roll_Pitch" in g:
        return "wrist"
    if g.startswith("Wrist_Roll_SO101") or "Wrist_Roll_SO101" == g:
        return "wrist_leader"
    if "Handle_SO101" in g:
        return "handle"
    if "Trigger_SO101" in g:
        return "trigger"
    m = re.search(r"SCS215_7(?:_(\d))?_SO101", g)
    if m:
        idx = m.group(1)
        if idx is None:
            return "motor_j1"
        return f"motor_j{int(idx) + 1}"
    return None


def mesh_tris(mesh, T):
    m = mesh.copy()
    m.apply_transform(T)
    if not hasattr(m, "faces") or m.faces is None or len(m.faces) == 0:
        return None
    return cad_to_render(m.vertices)[m.faces]


print("loading", CACHE / "SO101_Screws_Leader.glb")
sc = trimesh.load(str(CACHE / "SO101_Screws_Leader.glb"))
bypart = defaultdict(lambda: ([], []))
screw_tris, screw_c = {}, {}
needed = set(L8_SCREWS + L9_SCREWS)

for node in sc.graph.nodes_geometry:
    T, gname = sc.graph[node]
    tris = mesh_tris(sc.geometry[gname], T)
    if tris is None:
        continue
    if gname in needed:
        screw_tris[gname] = tris
        screw_c[gname] = tris.reshape(-1, 3).mean(0)
    pk = part_key(gname)
    if pk is None:
        continue
    o, pl = bypart[pk]
    (pl if MOTOR_PLAIN.match(pk) else o).append(tris)

print("parts:", {k: len(v[0]) + len(v[1]) for k, v in sorted(bypart.items())})
for n in L8_SCREWS + L9_SCREWS:
    print(" ", "OK" if n in screw_tris else "MISS", n[:70])


def ptris(p, outlined=True):
    o, pl = bypart[p]
    src = o if outlined else pl
    if not src:
        src = pl if outlined else o
    return np.concatenate(src) if src else None


def build(done, kraft):
    scene, colors = [], {}
    for p in done:
        for outlined, suf in ((True, ""), (False, "_x")):
            t = ptris(p, outlined)
            if t is None:
                continue
            scene.append((p + suf, t, outlined))
            colors[p + suf] = GREY
    for p in kraft:
        for outlined, suf in ((True, ""), (False, "_x")):
            t = ptris(p, outlined)
            if t is None:
                continue
            scene.append((p + "_n" + suf, t, outlined))
            colors[p + "_n" + suf] = KRAFT
    return scene, colors


def add_screws(scene, colors, names):
    ts = [screw_tris[n] for n in names if n in screw_tris]
    if not ts:
        return
    scene.append(("exploded_screws", np.concatenate(ts), True))
    colors["exploded_screws"] = SCREW


def focus_of(parts, extra=None, pad=1.35):
    ts = []
    for p in parts:
        t = ptris(p, True)
        if t is None:
            t = ptris(p, False)
        if t is not None:
            ts.append(t.reshape(-1, 3))
    if extra is not None:
        ts.append(np.asarray(extra).reshape(-1, 3))
    pts = np.concatenate(ts)
    c = (pts.min(0) + pts.max(0)) / 2
    r = np.linalg.norm(pts.max(0) - pts.min(0)) / 2 * pad
    return (*c, r)


# --- L8: handle → wrist ---
done = list(ARM)
kraft = ["wrist_leader", "handle"]
scene, colors = build(done, kraft)
add_screws(scene, colors, L8_SCREWS)
extra = [screw_c[n] for n in L8_SCREWS if n in screw_c]
img = RE.render(scene, colors, az=-35, el=22, width=1500, ss=3)
img.save(OUT / "leader_wrist_handle.png")
foc = focus_of(kraft, extra)
img2 = RE.render(scene, colors, az=-35, el=22, width=900, ss=3, focus=foc, shadow=False)
img2.save(OUT / "leader_wrist_handle_inset.png")
print("saved leader_wrist_handle (+ inset)")

# --- L9: STS3215 (leader hand) + trigger — keep servo in CAD pose (no explode) ---
done = ARM + ["wrist_leader", "handle"]
kraft = ["sts3215", "trigger"]
scene, colors = build(done, kraft)
assert ptris("sts3215", False) is not None or ptris("sts3215", True) is not None, "STS3215 missing"
add_screws(scene, colors, L9_SCREWS)
extra = [screw_c[n] for n in L9_SCREWS if n in screw_c]
img = RE.render(scene, colors, az=-35, el=22, width=1500, ss=3)
img.save(OUT / "leader_trigger_motor.png")
foc = focus_of(["handle", "trigger", "sts3215", "wrist_leader"], extra if extra else None, pad=1.15)
img2 = RE.render(scene, colors, az=-20, el=18, width=900, ss=3, focus=foc, shadow=False)
img2.save(OUT / "leader_trigger_motor_inset.png")
print("saved leader_trigger_motor (+ inset), kraft=sts3215+trigger (in place)")
print("DONE leader screws pages")
