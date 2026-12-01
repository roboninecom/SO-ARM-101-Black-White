# -*- coding: utf-8 -*-
"""SO-ARM101 LEGO-style assembly booklet: A5 landscape, 300dpi pages -> PDF. v2 (artifact fixes)."""
import argparse
import pathlib
SRC   = pathlib.Path(__file__).resolve().parent          # booklet/src
REPO  = SRC.parents[1]                                   # repo root
CACHE = SRC/'cad_cache'                                  # downloaded/converted CAD + pickles
CACHE.mkdir(exist_ok=True)

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_ap = argparse.ArgumentParser()
_ap.add_argument('--version', default='1.6', choices=['1.6'],
                 help='output PDF version tag')
BOOKLET_VERSION = _ap.parse_args().version
MAX_PAGES = None
# Unnumbered blank after the cover; printed numbers on the following pages are 1–29.
def pn(n):
    return n - 1

S   = SRC
REN = REPO/'booklet'/'renders'
PAG = REPO/'booklet'/'pages'
BK  = REPO/'booklet'
for f in PAG.glob('*.png'): f.unlink()
PAG.mkdir(parents=True, exist_ok=True)

DPI = 300
MM  = DPI/25.4
W, H = int(210*MM), int(148*MM)
M   = int(10*MM)

INK=(25,24,22); GREY=(120,117,112); LGREY=(214,210,204); PANEL=(246,243,238)
KRAFT=(196,152,84); AMBER=(230,172,40); RED=(196,60,40); WHITE=(255,255,255)

def F(sz_mm, bold=True):
    px = int(sz_mm*MM)
    try: return ImageFont.truetype(r'C:\Windows\Fonts\arial%s.ttf' % ('bd' if bold else ''), px)
    except: return None

def wordmark_img(width_px, color=INK):
    p = S/'wm_cache.png'
    if not p.exists():
        from svglib.svglib import svg2rlg
        from reportlab.graphics import renderPM
        dd = svg2rlg(str(REPO/'logo'/'Full Logo.svg'))
        sc = 2400/dd.width
        dd.width,dd.height = dd.width*sc, dd.height*sc; dd.scale(sc,sc)
        renderPM.drawToFile(dd, str(p), fmt='PNG')
    im = Image.open(p).convert('RGBA')
    arr = np.array(im)
    lum = arr[:,:,:3].mean(2)
    alpha = np.where(lum<128, 255, 0).astype(np.uint8)
    out = np.zeros_like(arr); out[:,:,0]=color[0]; out[:,:,1]=color[1]; out[:,:,2]=color[2]
    out[:,:,3]=alpha
    im2 = Image.fromarray(out)
    return im2.resize((width_px, int(im2.height*width_px/im2.width)), Image.LANCZOS)

def new_page(bgc=WHITE):
    img = Image.new('RGB',(W,H),bgc)
    return img, ImageDraw.Draw(img,'RGBA')

PAGES=[]
def commit(img, name):
    PAGES.append((img, name))
    img.save(PAG/f'{len(PAGES):02d}_{name}.png')
    print('page', len(PAGES), name)

def footer(d, img, pageno=None):
    d.text((M, H-int(6*MM)), 'SO-ARM101', font=F(3.2), fill=GREY, anchor='lm')
    d.text((W-M, H-int(6*MM)), 'R O B O N I N E', font=F(3.0), fill=GREY, anchor='rm')
    if pageno:
        d.text((W//2, H-int(6*MM)), str(pageno), font=F(3.2), fill=GREY, anchor='mm')

def fit(im, box_w, box_h):
    r = min(box_w/im.width, box_h/im.height)
    return im.resize((int(im.width*r), int(im.height*r)), Image.LANCZOS)

def white_to_alpha(im, thresh=246):
    arr = np.array(im.convert('RGB'))
    lum = arr.min(2)
    alpha = np.where(lum >= thresh, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([arr, alpha]))

def paste_fit(img, path, cx, cy, box_w, box_h, transparent=False):
    im = Image.open(path)
    im = fit(im, box_w, box_h)
    if transparent:
        im = white_to_alpha(im)
        img.paste(im, (int(cx-im.width/2), int(cy-im.height/2)), im)
    else:
        img.paste(im.convert('RGB'), (int(cx-im.width/2), int(cy-im.height/2)))
    return im, (int(cx-im.width/2), int(cy-im.height/2))

def step_circle(d, x, y, label, r_mm=8, fill=INK, tcol=WHITE):
    r = int(r_mm*MM)
    d.ellipse([x-r,y-r,x+r,y+r], fill=fill)
    d.text((x,y), label, font=F(r_mm*0.95), fill=tcol, anchor='mm')

def screw_glyph(d, x, y):
    """schematic screw side view, ~9mm wide, centered vertically at y; returns end x"""
    d.rectangle([x, y-int(1.8*MM), x+int(2.0*MM), y+int(1.8*MM)], fill=INK)                   # head
    d.rectangle([x+int(2.0*MM), y-int(0.85*MM), x+int(8.6*MM), y+int(0.85*MM)], fill=INK)     # shaft
    for i in range(4):
        tx = x+int((3.2+i*1.4)*MM)
        d.line([tx, y-int(0.85*MM), tx+int(0.7*MM), y+int(0.85*MM)], fill=WHITE, width=2)
    return x+int(9*MM)

def cs_screw_glyph(d, x, y):
    """countersunk screw side view; head tapers to the right into the shaft."""
    d.polygon([
        (x, y - int(1.85*MM)),
        (x + int(3.0*MM), y - int(0.25*MM)),
        (x + int(3.0*MM), y + int(0.25*MM)),
        (x, y + int(1.85*MM)),
    ], fill=INK)
    d.rectangle([x+int(2.8*MM), y-int(0.85*MM), x+int(8.6*MM), y+int(0.85*MM)], fill=INK)
    for i in range(4):
        tx = x+int((4.0+i*1.2)*MM)
        d.line([tx, y-int(0.85*MM), tx+int(0.7*MM), y+int(0.85*MM)], fill=WHITE, width=2)
    return x+int(9*MM)

def screw_chip(d, img, x, y, label, count, w_mm=30, kind='pan', h_mm=11):
    wpx, hpx = int(w_mm*MM), int(h_mm*MM)
    d.rounded_rectangle([x, y, x+wpx, y+hpx], int(1.6*MM), fill=PANEL, outline=LGREY, width=2)
    sy = y+hpx//2
    glyph = cs_screw_glyph if kind == 'cs' else screw_glyph
    ex = glyph(d, x+int(2.5*MM), sy)
    d.text((ex+int(2.0*MM), sy), label, font=F(3.2 if h_mm < 11 else 3.4), fill=INK, anchor='lm')
    cnt = f'×{count}' if not isinstance(count,str) else count
    d.text((x+wpx-int(3*MM), sy), cnt, font=F(3.6 if isinstance(count,str) else 4.0), fill=INK, anchor='rm')
    return hpx

def nut_glyph(d, x, y):
    """hex nut face-on; returns end x"""
    import math
    hr = int(2.6*MM)
    pts = [(x+hr+hr*math.cos(a), y+hr*math.sin(a)) for a in [i*math.pi/3 for i in range(6)]]
    d.polygon(pts, outline=INK, width=2)
    r = int(1.1*MM)
    d.ellipse([x+hr-r, y-r, x+hr+r, y+r], outline=INK, width=2)
    return x+int(6.5*MM)

def nut_chip(d, img, x, y, label, count, w_mm=30, h_mm=11):
    wpx, hpx = int(w_mm*MM), int(h_mm*MM)
    d.rounded_rectangle([x, y, x+wpx, y+hpx], int(1.6*MM), fill=PANEL, outline=LGREY, width=2)
    sy = y+hpx//2
    ex = nut_glyph(d, x+int(2.2*MM), sy)
    d.text((ex+int(1.5*MM), sy), label, font=F(3.2 if h_mm < 11 else 3.4), fill=INK, anchor='lm')
    d.text((x+wpx-int(3*MM), sy), f'×{count}', font=F(4.0), fill=INK, anchor='rm')
    return hpx

def part_chip(d, img, x, y, icon, count, w_mm=30, h_mm=22, label=None):
    wpx, hpx = int(w_mm*MM), int(h_mm*MM)
    d.rounded_rectangle([x, y, x+wpx, y+hpx], int(1.6*MM), fill=PANEL, outline=LGREY, width=2)
    ip = REN/f'icon_{icon}.png'
    if ip.exists():
        im = fit(Image.open(ip), wpx-int(6*MM), hpx-int(7*MM))
        im = white_to_alpha(im)
        img.paste(im, (int(x+(wpx-im.width)/2), int(y+int(1.5*MM))), im)
    if label:
        d.text((x+int(2.5*MM), y+hpx-int(3.2*MM)), label, font=F(2.6), fill=GREY, anchor='lm')
    d.text((x+wpx-int(2.5*MM), y+hpx-int(3.2*MM)), f'×{count}', font=F(4.2), fill=INK, anchor='rm')
    return hpx

def hex_key_icon(d, x, y, label, sub):
    # L-shaped hex key with hexagon cross-section hint
    import math
    w = int(2.2*MM)
    d.line([x, y-int(9*MM), x, y+int(6*MM)], fill=INK, width=w)
    d.line([x-int(0.2*MM), y+int(6*MM), x+int(7*MM), y+int(6*MM)], fill=INK, width=w)
    hx, hy, hr = x, y-int(10.5*MM), int(2.2*MM)
    pts = [(hx+hr*math.cos(a), hy+hr*math.sin(a)) for a in [i*math.pi/3+math.pi/6 for i in range(6)]]
    d.polygon(pts, outline=INK, width=3)
    d.text((x+int(14*MM), y-int(4*MM)), label, font=F(4.8), fill=INK, anchor='lm')
    d.text((x+int(14*MM), y+int(3*MM)), sub, font=F(3.2,False), fill=GREY, anchor='lm')

def ph_icon(d, img, x, y, label, sub):
    # Phillips screwdriver from print/source (RGBA silhouette: black RGB + alpha shape)
    sc = REPO/'print'/'source'/'screwdriver.png'
    src = Image.open(sc).convert('RGBA')
    arr = np.array(src)
    alpha = arr[:,:,3]
    # rebuild as ink-colored glyph using alpha as coverage
    out = np.zeros_like(arr)
    out[:,:,0] = INK[0]; out[:,:,1] = INK[1]; out[:,:,2] = INK[2]
    out[:,:,3] = alpha
    im = Image.fromarray(out)
    im = fit(im, int(12*MM), int(24*MM))
    img.paste(im, (int(x-im.width/2), int(y-im.height/2 + 1*MM)), im)
    d.text((x+int(14*MM), y-int(4*MM)), label, font=F(4.8), fill=INK, anchor='lm')
    d.text((x+int(14*MM), y+int(3*MM)), sub, font=F(3.2,False), fill=GREY, anchor='lm')

def target_circle(d, x, y, r_mm=9):
    r=int(r_mm*MM)
    steps=24
    for i in range(steps):
        a0 = i*2*np.pi/steps; a1 = a0 + np.pi/steps*0.9
        d.arc([x-r,y-r,x+r,y+r], np.degrees(a0), np.degrees(a1), fill=KRAFT, width=int(1.4*MM))

# ================= 1 COVER =================
img,d = new_page()
wm = wordmark_img(int(90*MM))
img.paste(wm, (W//2-wm.width//2, int(14*MM)), wm)
d.text((W//2, int(48*MM)), 'SO-ARM101', font=F(13), fill=INK, anchor='mm')
d.text((W//2, int(60*MM)), 'AI ROBOT ARM  ·  LEADER + FOLLOWER KIT', font=F(4.6), fill=GREY, anchor='mm')
paste_fit(img, str(REPO/'print'/'source'/'gpt_line_1.png'),
          W//2, int(102*MM), int(150*MM), int(62*MM))
d.text((W//2, int(138*MM)), 'ASSEMBLY INSTRUCTIONS', font=F(5.4), fill=INK, anchor='mm')
commit(img,'cover')

img, d = new_page()
commit(img, 'blank')

# ================= 2 SAFETY =================
img,d = new_page()
paste_fit(img, REN/'voltage_warning.png', W//2, int(44*MM), W-2*M, int(64*MM))
d.rounded_rectangle([M, int(88*MM), W-M, int(128*MM)], int(2*MM), outline=LGREY, width=3)
d.text((M+int(6*MM), int(95*MM)), 'TOOLS', font=F(4.2), fill=GREY, anchor='lm')
hex_key_icon(d, M+int(14*MM), int(111*MM), 'HEX KEY 1.5', 'for M2 screws')
hex_key_icon(d, M+int(74*MM), int(111*MM), 'HEX KEY 2.5', 'for M3 screws')
ph_icon(d, img, M+int(134*MM), int(111*MM), 'PHILLIPS PH1', 'servo horn screws')
footer(d,img,pn(2))
commit(img,'safety')

# ================= 3 PARTS =================
img,d = new_page()
d.text((M, M+int(3*MM)), '3D PRINTED PARTS', font=F(5.2), fill=INK, anchor='lm')
parts = [('base',2),('rotation_pitch',2),('upper_arm',2),('under_arm',2),
         ('holder_j1',2),('holder_j2',2),('holder_j4',2),('wrist',2),
         ('gripper_body',1),('moving_jaw',1),('handle',1),('trigger',1),
         ('wrist_leader',1),('ws_plate',2),('cam_mount',1)]
cw, ch = 24, 19
x0, y0 = M, M+int(8*MM)
per = 8
for i,(icon,cnt) in enumerate(parts):
    x = x0 + (i%per)*int((cw+1.2)*MM)
    y = y0 + (i//per)*int((ch+1.2)*MM)
    part_chip(d,img,x,y,icon,cnt,w_mm=cw,h_mm=ch)
nrows = (len(parts)+per-1)//per
yh = y0 + nrows*int((ch+1.2)*MM) + int(3*MM)
d.text((M, yh), 'HARDWARE', font=F(5.2), fill=INK, anchor='lm')
yh += int(4.5*MM)
part_chip(d,img,M,yh,'motor',12,w_mm=cw,h_mm=ch,label='STS3215')
part_chip(d,img,M+int((cw+1.2)*MM)*1,yh,'adapter',2,w_mm=cw,h_mm=ch,label='bus servo')
part_chip(d,img,M+int((cw+1.2)*MM)*4,yh,'camera',1,w_mm=cw,h_mm=ch,label='camera')
part_chip(d,img,M+int((cw+1.2)*MM)*5,yh,'clamp',4,w_mm=cw,h_mm=ch,label='C-clamp')
def hw_chip(x, label, sub, cnt):
    wpx,hpx = int(cw*MM), int(ch*MM)
    d.rounded_rectangle([x,yh,x+wpx,yh+hpx], int(1.6*MM), fill=PANEL, outline=LGREY, width=2)
    d.text((x+wpx//2, yh+int(6.5*MM)), label, font=F(3.6), fill=INK, anchor='mm')
    d.text((x+wpx//2, yh+int(11.5*MM)), sub, font=F(2.5), fill=GREY, anchor='mm')
    d.text((x+wpx-int(2.5*MM), yh+hpx-int(3.0*MM)), f'×{cnt}', font=F(4.0), fill=INK, anchor='rm')
for i,(a,b,c) in enumerate([('PSU 12V','follower',1),('PSU 5V','leader',1),('USB-C','1.5 m',2)]):
    # slots 2,3,6 (0-based after motor): keep text chips for PSU / USB-C
    slot = (2, 3, 6)[i]
    hw_chip(M+int((cw+1.2)*MM)*slot, a,b,c)
ys = yh + int(ch*MM) + int(2.5*MM)
x = M
for lab,cnt in (('M2×6',49),('M3×6',10),('M3×5',84),('M3×8',2),('M2×8',4)):
    screw_chip(d,img,x,ys,lab,cnt,w_mm=36); x += int(38*MM)
ys2 = ys + int(12*MM)
x = M
screw_chip(d,img,x,ys2,'M2.5×6',4,w_mm=36,kind='cs'); x += int(38*MM)
for lab,cnt in (('M2 nut',4),('M3 nut',2)):
    nut_chip(d,img,x,ys2,lab,cnt,w_mm=36); x += int(38*MM)
footer(d,img,pn(3))
commit(img,'parts')

# ================= 4 LEGEND =================
img,d = new_page()
d.text((M, M+int(4*MM)), 'HOW TO READ', font=F(5.6), fill=INK, anchor='lm')
d.rounded_rectangle([M, int(24*MM), M+int(52*MM), int(50*MM)], int(2*MM), fill=(226,203,168))
d.text((M+int(26*MM), int(55*MM)), 'NEW PART', font=F(4.4), fill=INK, anchor='mm')
d.rounded_rectangle([M+int(64*MM), int(24*MM), M+int(116*MM), int(50*MM)], int(2*MM), fill=LGREY)
d.text((M+int(90*MM), int(55*MM)), 'ALREADY ASSEMBLED', font=F(4.0), fill=GREY, anchor='mm')
cx,cy = M+int(150*MM), int(37*MM)
d.ellipse([cx-int(11*MM), cy-int(11*MM), cx+int(11*MM), cy+int(11*MM)], outline=INK, width=int(1.4*MM))
d.line([cx+int(8*MM), cy+int(8*MM), cx+int(15*MM), cy+int(15*MM)], fill=INK, width=int(1.8*MM))
d.text((cx, int(55*MM)), 'ZOOM VIEW', font=F(4.4), fill=INK, anchor='mm')
# row 2: part chip demo / screw chip demo / step & dots
y2 = int(72*MM)
part_chip(d,img,M,y2,'motor',1,w_mm=30,h_mm=22)
d.text((M+int(15*MM), y2+int(27*MM)), 'PART AND QUANTITY', font=F(3.4), fill=INK, anchor='mm')
screw_chip(d,img,M+int(50*MM),y2+int(5*MM),'M2×6 / M3×5','servo kit',w_mm=52)
d.text((M+int(76*MM), y2+int(27*MM)), 'screws come inside each servo box', font=F(3.2,False), fill=GREY, anchor='mm')
step_circle(d, M+int(130*MM), y2+int(10*MM), '1', r_mm=7)
d.text((M+int(140*MM), y2+int(10*MM)), 'STEP NUMBER', font=F(4.2), fill=INK, anchor='lm')
total=8
for i in range(total):
    cxp = M+int(130*MM)+int(i*5*MM); cyp = y2+int(24*MM)
    r = int(1.4*MM)
    d.ellipse([cxp-r,cyp-r,cxp+r,cyp+r], fill=INK if i<3 else LGREY)
d.text((M+int(130*MM)+int(total*5*MM)+int(4*MM), y2+int(24*MM)), 'PROGRESS', font=F(3.6), fill=GREY, anchor='lm')
footer(d,img,pn(4))
commit(img,'legend')

# ================= 5 SERVO DISKS (pre-assembly for every motor) =================
img,d = new_page()
d.text((M, M+int(4*MM)), 'EVERY SERVO', font=F(5.6), fill=INK, anchor='lm')
d.text((W-M, M+int(9*MM)), '2 DISKS + M3×6', font=F(3.8), fill=GREY, anchor='rm')
px, py = M, M+int(20*MM)
for icon,cnt in (('motor',1),('servo_disk',1),('servo_disk',1)):
    h = part_chip(d,img,px,py,icon,cnt,w_mm=30,h_mm=20); py += h+int(1.5*MM)
h = screw_chip(d,img,px,py,'M3×6',1,w_mm=30); py += h
main_w = int(118*MM); main_h = int(110*MM)
paste_fit(img, REN/'servo_disks.png', M+int(42*MM)+main_w//2, M+int(14*MM)+main_h//2, main_w, main_h)
ins = fit(Image.open(REN/'servo_disks_inset.png').convert('RGB'), int(48*MM), int(44*MM))
ix, iy = W-M-ins.width, M+int(14*MM)
img.paste(ins,(ix,iy))
d.rounded_rectangle([ix,iy,ix+ins.width,iy+ins.height], int(2*MM), outline=INK, width=4)
d.ellipse([ix-int(6*MM), iy+ins.height-int(6*MM), ix+int(6*MM), iy+ins.height+int(6*MM)],
          outline=INK, width=int(1.2*MM), fill=WHITE)
d.line([ix+int(4*MM), iy+ins.height+int(4*MM), ix+int(10*MM), iy+ins.height+int(10*MM)],
       fill=INK, width=int(1.4*MM))
footer(d,img,pn(5))
commit(img,'servo_disks')

# ================= STEP PAGES =================
STEP_PARTS = {
 'F1': ([('base',1),('motor',1)], [('M2×6',4)]),
 'F2': ([('holder_j1',1)], [('M2×6',2)]),
 'F3': ([('rotation_pitch',1),('holder_j2',1)], [('M3×5',8)]),
 'F4': ([('motor',1),('upper_arm',1)], [('M2×6',4),('M3×5',8)]),
 'F5': ([('motor',1),('under_arm',1)], [('M2×6',4),('M3×5',8)]),
 'F6': ([('holder_j4',1),('motor',1)], [('M2×6',4)]),
 'F7': ([('wrist',1),('motor',1)], [('M2×6',2),('M3×5',8)]),
 # F8: wrist roll; camera kit on F9b
 'F8': ([('gripper_body',1)], [('M3 nut',2),('M3×5',4)]),
 'F9': ([('moving_jaw',1),('motor',1)], [('M3×5',8),('M2×6',4)]),
 'F9b': ([('camera',1),('cam_mount',1)],
         [('M3×8',2),('M2×8',4),('M2 nut',4)]),
 'F10': ([('ws_plate',1),('adapter',1)], [('M2.5×6',4)]),
}
def progress_dots(d, num, total):
    for i in range(total):
        cxp = W-M-int((total-i)*5*MM); cyp = H-int(11.5*MM)
        r = int(1.4*MM)
        d.ellipse([cxp-r,cyp-r,cxp+r,cyp+r], fill=INK if i < num else LGREY)

def step_page(sid, num, page_no, arm='FOLLOWER', dots_total=8):
    img,d = new_page()
    step_circle(d, M+int(9*MM), M+int(9*MM), str(num))
    d.text((M+int(21*MM), M+int(9*MM)), arm, font=F(5.2), fill=GREY, anchor='lm')
    px, py = M, M+int(22*MM)
    pchips, schips = STEP_PARTS[sid]
    nchip = len(pchips) + len(schips)
    compact = nchip >= 7
    ph = 15 if compact else 22
    sh = 9.5 if compact else 11
    gap = int(0.7*MM) if compact else int(1.5*MM)
    if compact:
        py = M + int(18*MM)
    for icon,cnt in pchips:
        h = part_chip(d,img,px,py,icon,cnt,w_mm=30,h_mm=ph); py += h+gap
    for item in schips:
        if len(item) == 3:
            lab, cnt, kind = item
        else:
            lab, cnt = item
            kind = None
        if 'nut' in lab.lower():
            h = nut_chip(d,img,px,py,lab,cnt,w_mm=30,h_mm=sh)
        else:
            if kind is None:
                kind = 'cs' if ('2.5' in lab or '2,5' in lab) else 'pan'
            sw = 34 if ('2.5' in lab or '2,5' in lab or len(lab) >= 5) else 30
            h = screw_chip(d,img,px,py,lab,cnt,w_mm=sw,kind=kind,h_mm=sh)
        py += h+gap
    main_w = int(115*MM); main_h = int(110*MM)
    paste_fit(img, REN/f'step_{sid}.png', M+int(32*MM)+main_w//2, M+int(14*MM)+main_h//2, main_w, main_h)
    ins = fit(Image.open(REN/f'step_{sid}_inset.png').convert('RGB'), int(48*MM), int(44*MM))
    ix, iy = W-M-ins.width, M+int(14*MM)
    img.paste(ins,(ix,iy))
    d.rounded_rectangle([ix,iy,ix+ins.width,iy+ins.height], int(2*MM), outline=INK, width=4)
    d.ellipse([ix-int(6*MM), iy+ins.height-int(6*MM), ix+int(6*MM), iy+ins.height+int(6*MM)],
              outline=INK, width=int(1.2*MM), fill=WHITE)
    d.line([ix+int(4*MM), iy+ins.height+int(4*MM), ix+int(10*MM), iy+ins.height+int(10*MM)],
           fill=INK, width=int(1.4*MM))
    progress_dots(d, num, dots_total)
    footer(d,img,page_no)
    commit(img, f'step_{arm[0]}{num}')

pageno=pn(6)
# F1–F8, F9 (jaw), F9b (camera), F10 → step numbers 1–11
_follower_steps = (
    [('F%d' % i, i) for i in range(1, 9)]
    + [('F9', 9), ('F9b', 10), ('F10', 11)]
)
for sid, num in _follower_steps:
    step_page(sid, num, pageno, arm='FOLLOWER', dots_total=11); pageno+=1

img,d = new_page()
d.text((M, M+int(4*MM)), 'FOLLOWER — MOTOR IDs', font=F(5.6), fill=INK, anchor='lm')
paste_fit(img, REN/'follower_done_ids.png', W//2, int(78*MM), int(150*MM), int(108*MM))
d.rounded_rectangle([W-M-int(40*MM), M, W-M, M+int(13*MM)], int(2*MM), fill=AMBER)
d.text((W-M-int(20*MM), M+int(6.5*MM)), '12V', font=F(5.6), fill=INK, anchor='mm')
footer(d,img,pageno); commit(img,'follower_done'); pageno+=1

# ================= LEADER =================
# motor IDs / gears first (was after leader assembly steps)
img,d = new_page()
d.text((M, M+int(4*MM)), 'LEADER — MOTOR IDs / GEARS', font=F(5.6), fill=INK, anchor='lm')
paste_fit(img, REN/'leader_done_ids.png', int(70*MM), int(80*MM), int(112*MM), int(100*MM))
gears = [('1','1/191'),('2','1/191'),('3','1/191'),('4','1/147'),('5','1/147'),('6','1/147')]
ty = int(30*MM)
for gid, ratio in gears:
    step_circle(d, W-M-int(52*MM), ty, gid, r_mm=5)
    d.text((W-M-int(40*MM), ty), ratio, font=F(5.0), fill=INK, anchor='lm')
    ty += int(15*MM)
d.rounded_rectangle([W-M-int(40*MM), H-int(24*MM), W-M, H-int(11*MM)], int(2*MM), fill=AMBER)
d.text((W-M-int(20*MM), H-int(17.5*MM)), '5V', font=F(5.6), fill=INK, anchor='mm')
footer(d,img,pageno); commit(img,'leader_done'); pageno+=1

for i in range(1,8):
    step_page(f'F{i}', i, pageno, arm='LEADER', dots_total=9); pageno+=1

# leader step 8: wrist_leader + handle (old p.25) — M3×5 as F8 + DIN 7049 ×1
img,d = new_page()
step_circle(d, M+int(9*MM), M+int(9*MM), '8')
d.text((M+int(21*MM), M+int(9*MM)), 'LEADER', font=F(5.2), fill=GREY, anchor='lm')
px,py = M, M+int(20*MM)
for icon,cnt in (('wrist_leader',1),('handle',1)):
    h = part_chip(d,img,px,py,icon,cnt,w_mm=30,h_mm=20); py += h+int(1.5*MM)
h = screw_chip(d,img,px,py,'M3×5',4,w_mm=30); py += h+int(1.5*MM)
h = screw_chip(d,img,px,py,'M2×6',1,w_mm=30); py += h
main_w = int(118*MM); main_h = int(110*MM)
paste_fit(img, REN/'leader_wrist_handle.png', M+int(42*MM)+main_w//2, M+int(14*MM)+main_h//2, main_w, main_h)
ins_path = REN/'leader_wrist_handle_inset.png'
if ins_path.exists():
    ins = fit(Image.open(ins_path).convert('RGB'), int(48*MM), int(44*MM))
    ix, iy = W-M-ins.width, M+int(14*MM)
    img.paste(ins,(ix,iy))
    d.rounded_rectangle([ix,iy,ix+ins.width,iy+ins.height], int(2*MM), outline=INK, width=4)
d.text((W-M, M+int(9*MM)), 'HANDLE → WRIST', font=F(3.8), fill=GREY, anchor='rm')
progress_dots(d, 8, 9)
footer(d,img,pageno); commit(img,'leader_handle'); pageno+=1

# leader step 9: motor + trigger (old p.26) — DIN 7049 ×4 + M3×5 hand
img,d = new_page()
step_circle(d, M+int(9*MM), M+int(9*MM), '9')
d.text((M+int(21*MM), M+int(9*MM)), 'LEADER', font=F(5.2), fill=GREY, anchor='lm')
px,py = M, M+int(20*MM)
for icon,cnt in (('motor',1),('trigger',1)):
    h = part_chip(d,img,px,py,icon,cnt,w_mm=30,h_mm=20); py += h+int(1.5*MM)
h = screw_chip(d,img,px,py,'M3×5',4,w_mm=30); py += h+int(1.5*MM)
h = screw_chip(d,img,px,py,'M2×6',4,w_mm=30); py += h
main_w = int(118*MM); main_h = int(110*MM)
paste_fit(img, REN/'leader_trigger_motor.png', M+int(42*MM)+main_w//2, M+int(14*MM)+main_h//2, main_w, main_h)
ins = fit(Image.open(REN/'leader_trigger_motor_inset.png').convert('RGB'), int(48*MM), int(44*MM))
ix, iy = W-M-ins.width, M+int(14*MM)
img.paste(ins,(ix,iy))
d.rounded_rectangle([ix,iy,ix+ins.width,iy+ins.height], int(2*MM), outline=INK, width=4)
d.text((W-M, M+int(9*MM)), 'MOTOR + TRIGGER → HANDLE', font=F(3.6), fill=GREY, anchor='rm')
progress_dots(d, 9, 9)
footer(d,img,pageno); commit(img,'leader_trigger'); pageno+=1

# ================= WIRING =================
img,d = new_page()
d.text((M, M+int(4*MM)), 'WIRING', font=F(5.6), fill=INK, anchor='lm')
paste_fit(img, REN/'wiring_follower.png', W//2, int(48*MM), W-2*M, int(56*MM))
paste_fit(img, REN/'wiring_leader.png',   W//2, int(106*MM), W-2*M, int(56*MM))
footer(d,img,pageno); commit(img,'wiring'); pageno+=1

# ================= MOUNT =================
img,d = new_page()
d.text((M, M+int(4*MM)), 'MOUNT', font=F(5.6), fill=INK, anchor='lm')
# table line first (robot pasted transparently over it)
ty_line = int(117*MM)
d.line([int(60*MM), ty_line, W-M, ty_line], fill=INK, width=int(1.4*MM))
_, (rx, ry) = paste_fit(img, REN/'follower_full_noshadow.png', int(132*MM), int(78*MM), int(118*MM), int(92*MM), transparent=True)
# clamp: rendered 3D icon
paste_fit(img, REN/'icon_clamp.png', M+int(24*MM), int(62*MM), int(42*MM), int(42*MM), transparent=True)
ccx = M+int(24*MM)
d.text((ccx, int(38*MM)), 'CLAMP', font=F(4.2), fill=GREY, anchor='mm')
d.text((ccx, int(90*MM)), '×4', font=F(5.2), fill=INK, anchor='mm')
# clamp position arrows at base plate corners
for ax in (int(128*MM), int(163*MM)):
    d.line([ax, ty_line-int(28*MM), ax, ty_line-int(12*MM)], fill=KRAFT, width=int(1.8*MM))
    d.polygon([(ax, ty_line-int(6*MM)), (ax-int(3*MM), ty_line-int(12*MM)), (ax+int(3*MM), ty_line-int(12*MM))], fill=KRAFT)
footer(d,img,pageno); commit(img,'mount'); pageno+=1

# ================= SOFTWARE =================
img,d = new_page()
d.text((M, M+int(4*MM)), 'SOFTWARE', font=F(5.6), fill=INK, anchor='lm')
paste_fit(img, REN/'qr_lab.png', W//2, int(64*MM), int(58*MM), int(58*MM))
d.text((W//2, int(101*MM)), 'LAB.ROBONINE.COM', font=F(6.0), fill=INK, anchor='mm')
d.text((W//2, int(111*MM)), 'ASSEMBLY  ·  CALIBRATION  ·  LESSONS', font=F(3.8), fill=GREY, anchor='mm')
footer(d,img,pageno); commit(img,'software'); pageno+=1

# ================= BACK =================
img,d = new_page()
wm = wordmark_img(int(70*MM))
img.paste(wm, (W//2-wm.width//2, int(56*MM)), wm)
d.text((W//2, int(86*MM)), 'robonine.com', font=F(4.4), fill=GREY, anchor='mm')
d.text((W//2, int(94*MM)), 'hello@robonine.com', font=F(4.0), fill=GREY, anchor='mm')
commit(img,'back')
pdf_pages = [im.convert('RGB') for im, _ in PAGES]
if MAX_PAGES is not None:
    pdf_pages = pdf_pages[:MAX_PAGES]
out_pdf = BK / f'SO-ARM101_assembly_A5_v{BOOKLET_VERSION}.pdf'
try:
    pdf_pages[0].save(str(out_pdf), save_all=True, append_images=pdf_pages[1:],
                      resolution=DPI, quality=92)
except PermissionError:
    out_pdf = BK / f'SO-ARM101_assembly_A5_v{BOOKLET_VERSION}_new.pdf'
    pdf_pages[0].save(str(out_pdf), save_all=True, append_images=pdf_pages[1:],
                      resolution=DPI, quality=92)
print('PDF saved:', out_pdf, f'{out_pdf.stat().st_size/1e6:.1f} MB, pages: {len(pdf_pages)}')
