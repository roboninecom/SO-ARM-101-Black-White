"""Compose a single 32-page SO-ARM101 booklet using v1.5 as the page master."""
import io
import json
from pathlib import Path

import fitz
from PIL import Image, ImageChops
from collections import Counter
import math
import qrcode

INK = (.09, .09, .09)
GREY = (.47, .46, .44)
GOLD = (1, .8, .15)
WHITE = (1, 1, 1)
ASSETS = Path(__file__).resolve().parent / 'assets'
NAME = "SO-ARM101_assembly_A5_v1.7"


def text(p, x, y, value, size, color=INK, align=0):
    x -= fitz.get_text_length(value, fontname='hebo', fontsize=size)*align
    p.insert_text((x,y), value, fontsize=size, color=color, fontname='hebo')


def place(p, bounds, im, trim=True):
    if not isinstance(im, Image.Image):
        im = Image.open(im)
    im = im.convert('RGB')
    if trim:
        im = im.crop(ImageChops.difference(im, Image.new('RGB',im.size,'white')).getbbox())
    stream = io.BytesIO()
    im.save(stream,format='PNG')
    p.insert_image(bounds,stream=stream.getvalue())


def zoom(p, file):
    im = Image.open(file)
    im = im.crop((250,0,1350,1100))
    rect = fitz.Rect(450,61,572,183)
    place(p,rect,im,False)
    p.draw_rect(rect,color=GREY,width=.8,radius=.05)
    p.draw_line((455,178),(473,196),color=INK,width=3)
    p.draw_circle((450,174),10,color=INK,fill=WHITE,width=2.6)


def badge(p,x,y,label):
    p.draw_rect((x,y,x+82,y+32),color=None,fill=GOLD,radius=.14)
    text(p,x+41,y+21,label,15,align=.5)


PANEL=(.965,.956,.94)
URL='https://lab.robonine.com/tools/robonine/set-motor-ids'


def hardware(p,x,y,label,count,w=96):
    p.draw_rect((x,y,x+w,y+30),radius=.22,color=None,fill=PANEL)
    a,b=x+6,y+15
    def polygon(points):
        p.draw_polyline([(a+u,b+v) for u,v in points],color=None,fill=INK,closePath=True)
    if 'nut' in label:
        polygon([(12+7*math.cos(i*math.pi/3),7*math.sin(i*math.pi/3)) for i in range(6)])
        p.draw_circle((a+12,b),3.3,fill=PANEL,color=None)
    else:
        if label=='M2×6':
            # Truss head, widely spaced threads and a sharp tapping point.
            polygon([(0,-2),(2,-5),(5,-6),(5,6),(2,5),(0,2)])
            polygon([(5,-1.65),(19,-1.65),(27,0),(19,1.65),(5,1.65)])
            for j in range(4):
                u=6+4*j
                polygon([(u,-3.1),(u+1.5,-3.1),(u+3.6,3.1),(u+2.1,3.1)])
                p.draw_line((a+u,b-2.3),(a+u+2.1,b+2.3),color=PANEL,width=.55)
        else:
            if label=='M2.5×6':
                polygon([(0,-6),(9,-2),(9,2),(0,6)])
            else:
                polygon([(0,-5),(6,-5),(6,5),(0,5)])
            polygon([(5,-2.5),(25,-2.5),(25,2.5),(5,2.5)])
            for u in [10,14,18,22]:
                p.draw_line((a+u,b-2.5),(a+u+1.8,b+2.5),color=PANEL,width=.65)
    kit = label=='M3×6'
    text(p,x+38,y+(13 if kit else 18.4),label,9.3)
    if kit:
        text(p,x+38,y+23,'servo kit',8,GREY)
    if count is not None:
        text(p,x+w-6,y+18.5,f'×{count}',10,align=1)


def cards(p,root,row,arm):
    y=65
    h=52 if len(row['parts'])>=3 else 60
    for part,count in row['parts'].items():
        if part in ('disk_drive','disk_back'):
            icon=Image.open(root/'_preview'/'views'/'Follower'/f'{part}.png').convert('RGB')
        elif part=='r9_logo':
            pair=Image.open(root/'kitting'/'parts-icons'/'r9_logo.PNG').convert('RGB')
            left=0 if arm=='Follower' else 268
            icon=pair.crop((left,0,left+255,170))
        else:
            icon=Image.open(ASSETS/'icons'/f'icon_{part}.png').convert('RGB')
        box=ImageChops.difference(icon,Image.new('RGB',icon.size,'white')).getbbox()
        icon=icon.crop(box)
        icon=ImageChops.multiply(icon,Image.new('RGB',icon.size,(246,244,240)))
        p.draw_rect((24,y,120,y+h),color=None,fill=PANEL,radius=.15)
        place(p,(31,y+5,102,y+h-6),icon,False)
        if part=='motor' and 'id' in row:
            motor_id=row['servo_id']
            p.draw_rect((88,y+5,116,y+20),fill=(1,.965,.73),color=INK,width=.5,radius=.18)
            text(p,102,y+15.6,f'ID {motor_id}',9,align=.5)
        text(p,114,y+h-6,f'×{count}',10,align=1)
        y+=h+3
    for label,count in row['hardware'].items():
        hardware(p,24,y,label,count)
        y+=33


def motor_map(p,folder,leader):
    arm='LEADER' if leader else 'FOLLOWER'
    x,y,scale=(1,67,.243) if leader else (204,66,.239)
    place(p,(x,y,x+1600*scale,y+1100*scale),folder/'motor_map.png',False)
    text(p,27,43,arm+' ARM',16,GREY)
    badge(p,485,22,'PSU 5V' if leader else 'PSU 12V')
    coords=json.loads((folder/'motors.json').read_text())
    labels=[(351,304),(171,335),(354,88),(214,83),(105,93),(36,163)] if leader else [
            (537,332),(356,352),(550,115),(410,92),(298,91),(233,160)]
    for i,((u,v),(cx,cy)) in enumerate(zip(coords,labels),1):
        a=(x+scale*u,y+scale*v)
        p.draw_line(a,(cx,cy),color=WHITE,width=2.2)
        p.draw_line(a,(cx,cy),color=INK,width=.7)
        p.draw_circle(a,2.4,color=WHITE,fill=INK,width=.65)
        p.draw_rect((cx-16,cy-8,cx+16,cy+8),fill=(1,.965,.73),color=INK,width=.55,radius=.19)
        text(p,cx,cy+3,'ID '+str(i),8.5,align=.5)
    if leader:
        # ID assignments from v1.5, model codes from kitting v0.7.
        for i,(code,ratio) in enumerate([('044',191),('001',345),('044',191)]+[('046',147)]*3):
            cy=89+48*i
            text(p,391,cy,f'ID{i+1}  STS3215-C{code}',11)
            text(p,391,cy+14,f'(1:{ratio}, 7.4V)',10,GREY)
    else:
        text(p,118,105,'Before assembly you need to',11.5,align=.5)
        text(p,118,120,'assign ID numbers to all servos.',11.5,align=.5)
        image=qrcode.make(URL).get_image()
        place(p,(52,130,184,262),image,False)
        text(p,118,273,'https://lab.robonine.com/',8.5,align=.5)
        text(p,118,284,'tools/robonine/set-motor-ids',8.5,align=.5)
        p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(49,130,187,288),'uri':URL})
        text(p,118,312,'ID1-ID6 STS3215-C018 (1:345, 12V)',11,align=.5)


def build_booklet(root,steps,dest):
    views = root/'_preview'/'views'
    master = fitz.open(ASSETS/'SO-ARM101_assembly_A5_v1.5.pdf')
    assert len(master)==32
    doc = fitz.open()
    toc=[]
    stock=Counter()
    for arm, rows in steps.items():
        if sorted(s['servo_id'] for s in rows if 'motor' in s['parts']) != list(range(1,7)):
            raise ValueError(f'{arm}: expected servo IDs 1–6')
        for step in rows:
            stock.update(step['hardware'])
            prep=step.get('preparation',{})
            if prep != ({'M3×6':1} if step.get('servo_id') in (1,2,3,4,6) else {}):
                raise ValueError(f"Check servo preparation in {step['id']}")
            stock.update(prep)
    expected={'M2×6':57,'M3×6':12,'M3×5':84,'M3×8':2,'M2×8':4,'M2.5×6':8,'M2 nut':4,'M3 nut':2}
    if stock != expected:
        raise ValueError(f'Check fastener totals against the kit: {stock}')

    def page(title,level=1):
        p=doc.new_page(width=master[0].rect.width,height=master[0].rect.height)
        if title:
            toc.append([level,title,len(doc)])
        return p

    def footer(p):
        text(p,27,406,'SO-ARM101',8,GREY)
        text(p,297.6,406,str(p.number),8,GREY,.5)
        text(p,568,406,'R  O  B  O  N  I  N  E',8,GREY,1)

    def snippet(n,box):
        im=Image.open(io.BytesIO(master.extract_image(master[n-1].get_images()[0][0])['image']))
        return im.crop(tuple(round(u/.24) for u in box))

    p=page('SO-ARM101')
    place(p,(205,20,390,65),ASSETS/'wm_cache.png',False)
    text(p,297.6,88,'SO-ARM101',23,align=.5)
    text(p,297.6,105,'A I   R O B O T   A R M     /     L E A D E R   +   F O L L O W E R   K I T',8,GREY,.5)
    for arm,x in [('Follower',21),('Leader',307)]:
        place(p,(x,118,x+266,331),views/arm/'overview.png')
    text(p,297.6,361,'A S S E M B L Y    I N S T R U C T I O N S',12,align=.5)
    text(p,297.6,387,'v1.7',9,GREY,.5)
    doc.insert_pdf(master,from_page=2,to_page=2)
    toc.append([1,'Power and tools',2])

    p=page('Parts and hardware')
    place(p,(27,28,568,229),snippet(4,(27,28,595,239)),False)
    for j,label in enumerate(expected):
        hardware(p,27+109*(j%5),238+35*(j//5),label,stock[label],104)
    pair=Image.open(root/'kitting'/'parts-icons'/'r9_logo.PNG')
    p.draw_rect((504,104,568,156),color=None,fill=PANEL,radius=.15)
    logos=ImageChops.multiply(pair.crop((0,0,pair.width,170)).convert('RGB'),
                              Image.new('RGB',(pair.width,170),(246,244,240)))
    place(p,(506,109,566,140),logos,False)
    text(p,562,151,'×2',9,align=1)
    footer(p)

    p=page('How to read')
    p.show_pdf_page(p.rect,master,4)
    for x,color in [(28,GOLD),(209,(.93,.92,.9))]:
        p.draw_rect((x,67,x+149,143),color=None,fill=WHITE)
        p.draw_rect((x+1,68,x+148,142),color=None,fill=color,radius=.14)
    p.draw_rect((148,201,336,296),color=None,fill=WHITE)
    hardware(p,145,213,'M2×6',4,93)
    hardware(p,243,213,'M3×6',1,93)
    text(p,240,267,'M2×6 self-tapping screws and M3×6 screws',9,GREY,.5)
    text(p,240,281,'are included with the servos.',9,GREY,.5)

    for arm,rows in steps.items():
        folder=views/arm
        p=page(arm+' motor IDs')
        motor_map(p,folder,arm=='Leader')
        footer(p)
        if arm=='Follower':
            p=page('Servo preparation')
            text(p,27,42,'SERVOS ID1-ID4, ID6',15)
            text(p,569,42,'2 DISKS + M3×6',11,GREY,1)
            cards(p,root,{'parts':{'motor':1,'disk_drive':1,'disk_back':1},'hardware':{'M3×6':1}},arm)
            place(p,(131,61,430,339),folder/'servo.png')
            zoom(p,folder/'servo_detail.png')
            footer(p)

        toc.append([1,arm,len(doc)+1])
        for num,row in enumerate(rows,1):
            key=row['id']
            detail={'L8':'HANDLE TO WRIST','L9':'MOTOR AND TRIGGER',
                    'F10':'BUS SERVO ADAPTER','L10':'BUS SERVO ADAPTER',
                    'F11':'r9_logo','L11':'r9_logo'}.get(key,'')
            p=page(f'{arm} {num} {detail}'.strip(),2)
            p.draw_circle((36,36),14,fill=INK,color=None)
            text(p,36,41,str(num),14,WHITE,.5)
            text(p,56,40,arm.upper()+' ARM',15,GREY)
            if detail:
                text(p,570,40,detail,10,GREY,1)
            for k in range(len(rows)):
                p.draw_circle((566-10.5*(len(rows)-1-k),368),3.6,color=None,
                              fill=INK if k<num else (.84,.83,.81))
            cards(p,root,row,arm)
            place(p,(131,61,430,354),folder/(key+'.png'))
            directions = {
                '7': ((203,238),(174,215),[(187,217),(174,215),(179,227)]),
                '10': ((163,252),(195,274),[(183,273),(195,274),(190,263)]),
            }
            if key[1:] in directions:
                start,end,head = directions[key[1:]]
                for color,width in ((WHITE,5),(INK,2.6)):
                    p.draw_line(start,end,color=color,width=width)
                    p.draw_polyline(head,color=color,width=width)
            zoom(p,folder/(key+'_detail.png'))
            footer(p)

    p=page('Mount')
    place(p,(0,0,148,300),snippet(30,(0,0,148,300)),False)
    place(p,(177,64,550,332),root/'illustrations'/'mount.png',False)
    p.draw_line((166,333),(568,333),color=INK,width=3)
    for ax,ay in [(378,297),(484,306)]:
        p.draw_line((ax,ay-45),(ax,ay-10),color=(.86,.13,.09),width=4)
        p.draw_polyline([(ax-6,ay-12),(ax,ay),(ax+6,ay-12)],fill=(.86,.13,.09),color=None,closePath=True)
    footer(p)

    p=page('Software and contacts')
    text(p,151,77,'SOFTWARE',15,align=.5)
    p.show_pdf_page(fitz.Rect(31,96,271,336),master,30,clip=fitz.Rect(178,96,418,336))
    p.draw_line((298,75),(298,345),color=(.88,.87,.85),width=.8)
    p.show_pdf_page(fitz.Rect(326,130,566,290),master,31,clip=fitz.Rect(178,138,418,298))
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(45,90,255,330),'uri':'https://lab.robonine.com/'})
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(340,146,552,246),'uri':'https://robonine.com/'})
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(370,249,522,274),'uri':'mailto:hello@robonine.com'})
    doc.set_toc(toc)
    doc.set_metadata({'title':'SO-ARM101 Leader + Follower | Assembly instructions v1.7','author':'Robonine'})
    pages=dest/'leader-follower'/'pages'
    pages.mkdir(exist_ok=True,parents=True)
    file=dest/(NAME+'.pdf')
    doc.save(file,garbage=4,deflate=True)
    doc.close()
    with fitz.open(file) as saved:
        assert len(saved)==32
        for p in saved:
            p.get_pixmap(dpi=220).save(str(pages/f'{p.number+1:02}.png'))
    print(file)
