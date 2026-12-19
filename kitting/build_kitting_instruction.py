# -*- coding: utf-8 -*-
"""English kitting instruction for SO-ARM101. Chinese can be added later."""
import io
from pathlib import Path

import fitz
from PIL import Image

from kitting_zh import CAP, PARTS, S

ROOT = Path(__file__).resolve().parent
ICONS = ROOT / "parts-icons"
PACKING = ROOT / "box-packing"
LAYOUT = ROOT / "pages" / "Box layout.jpg"
STICKER = ROOT / "pages" / "box_sticker_preview.jpg"


def packing_photo(_box, filename):
    return PACKING / filename
OUT = ROOT / "SO-ARM101_KITTING_BOXES_v0.7.pdf"
REG = r"C:\Windows\Fonts\segoeui.ttf"
BOL = r"C:\Windows\Fonts\segoeuib.ttf"
YAHEI_SRC = r"C:\Windows\Fonts\msyh.ttc"
YAHEI_SUB = ROOT / "fonts" / "yahei_subset.ttf"


def ensure_yahei_subset():
    """Embed only the Chinese characters this sheet uses, not the whole YaHei file."""
    sources = [ROOT / "kitting_zh.py", Path(__file__).resolve()]
    newest = max(p.stat().st_mtime for p in sources)
    if YAHEI_SUB.exists() and YAHEI_SUB.stat().st_size > 10000 and YAHEI_SUB.stat().st_mtime >= newest:
        return YAHEI_SUB
    from fontTools.subset import Options, Subsetter
    from fontTools.ttLib import TTFont

    text = "".join(list(S.values()) + list(PARTS.values()) + list(CAP.values()))
    chars = "".join(sorted(ch for ch in set(text) if ord(ch) > 127))
    font = TTFont(YAHEI_SRC, fontNumber=0)
    options = Options()
    options.layout_features = ["kern"]
    options.hinting = False
    options.desubroutinize = True
    options.drop_tables = ["DSIG"]
    subsetter = Subsetter(options=options)
    subsetter.populate(text=chars)
    subsetter.subset(font)
    YAHEI_SUB.parent.mkdir(exist_ok=True)
    font.save(YAHEI_SUB)
    return YAHEI_SUB


YAHEI = ensure_yahei_subset()

W, H = 595.27, 841.89
M = 32
CONTENT_W = W - 2 * M
BOTTOM = H - 36

INK = (0.11, 0.13, 0.15)
MUTED = (0.36, 0.40, 0.44)
BLUE = (0.11, 0.32, 0.56)
RULE = (0.75, 0.78, 0.82)
HEADBG = (0.91, 0.94, 0.97)
ROWALT = (0.965, 0.972, 0.978)
BEIGE = (0.93, 0.89, 0.80)
BROWN = (0.55, 0.40, 0.26)
FRAME = (0.45, 0.32, 0.20)
WHITE = (1, 1, 1)
EMPTY_FILL = (0.96, 0.96, 0.94)

CSS = """
@font-face {font-family: segoe; src: url(C:/Windows/Fonts/segoeui.ttf);}
@font-face {font-family: segoeb; src: url(C:/Windows/Fonts/segoeuib.ttf);}
@font-face {font-family: yahei; src: url(%s);}
body {font-family: segoe; font-size: 9.2pt; color: #1c2126; line-height: 1.32; margin: 0;}
b {font-family: segoeb;}
.zh {font-family: yahei; color: #5a636c;}
h1 {font-family: segoeb; font-size: 16pt; margin: 0 0 1pt 0; color: #1c2126;}
.sub {font-size: 9.5pt; color: #5a636c; margin: 0;}
.blue {font-family: segoeb; color: #1c5194;}
.red {font-family: segoeb; color: #ad221c;}
.small {font-size: 7.5pt; color: #5a636c;}
.muted {color: #5a636c;}
""" % YAHEI.as_posix()

FONT_REG = fitz.Font(fontfile=REG)
FONT_BOL = fitz.Font(fontfile=BOL)


def jpeg_bytes(path, max_w, quality=52):
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        nh = max(1, int(im.height * max_w / im.width))
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue(), im.size


def trim_icon(path, max_w=280):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    comp = Image.alpha_composite(bg, im).convert("RGB")
    gray = comp.convert("L")
    mask = gray.point(lambda p: 255 if p < 246 else 0)
    bbox = mask.getbbox()
    if bbox:
        pad = 12
        x0, y0, x1, y1 = bbox
        comp = comp.crop((
            max(0, x0 - pad), max(0, y0 - pad),
            min(comp.width, x1 + pad), min(comp.height, y1 + pad),
        ))
    if comp.width > max_w:
        nh = max(1, int(comp.height * max_w / comp.width))
        comp = comp.resize((max_w, nh), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    comp.save(buf, format="JPEG", quality=68, optimize=True)
    return buf.getvalue(), comp.size


ICON_CACHE = {}
PHOTO_CACHE = {}


def icon_stream(filename):
    if filename not in ICON_CACHE:
        ICON_CACHE[filename] = trim_icon(ICONS / filename)
    return ICON_CACHE[filename]


def photo_stream(path, max_w=860, quality=52):
    key = (str(path), max_w, quality)
    if key not in PHOTO_CACHE:
        PHOTO_CACHE[key] = jpeg_bytes(path, max_w, quality)
    return PHOTO_CACHE[key]


class Doc:
    def __init__(self):
        self.doc = fitz.open()
        self.page = None
        self.y = M

    def new(self):
        self.page = self.doc.new_page(width=W, height=H)
        self.page.insert_font(fontname="reg", fontfile=REG)
        self.page.insert_font(fontname="bol", fontfile=BOL)
        self.y = M
        return self.page

    def html(self, html, h=80, extra_css=""):
        rect = fitz.Rect(M, self.y, W - M, min(BOTTOM, self.y + h))
        spare, scale = self.page.insert_htmlbox(rect, html, css=CSS + extra_css)
        self.y += rect.height - spare
        if scale < 0.98:
            print("SHRINK page %d scale %.2f y %.0f" % (self.doc.page_count, scale, rect.y0))
        return scale

    def gap(self, n=8):
        self.y += n

    def center(self, s, rect, size=9, font="reg", color=INK):
        f = FONT_BOL if font == "bol" else FONT_REG
        tw = f.text_length(s, fontsize=size)
        if tw > rect.width - 4:
            size = size * (rect.width - 4) / tw
            tw = f.text_length(s, fontsize=size)
        x = rect.x0 + (rect.width - tw) / 2
        y = rect.y0 + (rect.height + size * 0.7) / 2
        self.page.insert_text((x, y), s, fontname=font, fontsize=size, color=color)

    def fit_image(self, rect, stream, size):
        iw, ih = size
        pad = 3
        inner = fitz.Rect(rect.x0 + pad, rect.y0 + pad, rect.x1 - pad, rect.y1 - pad)
        scale = min(inner.width / iw, inner.height / ih)
        w, h = iw * scale, ih * scale
        x = inner.x0 + (inner.width - w) / 2
        y = inner.y0 + (inner.height - h) / 2
        box = fitz.Rect(x, y, x + w, y + h)
        self.page.insert_image(box, stream=stream)
        return box


def footers(doc):
    n = doc.page_count
    for i, page in enumerate(doc, start=1):
        page.insert_font(fontname="reg", fontfile=REG)
        y = H - 18
        page.draw_line(fitz.Point(M, y - 8), fitz.Point(W - M, y - 8), color=RULE, width=0.5)
        page.insert_htmlbox(
            fitz.Rect(M, y - 10, W - M - 40, y + 4),
            "<p style='margin:0'>Robonine | SO-ARM101 | kitting, box-in-box packaging "
            "<span class='zh'>%s</span></p>" % S["footer"],
            css=CSS + " body {font-size: 7.5pt; color: #5c666f;}",
        )
        label = "%d / %d" % (i, n)
        tw = FONT_REG.text_length(label, fontsize=7.5)
        page.insert_text((W - M - tw, y), label, fontname="reg", fontsize=7.5, color=MUTED)


def draw_plan(doc, rect, cells, notes=True):
    page = doc.page
    page.draw_rect(rect, color=FRAME, fill=BROWN, width=1.5)
    inner = fitz.Rect(rect.x0 + 4, rect.y0 + 4, rect.x1 - 4, rect.y1 - 4)
    gap = 2.0
    for x0, y0, x1, y1, num, note, empty in cells:
        r = fitz.Rect(
            inner.x0 + x0 * inner.width + gap,
            inner.y0 + y0 * inner.height + gap,
            inner.x0 + x1 * inner.width - gap,
            inner.y0 + y1 * inner.height - gap,
        )
        if empty:
            page.draw_rect(r, color=(0.55, 0.55, 0.52), fill=EMPTY_FILL, width=0.9, dashes="[3 2]")
        else:
            page.draw_rect(r, color=None, fill=BEIGE, width=0)
        show = notes and r.height > 52 and r.width > 58
        num_size = 18 if r.height > 80 else (13 if r.height > 40 else 11)
        if show:
            doc.center(num, fitz.Rect(r.x0, r.y0, r.x1, r.y0 + r.height * 0.58), size=num_size, font="bol", color=BLUE)
            doc.center(note, fitz.Rect(r.x0 + 3, r.y0 + r.height * 0.52, r.x1 - 3, r.y1 - 2), size=7.5, font="reg", color=INK)
        else:
            doc.center(str(num), r, size=num_size, font="bol", color=BLUE)


def front_label(doc, rect):
    doc.center("front  (flap side)", fitz.Rect(rect.x0, rect.y1 + 1, rect.x1, rect.y1 + 13), size=8, font="reg", color=MUTED)


LAYER1 = [
    (0.00, 0.00, 0.46, 1.00, "2", "printed parts", False),
    (0.46, 0.00, 0.62, 1.00, "3", "4 clamps", False),
    (0.62, 0.00, 1.00, 1.00, "1", "printed parts", False),
]
LAYER4 = [
    (0.00, 0.00, 1.00, 1.00, "4", "empty, on top of boxes 1-3", True),
]
LAYER2 = [
    (0.00, 0.00, 0.57, 0.36, "7", "camera and figures", False),
    (0.00, 0.36, 0.57, 1.00, "6", "power and packets", False),
    (0.57, 0.00, 1.00, 1.00, "5", "12 servos in their boxes", False),
]

# short name, excel name, qty, icon or None
BOX1 = [
    ("Base motor holder", "Base_motor_holder_SO102", 2, "Base_motor_holder_SO102.png"),
    ("Motor holder, base", "Motor_holder_SO101_Base", 2, "Motor_holder_SO101_Base.png"),
    ("Motor holder, wrist", "Motor_holder_SO101_Wrist", 2, "Motor_holder_SO101_Wrist.png"),
    ("Under arm", "Under_arm_SO101", 2, "Under_arm_SO101.png"),
    ("Upper arm", "Upper_arm_SO101", 2, "Upper_arm_SO101.png"),
    ("Waveshare mounting plate", "WaveShare_Mounting_Plate_SO102", 2, "WaveShare_Mounting_Plate_SO102.png"),
    ("Wrist roll", "Wrist_Roll_SO101", 1, "Wrist_Roll_SO101.png"),
]
BOX2 = [
    ("Base", "Base_SO102", 2, "Base_SO102.png"),
    ("Handle", "Handle_SO101", 1, "Handle_SO101.png"),
    ("Logo", "Logo", 2, "r9_logo.PNG"),
    ("Moving jaw", "Moving_Jaw_SO101", 1, "Moving_Jaw_SO101.png"),
    ("Rotation pitch", "Rotation_Pitch_SO102", 2, "Rotation_Pitch_SO102.png"),
    ("Camera wrist mount", "SO-ARM101_camera_wrist_mount", 1, "SO-ARM101_camera_wrist_mount.png"),
    ("Trigger", "Trigger_SO101", 1, "Trigger_SO101.png"),
    ("Wrist roll follower", "Wrist_Roll_Follower_SO101", 1, "Wrist_Roll_Follower_SO101.png"),
    ("Wrist roll pitch", "Wrist_Roll_Pitch_SO101", 2, "Wrist_Roll_Pitch_SO101.png"),
]
BOX3 = [("Clamp, 3 inch", "Clamp 3-inch", 4, None)]
BOX4 = [
    ("Camera OV2735 packet", "Packet Camera OV2735", 1, None),
    ("Bus servo adapter packet", "Packet Bus Servo Adapter", 2, None),
    ("Packet (12x Black servo cables)", "Packet (12x Black servo cables)", 1, None),
]
BOX5 = [("Servo in its own box. Do not open.", "Servo in box", 12, None)]
SERVOS = [
    ("SO101-SERVO-C018", "STS3215-C018 (1:345, 12V)", 6),
    ("SO101-SERVO-C001", "STS3215-C001 (1:345, 7.4V)", 1),
    ("SO101-SERVO-C044", "STS3215-C044 (1:191, 7.4V)", 2),
    ("SO101-SERVO-C046", "STS3215-C046 (1:147, 7.4V)", 3),
]
BOX6 = [
    ("Power supply 5 V 4 A", "5V 4A desktop PSU (C8)", 1, None),
    ("Power supply 12 V 5 A", "12V 5A desktop PSU (C8)", 1, None),
    ("IEC C7 AC cord", "IEC C7 AC cord (1 m)", 2, None),
    ("Packet: 2x USB-C cable + 2x USB adapter", "Packet (2x USB type C cable + 2x USB adapter)", 1, None),
    ("Screw set packet", "Packet screw set", 1, None),
]
BOX7 = [
    ("ArUco cube, 3D-printed", "Aruco cube 3d-printed", 1, None),
    ("Walls, 3D-printed", "Walls 3d-printed", 6, None),
    ("Cone, 3D-printed", "Cone 3d-printed", 1, None),
    ("Cube, 3D-printed", "Cube 3d-printed", 3, None),
    ("Cylinder, 3D-printed", "Cylinder 3d-printed", 3, None),
    ("Hex nut, 3D-printed", "Hex nut 3d-printed", 3, None),
]


def page_overview(doc):
    doc.new()
    doc.html(
        "<h1>SO-ARM101 kitting: one kit, one carton</h1>"
        "<p class='sub'>Pack the numbered boxes, then place them in two layers.</p>",
        h=46,
    )
    doc.gap(4)
    doc.html(
        "<p>Seven numbered boxes go into the outer carton in two layers, then the lid. "
        "Layer 1, on the bottom: box 2 on the left, box 3 in the narrow middle, box 1 on the right. "
        "Empty box 4 lies on top of boxes 1-3. "
        "Layer 2: box 6 at the front-left, box 7 behind it, box 5 on the right. "
        "Pack each box from its card and the placement pictures, then set the boxes as on the plan. "
        "On the layout picture the outer carton is marked 0.</p>",
        h=92,
    )
    doc.gap(8)

    rows = [
        ("You need", "Qty", True),
        ("Outer carton (marked 0 on the layout picture)", "1", False),
        ("Lid", "1", False),
        ("Numbered boxes 1-7", "7", False),
        ("Paper for gaps, tape", "--", False),
    ]
    x0, x1 = M, W - M
    y = doc.y
    for i, (a, b, head) in enumerate(rows):
        rh = 18 if head else 16.5
        bg = HEADBG if head else (WHITE if i % 2 else ROWALT)
        doc.page.draw_rect(fitz.Rect(x0, y, x1, y + rh), color=RULE, fill=bg, width=0.4)
        doc.page.insert_text((x0 + 6, y + rh - 5), a, fontname="bol" if head else "reg", fontsize=8.5, color=INK)
        fnt = FONT_BOL if head else FONT_REG
        tw = fnt.text_length(b, fontsize=8.5)
        doc.page.insert_text((x1 - 10 - tw, y + rh - 5), b, fontname="bol" if head else "reg", fontsize=8.5, color=INK)
        y += rh
    doc.y = y + 8

    steps = [
        ("1",
         "Open the carton. The flap is the front. Every plan below is drawn with the front at the bottom.",
         None),
        ("2",
         "Layer 1, on the bottom: box 2 left, box 3 in the middle, box 1 right. Lids closed, numbers up. Then set empty box 4 on top of them. It covers all three.",
         "l1"),
        ("3",
         "Layer 2, on top of box 4. Box 6 at the front-left, box 7 behind box 6, box 5 on the whole right side. Box 5 holds twelve servos, each still in its own box.",
         "l2"),
        ("4",
         "Put the lid on, close the flaps and tape the carton. Fill every gap with paper so nothing rattles.",
         None),
    ]
    for num, text, kind in steps:
        top = doc.y
        block_h = 72
        doc.page.draw_line(fitz.Point(M, top), fitz.Point(W - M, top), color=RULE, width=0.4)
        doc.page.insert_text((M + 1, top + 24), num, fontname="bol", fontsize=16, color=BLUE)
        right = M + 330 if kind else W - M
        doc.page.insert_htmlbox(
            fitz.Rect(M + 26, top + 6, right, top + block_h - 4),
            "<p style='margin:0'>%s</p>" % text,
            css=CSS + " body {font-size: 8.5pt; line-height: 1.28;}",
        )
        if kind:
            plan = fitz.Rect(M + 342, top + 8, W - M, top + block_h - 6)
            draw_plan(doc, plan, LAYER1 if kind == "l1" else LAYER2, notes=False)
        doc.y = top + block_h

    doc.gap(6)
    doc.page.insert_htmlbox(
        fitz.Rect(M, doc.y, W - M, doc.y + 36),
        "<p class='red' style='margin:0'>Do not turn a box over. Servos stay in their own boxes. Do not open them. "
        "Fill gaps inside a box and between boxes with paper. Nothing may rattle.</p>",
        css=CSS + " body {font-size: 8.5pt; line-height: 1.25;}",
    )


def page_layout_photo(doc):
    doc.new()
    doc.html(
        "<h1>Where each box goes (Packing SKU: SO101-BOX0)</h1>"
        "<p class='sub'>%s</p>" % S["where"],
        h=40,
    )
    doc.gap(1)
    doc.html(
        "<p style='margin:0'><b>Packing order</b><br><span class='zh'>%s</span></p>" % S["packing_order"],
        h=28,
    )
    doc.gap(2)
    steps = [
        ("Take the outer carton and put in the EPE foam walls and floor.", S["step1"]),
        ("Pack layer 1: boxes 1-4.", S["step2"]),
        ("Pack layer 2: boxes 5-7.", S["step3"]),
        ("Put in the A5 booklet and the EPE foam lid, then close the carton.", S["step4"]),
    ]
    for i, (text, zh) in enumerate(steps, start=1):
        top = doc.y
        doc.page.insert_text((M + 2, top + 12), str(i), fontname="bol", fontsize=12, color=BLUE)
        doc.page.insert_htmlbox(
            fitz.Rect(M + 20, top, W - M, top + 28),
            "<p style='margin:0'>%s<br><span class='zh'>%s</span></p>" % (text, zh),
            css=CSS + " body {font-size: 9pt; line-height: 1.15;}",
        )
        doc.y = top + 28
    doc.gap(3)
    doc.html(
        "<p class='small'>On the picture, from the top: the lid, then layer 2 (boxes 6, 7 and 5), "
        "then box 4, then layer 1 (boxes 2, 3 and 1), then outer carton 0.<br>"
        "<span class='zh'>%s</span></p>" % S["picture"],
        h=36,
    )
    doc.gap(2)
    stream, size = photo_stream(LAYOUT, max_w=900, quality=52)
    doc.fit_image(fitz.Rect(M + 70, doc.y, W - M - 70, BOTTOM), stream, size)


def page_plans(doc):
    doc.new()
    doc.html(
        "<h1>Top view</h1>"
        "<p class='sub'>Front is at the bottom of each plan, on the flap side of the outer carton.</p>",
        h=42,
    )
    doc.gap(2)
    doc.html(
        "<p class='blue'>Layer 1 (bottom): boxes 1, 2 and 3. Empty box 4 goes on top of them.</p>",
        h=28,
    )
    plan = fitz.Rect(M + 36, doc.y, W - M - 36, doc.y + 156)
    draw_plan(doc, plan, LAYER1, notes=True)
    front_label(doc, plan)
    doc.y = plan.y1 + 16
    lid = fitz.Rect(M + 36, doc.y, W - M - 36, doc.y + 70)
    draw_plan(doc, lid, LAYER4, notes=True)
    doc.y = lid.y1 + 14
    doc.html(
        "<p class='blue'>Layer 2 (top): boxes 5, 6 and 7, placed on box 4.</p>",
        h=28,
    )
    plan2 = fitz.Rect(M + 36, doc.y, W - M - 36, doc.y + 196)
    draw_plan(doc, plan2, LAYER2, notes=True)
    front_label(doc, plan2)
    doc.y = plan2.y1 + 18
    doc.html(
        "<p>Box 7 is only the back-left of this layer. Box 6 is the front-left. "
        "Box 5 runs the full depth on the right: twelve servo boxes in a grid. "
        "Box 4 is empty and has no placement picture.</p>",
        h=52,
    )


def photo_rows(doc, y, rows, img_cap, bottom=None):
    gap = 8
    cap_h = 26
    row_gap = 6
    img_h_fixed = None
    if bottom is not None:
        avail = bottom - y - len(rows) * (cap_h + row_gap)
        img_h_fixed = max(40, avail / len(rows))
    for row in rows:
        n = len(row)
        cell_w = (CONTENT_W - gap * (n - 1)) / n
        heights = []
        sizes = []
        streams = []
        for path, _cap in row:
            stream, size = photo_stream(path)
            streams.append(stream)
            sizes.append(size)
            heights.append(cell_w * size[1] / size[0])
        img_h = img_h_fixed if img_h_fixed is not None else min(max(heights), img_cap)
        for i, (_path, cap) in enumerate(row):
            x = M + i * (cell_w + gap)
            rect = fitz.Rect(x, y, x + cell_w, y + img_h)
            doc.page.draw_rect(rect, color=RULE, fill=(0.97, 0.98, 0.99), width=0.5)
            doc.fit_image(rect, streams[i], sizes[i])
            doc.page.insert_htmlbox(
                fitz.Rect(x, y + img_h, x + cell_w, y + img_h + cap_h),
                "<p style='margin:0;text-align:center'>%s<br><span class='zh'>%s</span></p>" % (cap, CAP.get(cap, "")),
                css=CSS + " body {font-size: 7.5pt; line-height: 1.1;}",
            )
        y += img_h + cap_h + row_gap
    return y


def page_photos(doc, number, blurb, rows, img_cap=250, icons=None, icon_cols=4,
                 icon_h=50, icon_cap=34, table=None, figures=False, sub=None,
                 sub_zh="", blurb_zh="", lead=None, lead_zh="", servos=False):
    doc.new()
    if lead:
        doc.html("<h1>%s</h1><p class='sub'>%s</p>" % (lead, lead_zh), h=36)
        doc.gap(1)
    if sub is None:
        sub = "Match this arrangement."
    doc.html(
        "<h1>Box %d: how the parts sit (Packing SKU: SO101-BOX%d)</h1><p class='sub'>%d%s</p>" % (number, number, number, S["how"]),
        h=36,
    )
    doc.gap(1)
    doc.html(
        "<p style='margin:0'>%s<br><span class='zh'>%s</span></p>"
        "<p style='margin:2pt 0 0 0'>%s<br><span class='zh'>%s</span></p>" % (sub, sub_zh, blurb, blurb_zh),
        h=52,
    )
    doc.gap(2)
    doc.y = photo_rows(doc, doc.y, rows, img_cap)
    if icons:
        icon_grid(doc, icons, cols=icon_cols, img_h=icon_h, cap_h=icon_cap)
    if figures:
        doc.gap(2)
        doc.page.insert_htmlbox(
            fitz.Rect(M, doc.y, W - M, doc.y + 44),
            "<p style='margin:0'><b>3D-printed figures</b><br>"
            "<span class='zh'>%s</span><br>"
            "Count them. The total is 17 parts.<br>"
            "<span class='zh'>%s</span></p>" % (S["figures"], S["count17"]),
            css=CSS + " body {font-size: 8pt; line-height: 1.2;}",
        )
        doc.y += 46
        names = ["figures.PNG", "aruco cube & 6 walls.PNG"]
        gap = 8
        cell_w = (CONTENT_W - gap) / 2
        img_h = 118
        for i, name in enumerate(names):
            stream, size = icon_stream(name)
            x = M + i * (cell_w + gap)
            rect = fitz.Rect(x, doc.y, x + cell_w, doc.y + img_h)
            doc.page.draw_rect(rect, color=RULE, fill=WHITE, width=0.4)
            doc.fit_image(rect, stream, size)
        doc.y += img_h + 4
    if table:
        qty_table(doc, table, row_h=26)
    if servos:
        servo_mix(doc)
    if doc.y > BOTTOM + 2:
        print("OVERFLOW box %d y=%.0f" % (number, doc.y))


def flush_photo_row(doc, y, items, width, x0, scale=1):
    """Pack photos edge to edge. Cell shape matches each picture, so there is no inner margin."""
    loaded = []
    for path, cap in items:
        stream, (iw, ih) = photo_stream(path, max_w=980, quality=55)
        loaded.append((stream, iw / ih, cap))
    row_w = width * scale
    img_h = row_w / sum(aspect for _s, aspect, _c in loaded)
    cap_h = 10
    x = x0 + (width - row_w) / 2
    for stream, aspect, cap in loaded:
        w = img_h * aspect
        doc.page.insert_image(fitz.Rect(x, y, x + w, y + img_h), stream=stream, keep_proportion=False)
        doc.page.insert_htmlbox(
            fitz.Rect(x, y + img_h, x + w, y + img_h + cap_h),
            "<p style='margin:0;text-align:center;line-height:1'>%s <span class='zh'>%s</span></p>" % (cap, CAP.get(cap, "")),
            css=CSS + " body {font-size: 6.4pt; line-height: 1; margin: 0;}",
        )
        x += w
    return y + img_h + cap_h


def page_box2(doc, listed):
    """Box 2: title matches the other sheets; the top views are smaller to leave room for it."""
    doc.new()
    doc.html(
        "<h1>Box 2: how the parts sit (Packing SKU: SO101-BOX2)</h1><p class='sub'>2%s</p>" % S["how"],
        h=36,
    )
    doc.gap(1)
    doc.html(
        "<p style='margin:0'>%s <span class='zh'>%s</span></p>"
        "<p style='margin:1pt 0 0 0'>%s <span class='zh'>%s</span></p>" % (
            listed, S["match_count"],
            "Printed parts, arranged as in these views.", S["printed"],
        ),
        h=28,
    )
    side = 4
    width = W - 2 * side
    y = doc.y + 2
    y = flush_photo_row(doc, y, [
        (packing_photo(2, "Box-#2_1.PNG"), "Isometric"),
        (packing_photo(2, "Box-#2_2.PNG"), "Isometric, other side"),
    ], width, side, scale=0.72)
    y = flush_photo_row(doc, y, [
        (packing_photo(2, "Box-#2_3.PNG"), "Lower level"),
        (packing_photo(2, "Box-#2_4.PNG"), "Upper level"),
    ], width, side, scale=0.8)
    doc.y = y + 3
    gap = 8
    col_w = (CONTENT_W - gap) / 2
    table_top = doc.y
    qty_table(doc, BOX2, row_h=13.5, bounds=(M, table_top, M + col_w, None), oneline=True)
    icon_grid_in(
        doc, BOX2,
        fitz.Rect(M + col_w + gap, table_top, W - M, BOTTOM - 2),
        cols=3,
    )
    if doc.y > BOTTOM + 2:
        print("OVERFLOW box 2 y=%.0f" % doc.y)


def pages_photos(doc):
    listed = "Match this arrangement, then count the parts below."
    page_photos(
        doc, 1,
        "Printed parts, arranged as in these views.",
        [
            [(packing_photo(1, "Box-#1_1.PNG"), "Isometric")],
            [(packing_photo(1, "Box-#1_2.PNG"), "Top"), (packing_photo(1, "Box-#1_3.PNG"), "Side")],
        ],
        img_cap=128,
        icons=BOX1,
        icon_cols=4,
        icon_h=44,
        icon_cap=32,
        table=BOX1,
        sub=listed,
        sub_zh=S["match_count"],
        blurb_zh=S["printed"],
    )
    page_box2(doc, listed)
    page_photos(
        doc, 3,
        "Four 3-inch clamps, nested in the narrow box. No other parts.",
        [
            [(packing_photo(3, "Box-#3_1.PNG"), "Isometric")],
            [(packing_photo(3, "Box-#3_2.PNG"), "Top"), (packing_photo(3, "Box-#3_3.PNG"), "End")],
        ],
        sub="Match this arrangement.",
        sub_zh=S["match"],
        blurb_zh=S["clamps"],
    )
    page_photos(
        doc, 4,
        "Camera packet, two bus-servo adapter packets, and a packet of 12 black servo cables.",
        [[(packing_photo(4, "Box-#4_1.PNG"), "Isometric")]],
        img_cap=300,
        table=BOX4,
        sub=listed,
        sub_zh=S["match_count"],
        blurb_zh=S["box4"],
    )
    page_photos(
        doc, 5,
        "Twelve servos. Each one stays in its own closed box. Do not open them.",
        [[(packing_photo(5, "Box-#5_1.PNG"), "Servos in their boxes, filling box 5")]],
        img_cap=250,
        servos=True,
        sub="Match this arrangement.",
        sub_zh=S["match"],
        blurb_zh=S["servos"],
    )
    page_photos(
        doc, 6,
        "Pack one IEC C7 cord per power supply. Both plugs must match the region marked on the carton.",
        [[
            (packing_photo(6, "Box-#6_1.PNG"), "Isometric"),
            (packing_photo(6, "Box-#6_2.PNG"), "Top"),
        ]],
        img_cap=180,
        table=BOX6,
        sub=listed,
        sub_zh=S["match_count"],
        blurb_zh=S["box6"],
    )
    page_photos(
        doc, 7,
        "Printed figures, arranged as in this view.",
        [[(packing_photo(7, "Box-#7_1.PNG"), "Isometric")]],
        img_cap=170,
        figures=True,
        table=BOX7,
        sub=listed,
        sub_zh=S["match_count"],
        blurb_zh=S["box7"],
    )


def card_banner(doc, number, layer, text):
    y = doc.y
    h = 28
    doc.page.draw_rect(fitz.Rect(M, y, W - M, y + h), color=FRAME, fill=HEADBG, width=0.8)
    doc.page.insert_text((M + 8, y + 19), "Box %d" % number, fontname="bol", fontsize=13, color=BLUE)
    doc.page.insert_text((M + 70, y + 18), "Layer %d   |   %s" % (layer, text), fontname="reg", fontsize=9, color=INK)
    doc.y = y + h


def icon_grid(doc, items, cols=4, img_h=72, cap_h=28):
    gap = 6
    cell_w = (CONTENT_W - gap * (cols - 1)) / cols
    cell_h = img_h + cap_h
    y0 = doc.y + 6
    for i, (short, _excel, qty, icon) in enumerate(items):
        col = i % cols
        row = i // cols
        x = M + col * (cell_w + gap)
        y = y0 + row * (cell_h + 2)
        stream, size = icon_stream(icon)
        doc.fit_image(fitz.Rect(x, y, x + cell_w, y + img_h), stream, size)
        if short == "Logo":
            cap_html = (
                "<p style='margin:0;text-align:center'>x1 Logo white<br>"
                "<span class='zh'>x1 " + S["logo_w"] + "</span><br>x1 Logo black<br>"
                "<span class='zh'>x1 " + S["logo_b"] + "</span></p>"
            )
        else:
            zh = PARTS.get(short, "")
            cap_html = (
                "<p style='margin:0;text-align:center'><b>x%d</b>  %s<br>"
                "<span class='zh'>x%d %s</span></p>"
            ) % (qty, short, qty, zh)
        doc.page.insert_htmlbox(
            fitz.Rect(x + 1, y + img_h, x + cell_w - 1, y + img_h + cap_h),
            cap_html,
            css=CSS + " body {font-size: 7.2pt; line-height: 1.15;}",
        )
    rows = (len(items) + cols - 1) // cols
    doc.y = y0 + rows * (cell_h + 2)


def icon_grid_in(doc, items, rect, cols, compact=False):
    gap = 2 if compact else 5
    rows = (len(items) + cols - 1) // cols
    cell_w = (rect.width - gap * (cols - 1)) / cols
    if compact:
        img_h = 20
        cap_h = 9
        cell_h = img_h + cap_h
    else:
        cell_h = (rect.height - gap * (rows - 1)) / rows
        cap_h = 12
        img_h = cell_h - cap_h
    for i, (short, _excel, qty, icon) in enumerate(items):
        col = i % cols
        row = i // cols
        x = rect.x0 + col * (cell_w + gap)
        y = rect.y0 + row * (cell_h + gap)
        stream, size = icon_stream(icon)
        doc.fit_image(fitz.Rect(x, y, x + cell_w, y + img_h), stream, size)
        if short == "Logo":
            cap_html = (
                "<p style='margin:0;text-align:center;line-height:1;white-space:nowrap'>"
                "x1 white <span class='zh'>" + S["logo_w"] + "</span> "
                "x1 black <span class='zh'>" + S["logo_b"] + "</span></p>"
            )
        else:
            zh = PARTS.get(short, "")
            cap_html = (
                "<p style='margin:0;text-align:center;line-height:1;white-space:nowrap'><b>x%d</b> %s "
                "<span class='zh'>%s</span></p>"
            ) % (qty, short, zh)
        doc.page.insert_htmlbox(
            fitz.Rect(x, y + img_h, x + cell_w, y + cell_h),
            cap_html,
            css=CSS + " body {font-size: %s; line-height: 1; margin: 0;} p {white-space: nowrap;}" % ("4.8pt" if compact else "7pt"),
        )


def servo_mix(doc):
    doc.gap(6)
    doc.html(
        "<p style='margin:0'><b>BOX5 SKU: SO101-BOX5 | Exact mix per ONE complete kit</b><br>"
        "<span class='zh'>%s</span></p>" % S["servo_head"],
        h=28,
    )
    x0, x1 = M, W - M
    y = doc.y
    rh = 22
    c_model = x0 + 230
    doc.page.draw_rect(fitz.Rect(x0, y, x1, y + rh), fill=HEADBG, color=RULE, width=0.4)
    doc.page.insert_htmlbox(
        fitz.Rect(x0 + 4, y + 1, c_model - 4, y + rh - 1),
        "<p style='margin:0'><b>Component SKU</b> <span class='zh'>%s</span></p>" % S["sku"],
        css=CSS + " body {font-size: 7.5pt;}",
    )
    doc.page.insert_htmlbox(
        fitz.Rect(c_model, y + 1, x1 - 46, y + rh - 1),
        "<p style='margin:0'><b>Factory model</b> <span class='zh'>%s</span></p>" % S["model"],
        css=CSS + " body {font-size: 7.5pt;}",
    )
    doc.page.insert_htmlbox(
        fitz.Rect(x1 - 46, y + 1, x1 - 4, y + rh - 1),
        "<p style='margin:0;text-align:right'><b>Qty</b> <span class='zh'>%s</span></p>" % S["qty"],
        css=CSS + " body {font-size: 7.5pt;}",
    )
    y += rh
    for i, (sku, model, qty) in enumerate(SERVOS):
        bg = WHITE if i % 2 == 0 else ROWALT
        doc.page.draw_rect(fitz.Rect(x0, y, x1, y + rh), fill=bg, color=RULE, width=0.3)
        doc.page.insert_text((x0 + 6, y + 15), sku, fontname="reg", fontsize=9, color=INK)
        doc.page.insert_text((c_model + 2, y + 15), model, fontname="reg", fontsize=9, color=INK)
        qty_s = str(qty)
        qtw = FONT_BOL.text_length(qty_s, fontsize=9)
        doc.page.insert_text((x1 - 14 - qtw, y + 15), qty_s, fontname="bol", fontsize=9, color=BLUE)
        y += rh
    doc.y = y + 4
    doc.html(
        "<p style='margin:0'>TOTAL: 12 servos. Keep each in its original closed factory box. "
        "Check the C-model on each label; do not substitute variants.<br>"
        "<span class='zh'>%s</span></p>" % S["servo_note"],
        h=32,
    )


def qty_table(doc, items, row_h=22, bounds=None, oneline=False):
    if bounds is None:
        doc.gap(4)
        x0, x1 = M, W - M
        y = doc.y
        bottom = None
    else:
        x0, y, x1, bottom = bounds
    rh = 14 if oneline else 26
    if bottom is not None and not oneline:
        row_h = (bottom - y - rh) / len(items)
    css = CSS + " body {font-size: %s; line-height: 1; margin: 0;}" % ("6.7pt" if oneline else "7.5pt")
    doc.page.draw_rect(fitz.Rect(x0, y, x1, y + rh), fill=HEADBG, color=RULE, width=0.4)
    if oneline:
        head = "<p style='margin:0;line-height:1'><b>Part in Kitting 101.xlsx</b> <span class='zh'>%s</span></p>" % S["part_col"]
        qty_head = "<p style='margin:0;text-align:right;line-height:1'><b>Qty</b> <span class='zh'>%s</span></p>" % S["qty"]
    else:
        head = "<p style='margin:0'><b>Part in Kitting 101.xlsx</b><br><span class='zh'>%s</span></p>" % S["part_col"]
        qty_head = "<p style='margin:0;text-align:right'><b>Qty</b><br><span class='zh'>%s</span></p>" % S["qty"]
    doc.page.insert_htmlbox(fitz.Rect(x0 + 3, y, x1 - 36, y + rh), head, css=css)
    doc.page.insert_htmlbox(fitz.Rect(x1 - 40, y, x1 - 3, y + rh), qty_head, css=css)
    y += rh
    for i, (short, excel, qty, _icon) in enumerate(items):
        bg = WHITE if i % 2 == 0 else ROWALT
        doc.page.draw_rect(fitz.Rect(x0, y, x1, y + row_h), fill=bg, color=RULE, width=0.3)
        if oneline:
            cell = "<p style='margin:0;line-height:1'>%s <span class='zh'>%s</span></p>" % (excel, PARTS.get(short, ""))
        else:
            cell = "<p style='margin:0'>%s<br><span class='zh'>%s</span></p>" % (excel, PARTS.get(short, ""))
        doc.page.insert_htmlbox(fitz.Rect(x0 + 3, y, x1 - 22, y + row_h), cell, css=css)
        qty_s = "--" if qty is None else str(qty)
        qsize = 8 if oneline else 9
        qtw = FONT_BOL.text_length(qty_s, fontsize=qsize)
        qy = y + row_h * 0.72
        doc.page.insert_text((x1 - 8 - qtw, qy), qty_s, fontname="bol", fontsize=qsize, color=BLUE)
        y += row_h
    doc.y = y


def page_card(doc, number, layer, text, items):
    doc.new()
    doc.html(
        "<h1>Box card</h1>"
        "<p class='sub'>Match the thumbnail, then count the quantity from the list.</p>",
        h=40,
    )
    doc.gap(6)
    card_banner(doc, number, layer, text)
    icon_grid(doc, items, cols=4)
    qty_table(doc, items)


def page_cards_rest(doc):
    doc.new()
    doc.html(
        "<h1>Box cards: boxes 3 to 7</h1>"
        "<p class='sub'>Quantities from Kitting 101.xlsx. Box 7 uses one thumbnail for all printed figures.</p>",
        h=40,
    )
    doc.gap(6)
    blocks = [
        (3, 1, "Clamps. Placement pictures are on the box 3 page.", BOX3, False),
        (4, 1, "Empty. It covers boxes 1-3. There is no placement picture.", BOX4, False),
        (5, 2, "Do not open the servo boxes. Placement picture is on the box 5 page.", BOX5, False),
        (6, 2, "Power and packets. Placement pictures are on the box 6 page.", BOX6, False),
        (7, 2, "Camera, adapters and printed figures.", BOX7, True),
    ]
    for number, layer, text, items, with_fig in blocks:
        need = 28 + 8 + 16 + len(items) * 22 + (148 if with_fig else 0) + 12
        if doc.y + need > BOTTOM:
            doc.new()
            doc.html(
                "<h1>Box cards, continued</h1>"
                "<p class='sub'>Boxes continued.</p>",
                h=40,
            )
            doc.gap(6)
        card_banner(doc, number, layer, text)
        if with_fig:
            doc.gap(6)
            stream, size = icon_stream("figures_3d-printed.png")
            img = fitz.Rect(M, doc.y, M + 200, doc.y + 132)
            doc.page.draw_rect(img, color=RULE, fill=WHITE, width=0.4)
            doc.fit_image(img, stream, size)
            doc.page.insert_htmlbox(
                fitz.Rect(M + 212, doc.y + 16, W - M, doc.y + 120),
                "<p style='margin:0'><b>3D-printed figures</b></p>"
                "<p class='muted' style='margin:3pt 0 0 0'>One picture for the whole set: cubes, cylinders, "
                "hex nuts, the cone and the ArUco cube. Count each one in the table below.</p>",
                css=CSS + " body {font-size: 9pt; line-height: 1.3;}",
            )
            doc.y += 140
        qty_table(doc, items)
        doc.gap(8)



def page_checklist(doc):
    doc.new()
    doc.html(
        "<h1>Checklist before taping</h1><p class='sub'>%s</p>" % S["check_title"],
        h=40,
    )
    doc.gap(6)
    rows = [
        ("EPE tray in", S["epe_in"]),
        ("7 boxes, lids closed, numbers up", S["seven"]),
        ("Nothing rattles when the carton is tilted", S["rattle"]),
        ("Booklet on top", S["booklet"]),
        ("EPE lid on it", S["epe_lid"]),
        ("Stick the sticker on the front of the carton.", S["sticker"]),
    ]
    y = doc.y
    x0, x1 = M, W - M
    head = 28
    doc.page.draw_rect(fitz.Rect(x0, y, x1, y + head), fill=HEADBG, color=RULE, width=0.4)
    doc.page.insert_htmlbox(
        fitz.Rect(x0 + 6, y + 1, x1 - 28, y + head - 1),
        "<p style='margin:0'><b>Check</b><br><span class='zh'>%s</span></p>" % S["check"],
        css=CSS + " body {font-size: 8pt; line-height: 1.15;}",
    )
    y += head
    for i, (text, zh) in enumerate(rows):
        row_h = 30
        bg = WHITE if i % 2 == 0 else ROWALT
        doc.page.draw_rect(fitz.Rect(x0, y, x1, y + row_h), fill=bg, color=RULE, width=0.3)
        doc.page.insert_htmlbox(
            fitz.Rect(x0 + 6, y + 1, x1 - 28, y + row_h - 1),
            "<p style='margin:0'>%s<br><span class='zh'>%s</span></p>" % (text, zh),
            css=CSS + " body {font-size: 8.5pt; line-height: 1.15;}",
        )
        doc.page.draw_rect(fitz.Rect(x1 - 18, y + 9, x1 - 8, y + 19), color=MUTED, width=0.7)
        y += row_h
    preview = Image.open(STICKER)
    stream = STICKER.read_bytes()
    size = preview.size
    iw, ih = size
    avail_w = CONTENT_W - 20
    avail_h = BOTTOM - (y + 46)
    scale = min(avail_w / iw, avail_h / ih)
    dw, dh = iw * scale, ih * scale
    left = M + (CONTENT_W - dw) / 2
    top = BOTTOM - 2 - dh
    doc.page.insert_htmlbox(
        fitz.Rect(M, top - 30, W - M, top - 2),
        "<p style='margin:0'>Sticker on the front.<br><span class='zh'>%s</span></p>" % S["sticker_cap"],
        css=CSS + " body {font-size: 8.5pt; line-height: 1.15;}",
    )
    doc.page.insert_image(fitz.Rect(left, top, left + dw, top + dh), stream=stream)


def export_pages(path):
    src = fitz.open(path)
    out_dir = ROOT / "pages"
    n = src.page_count
    for i, page in enumerate(src, start=1):
        pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False)
        pix.save(str(out_dir / ("%02d.jpg" % i)), jpg_quality=80)
    src.close()
    print("wrote", n, "page images in", out_dir)


def main():
    doc = Doc()
    page_layout_photo(doc)
    pages_photos(doc)
    page_checklist(doc)
    footers(doc.doc)
    doc.doc.save(OUT, garbage=4, deflate=True)
    print("saved", OUT, "pages", doc.doc.page_count)
    export_pages(OUT)


if __name__ == "__main__":
    main()
