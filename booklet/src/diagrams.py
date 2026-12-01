# -*- coding: utf-8 -*-
"""Wiring diagrams + QR codes for the booklet."""
import pathlib
SRC   = pathlib.Path(__file__).resolve().parent          # booklet/src
REPO  = SRC.parents[1]                                   # repo root
CACHE = SRC/'cad_cache'                                  # downloaded/converted CAD + pickles
CACHE.mkdir(exist_ok=True)

import pathlib, qrcode
from PIL import Image, ImageDraw, ImageFont

OUT = REPO/'booklet'/'renders'
OUT.mkdir(parents=True, exist_ok=True)

def F(sz, bold=True):
    try: return ImageFont.truetype(r'C:\Windows\Fonts\arial%s.ttf' % ('bd' if bold else ''), sz)
    except: return None

INK=(25,24,22); GREY=(120,118,114); KRAFT=(196,152,84); AMBER=(226,168,32); RED=(200,60,40)

# ---------- QR codes ----------
for name, url in (('qr_docs','https://huggingface.co/docs/lerobot/assemble_so101'),
                  ('qr_cal','https://huggingface.co/docs/lerobot/il_robots'),
                  ('qr_site','https://robonine.com')):
    q = qrcode.QRCode(version=6, border=2, box_size=12); q.add_data(url); q.make(fit=False)
    q.make_image(fill_color='black', back_color='white').save(str(OUT/f'{name}.png'))
print('QRs done')

# ---------- wiring diagram (one per arm) ----------
def wiring(volts, arm, fname):
    W,H = 2200, 1250
    img = Image.new('RGB',(W,H),(255,255,255)); d = ImageDraw.Draw(img)
    # board
    bx0,by0,bx1,by1 = 180, 420, 640, 830
    d.rounded_rectangle([bx0,by0,bx1,by1], 24, outline=INK, width=8, fill=(245,242,236))
    d.text(((bx0+bx1)//2, (by0+by1)//2-20), 'BUS SERVO', font=F(44), fill=INK, anchor='mm')
    d.text(((bx0+bx1)//2, (by0+by1)//2+40), 'ADAPTER', font=F(44), fill=INK, anchor='mm')
    # ports on board edges (clear of text)
    usb_x = (bx0+bx1)//2
    d.rounded_rectangle([usb_x-70, by0-8, usb_x+70, by0+52], 10, outline=INK, width=6, fill=(255,255,255))  # usb top edge
    d.text((usb_x+95, by0+22), 'USB-C', font=F(30), fill=GREY, anchor='lm')
    # SERVO on right edge (short cable to daisy-chain, no crossing through board)
    servo_y = (by0+by1)//2 + 40
    d.rounded_rectangle([bx1-8, servo_y-35, bx1+60, servo_y+35], 10, outline=INK, width=6, fill=(255,255,255))
    # SERVO label to the right of the port, below the cable so it is not crossed
    d.text((bx1+75, servo_y+55), 'SERVO', font=F(28), fill=GREY, anchor='lm')
    # DC near bottom-left of board (away from SERVO on the right)
    jack_x = bx0 + 140
    d.ellipse([jack_x-40, by1-48, jack_x+40, by1+32], outline=INK, width=8, fill=(255,255,255))
    # DC label up by ~1× font size from the bottom edge, inside but clear of the border
    d.text((jack_x+55, by1-8-30), 'DC', font=F(30), fill=GREY, anchor='lm')

    # PSU directly below the DC jack -> short vertical cable, no crossings
    px0,py0,px1,py1 = jack_x-40, 990, jack_x+320, 1150
    d.line([jack_x, by1+32, jack_x, py0], fill=INK, width=8)
    d.rounded_rectangle([px0,py0,px1,py1], 18, outline=INK, width=8)
    d.text(((px0+px1)//2, (py0+py1)//2), f'{volts}', font=F(72), fill=INK, anchor='mm')
    # amber tag to the right of PSU (stays inside canvas)
    d.rounded_rectangle([px1+30, py0+30, px1+390, py0+110], 14, fill=AMBER)
    d.text((px1+210, py0+70), f'{volts} ONLY', font=F(44), fill=(0,0,0), anchor='mm')

    # laptop above, connected to USB port at top edge
    lx,ly = usb_x-150, 110
    d.rounded_rectangle([lx,ly,lx+300,ly+180], 14, outline=INK, width=8)
    d.line([lx-40, ly+230, lx+340, ly+230], fill=INK, width=8)
    d.line([usb_x, by0-8, usb_x, ly+230], fill=INK, width=8)                        # usb cable
    d.text((lx+150, ly+90), 'PC', font=F(60), fill=INK, anchor='mm')

    # servo daisy chain 1..6 — short horizontal from right-edge SERVO port
    sx, sy, sw, sh, gap = 900, 560, 170, 200, 40
    prevx = bx1+60; prevy = servo_y
    for i in range(6):
        x = sx + i*(sw+gap)
        d.rounded_rectangle([x, sy, x+sw, sy+sh], 16, outline=INK, width=8, fill=(245,242,236))
        d.ellipse([x+sw/2-42, sy+sh/2-42, x+sw/2+42, sy+sh/2+42], outline=INK, width=7)
        d.text((x+sw/2, sy+sh/2), str(i+1), font=F(56), fill=INK, anchor='mm')
        midy = sy+sh/2
        if i==0:
            d.line([prevx, prevy, prevx, midy, x, midy], fill=INK, width=8, joint='curve')
        else:
            d.line([x-gap, midy, x, midy], fill=INK, width=8)
        prevx = x+sw
    d.text((sx+3*(sw+gap)-gap//2, sy-70), f'{arm}', font=F(64), fill=INK, anchor='mm')
    d.text((sx+3*(sw+gap)-gap//2, sy+sh+90), '1 → 2 → 3 → 4 → 5 → 6', font=F(44), fill=GREY, anchor='mm')

    img.save(OUT/fname)
    print('wiring', fname)

wiring('12V', 'FOLLOWER', 'wiring_follower.png')
wiring('5V',  'LEADER',   'wiring_leader.png')

# ---------- voltage warning card ----------
W,H = 2200, 700
img = Image.new('RGB',(W,H),(255,255,255)); d = ImageDraw.Draw(img)
# big warning triangle
d.polygon([(180,560),(420,140),(660,560)], outline=(0,0,0), width=14, fill=AMBER)
d.text((420,430), '!', font=F(160), fill=(0,0,0), anchor='mm')
# two blocks
for i,(v,arm) in enumerate((('5V','LEADER'),('12V','FOLLOWER'))):
    x0 = 880 + i*760
    d.rounded_rectangle([x0,180,x0+560,560], 22, outline=INK, width=10)
    d.text((x0+280, 300), v, font=F(120), fill=INK, anchor='mm')
    d.text((x0+280, 460), arm, font=F(64), fill=GREY, anchor='mm')
# not-equal sign between
d.text((1520, 370), '≠', font=F(140), fill=RED, anchor='mm')
img.save(OUT/'voltage_warning.png')
print('voltage warning done')
