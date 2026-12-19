# -*- coding: utf-8 -*-
"""Follower steps F1–F10(+F9b) from SO101 Screws Follower (exploded screws)."""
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
CABLE = (170, 120, 110)
MOTOR_PLAIN = re.compile(r"motor_|cables")


def cad_to_render(p):
    """Y-up → Z-up, right-handed: (x,y,z) → (x, -z, y)."""
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], axis=-1)


def _inst(base: str, n: int) -> str:
    return base if n == 1 else f"{base}_{n - 1}"


def ansi_142(n: int) -> str:
    return _inst("ANSI B18.6.4 - 1-42 x 3_16 Steel Grade 2 Plain^SO101", n)


def ansi_048(n: int) -> str:
    return _inst("ANSI B18.6.4 - 0-48 x 3_16 Steel Grade 2 Plain^SO101", n)


def m3x5(n: int) -> str:
    return _inst("screws M3x5 x4", n)


def din912_m3(n: int) -> str:
    return _inst("socket head cap screw_din_DIN 912 M3 x 8 --- 8N", n)


def din912_m2(n: int) -> str:
    return _inst("socket head cap screw_din_DIN 912 M2 x 8 --- 8N", n)


def nut_m3(n: int) -> str:
    return _inst("hex nut style 1 gradeab_din_Hexagon Nut ISO 4032 - M3 - D - N", n)


def nut_m2(n: int) -> str:
    return _inst("hex nut style 1 gradeab_din_Hexagon Nut ISO 4032 - M2 - D - N", n)


def din7991_m3(n: int) -> str:
    # Board screws (booklet label M2.5×6; CAD name DIN 7991 M3×8)
    return _inst("socket countersunk head screw_din_DIN 7991 - M3 x 8 --- 8N", n)


# page -> fasteners (booklet page numbers after F9 split: F9b is page 15)
PAGE_SCREWS = {
    6: [ansi_142(1), ansi_142(2), ansi_048(1), ansi_048(2)],
    7: [ansi_142(3), ansi_142(4)],
    8: [m3x5(1), m3x5(2)],
    9: [ansi_142(5), ansi_142(6), ansi_142(7), ansi_142(8), m3x5(3), m3x5(4)],
    10: [ansi_142(9), ansi_142(10), ansi_142(11), ansi_142(12), m3x5(5), m3x5(6)],
    11: [ansi_142(13), ansi_142(14), ansi_142(15), ansi_142(16)],
    12: [ansi_142(17), ansi_142(18), m3x5(7), m3x5(8)],
    13: [nut_m3(1), nut_m3(2), m3x5(9)],
    # F9 jaw/motor
    14: [m3x5(10), m3x5(11), ansi_142(19), ansi_142(20), ansi_142(21), ansi_142(22)],
    # F9b camera kit (was part of old p14)
    15: [
        din912_m3(1),
        din912_m3(2),
        din912_m2(1),
        din912_m2(2),
        din912_m2(3),
        din912_m2(4),
        nut_m2(1),
        nut_m2(2),
        nut_m2(3),
        nut_m2(4),
    ],
    # F10 board (CAD: DIN 7991 M3×8; chip: M2.5×6)
    16: [din7991_m3(1), din7991_m3(2), din7991_m3(3), din7991_m3(4)],
}

# sid, page, kraft, focus, az  (+35 = left side for F8 nuts)
STEPS = [
    ("F1", 6, ["base", "motor_j1"], ["motor_j1"], -35),
    ("F2", 7, ["holder_j1"], ["holder_j1"], -35),
    ("F3", 8, ["rotation_pitch", "holder_j2"], ["rotation_pitch"], -35),
    ("F4", 9, ["motor_j2", "upper_arm"], ["upper_arm"], -35),
    ("F5", 10, ["motor_j3", "under_arm"], ["under_arm"], -35),
    ("F6", 11, ["holder_j4", "motor_j4"], ["holder_j4", "motor_j4"], -35),
    ("F7", 12, ["wrist", "motor_j5"], ["wrist"], -35),
    ("F8", 13, ["gripper_body"], ["gripper_body"], 35),  # left side for nuts
    ("F9", 14, ["moving_jaw", "motor_j6"], ["moving_jaw"], -35),
    ("F9b", 15, ["cam_mount", "camera"], ["camera", "cam_mount"], -35),
    ("F10", 16, ["board", "cables"], ["board"], -35),
]

FAST = re.compile(
    r"ansi b18|screws m3|7045|7046|din 912|hex nut|socket head|countersunk",
    re.I,
)
SKIP_TINY = re.compile(
    r"extruded|sod323|sot-23|user_library|qfn|sop-8|dc-005|"
    r"x2564|m2\.5_ff|c_0603|r_0603|solid\^|solid_|"
    r"2_1_200|3_1_2|5_1_2|_1_1_200|_2_1_2|_7_1_2",
    re.I,
)


def part_key(g: str):
    if FAST.search(g) or SKIP_TINY.search(g):
        return None
    gl = g.lower()
    if "camera_wrist_mount" in gl or g.startswith("SO-ARM101_camera"):
        return "cam_mount"
    if "gc2093" in gl or "camera module" in gl:
        return "camera"
    if "WaveShare_Mounting" in g or g.startswith("Board^"):
        return "board"
    if re.match(r"Component\d", g) or "50375033" in g:
        return "cables"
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
    if "Moving_Jaw" in g:
        return "moving_jaw"
    if "Wrist_Roll_Pitch" in g:
        return "wrist"
    if "Wrist_Roll_Follower" in g:
        return "gripper_body"
    m = re.search(r"SCS215_7(?:_(\d))?_SO101", g)
    if m:
        idx = m.group(1)
        return "motor_j1" if idx is None else f"motor_j{int(idx) + 1}"
    return None


def mesh_tris(mesh, T):
    m = mesh.copy()
    m.apply_transform(T)
    if not hasattr(m, "faces") or m.faces is None or len(m.faces) == 0:
        return None
    return cad_to_render(m.vertices)[m.faces]


print("loading", CACHE / "SO101_Screws_Follower.glb")
sc = trimesh.load(str(CACHE / "SO101_Screws_Follower.glb"))

bypart = defaultdict(lambda: ([], []))
screw_tris, screw_c = {}, {}
needed = {n for names in PAGE_SCREWS.values() for n in names}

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
for pg, names in sorted(PAGE_SCREWS.items()):
    miss = [n for n in names if n not in screw_tris]
    print(f"page {pg}: {len(names)} fasteners, missing={len(miss)}")


def ptris(p, outlined=True):
    o, pl = bypart[p]
    src = o if outlined else pl
    if not src:
        src = pl if outlined else o
    return np.concatenate(src) if src else None


def build_upto(done, kraft):
    scene, colors = [], {}
    for p in done:
        for outlined, suf in ((True, ""), (False, "_x")):
            t = ptris(p, outlined)
            if t is None:
                continue
            scene.append((p + suf, t, outlined))
            colors[p + suf] = (205, 190, 186) if p == "cables" else GREY
    for p in kraft:
        for outlined, suf in ((True, ""), (False, "_x")):
            t = ptris(p, outlined)
            if t is None:
                continue
            scene.append((p + "_n" + suf, t, outlined))
            colors[p + "_n" + suf] = CABLE if p == "cables" else KRAFT
    return scene, colors


def add_screws(scene, colors, names):
    ts = [screw_tris[n] for n in names if n in screw_tris]
    if not ts:
        return
    scene.append(("exploded_screws", np.concatenate(ts), True))
    colors["exploded_screws"] = SCREW


def focus_of(parts, extra=None, pad=1.3):
    ts = []
    for p in parts:
        t = ptris(p, True)
        if t is None:
            t = ptris(p, False)
        if t is not None:
            ts.append(t.reshape(-1, 3))
    if extra is not None and len(extra):
        ts.append(np.asarray(extra).reshape(-1, 3))
    if not ts:
        return (0, 0, 0, 0.05)
    pts = np.concatenate(ts)
    c = (pts.min(0) + pts.max(0)) / 2
    r = np.linalg.norm(pts.max(0) - pts.min(0)) / 2 * pad
    return (*c, r)


done = []
for sid, page, new, fg, az in STEPS:
    names = PAGE_SCREWS.get(page, [])
    scene, colors = build_upto(done, new)
    add_screws(scene, colors, names)
    img = RE.render(scene, colors, az=az, el=22, width=1500, ss=3)
    img.save(OUT / f"step_{sid}.png")
    extra = [screw_c[n] for n in names if n in screw_c]
    foc = focus_of(fg, extra if extra else None, pad=1.45 if "F8" in sid or "F9" in sid else 1.3)
    img2 = RE.render(
        scene, colors, az=az, el=22, width=900, ss=3, focus=foc, shadow=False
    )
    img2.save(OUT / f"step_{sid}_inset.png")
    print(sid, f"page {page}: x{len(names)} kraft={new} az={az}")
    done += new

print("DONE follower steps")
