"""Solid IDs for the two SolidWorks SO101 exports dated 2026-12-19."""
import json
import numpy as np
from draw import draw, gold, gray

O = (0, 0, 0)
UP = (0, 1, 0)
EYE = (1, .47, .69)


def R(a,b):
    return list(range(a,b+1))


def axial_move(mesh, nominal):
    """Use the STEP head or shoulder plane normal, including small assembly tilts."""
    vertices, triangles = mesh
    xyz = vertices[triangles[:, :3]]
    normals = np.cross(xyz[:,1]-xyz[:,0], xyz[:,2]-xyz[:,0])
    areas = np.stack([np.bincount(triangles[:,3],weights=v) for v in normals.T],axis=1)
    size = np.linalg.norm(areas,axis=1)
    axes = areas / np.maximum(size[:,None],1e-12)
    distance = np.linalg.norm(nominal)
    alignment = axes @ (nominal/distance)
    candidates = np.where(abs(alignment)>.996,size,0)
    face = candidates.argmax()
    if not candidates[face]:
        raise ValueError(f"No mounting plane for {nominal}")
    return axes[face] * np.sign(alignment[face]) * distance


def stages(leader):
    # Each row defines new components, their offset and sets of coaxial fasteners.
    def fast(a,b,x=0,y=0,z=0):
        return (R(a-8 if leader else a,b-8 if leader else b),(x,y,z))

    yield ([152]+R(130,134) if leader else [159]+R(126,130), O,
           [fast(163,164,y=-95),fast(165,166,y=39)], (.85,.57,1))
    yield ([154 if leader else 161], (0,30,0),
           [fast(167,167,x=53),fast(168,168,x=-74)], (.8,.28,1))
    yield ([153,2] if leader else [160,300,2], (0,0,71),
           [fast(169,172,y=-57),fast(173,176,y=46)], (1,.34,.77))
    yield ([0,135,136,137] if leader else [0,305]+R(131,139), (0,33,0),
           [fast(177,178,x=51),fast(179,180,x=-51),fast(181,184,x=49),fast(185,188,x=-49)], (1,.52,.82))
    yield ([1]+(R(138,142) if leader else R(140,144)), (0,36,0),
           [fast(189,190,x=-47),fast(191,192,x=47),fast(193,196,x=53),fast(197,200,x=-53)], (1,.6,-.78))
    yield ([3]+(R(143,147) if leader else R(145,149)), (0,0,78),
           [fast(201,202,x=53),fast(203,204,x=-53)], EYE)
    yield ([4]+R(148,150) if leader else [301]+R(150,152), (0,0,80),
           [fast(205,208,x=-56),fast(209,212,x=56),fast(213,214,z=47)], (1,.46,.51))
    if leader:
        yield ([220,222,151], (0,0,115), [([227,235,236,237], (0,0,79)),([226],(0,-85,26.8)),([401],O)], (1,.42,.34))
        yield ([221,223,224], (0,62,0), [(R(228,229),(55,0,0)),(R(230,231),(-53,0,0)),
                                          ([225,232,233,234],(55,0,0))], (1,.52,.62))
    else:
        yield ([4,153], (0,0,144), [(R(234,237),(0,0,67)),([239,241],(-105,0,0)),([401],O)], (-.651,.48,.872))
        yield ([162]+R(154,158), (0,58,0), [(R(215,216),(-54,0,0)),(R(217,218),(54,0,0)),
                                             (R(245,248),(64,0,0)),(R(249,252),(-64,0,0))], EYE)
        yield ([257]+R(230,233), (52,0,0), [([240,242],(47,0,0)),([243,262,263,264],(17,0,-35)),
                                             ([244,265,266,267],(-17,0,35))], (.93,.65,1))
    board = R(5,129)+R(207,212)+[246] if leader else R(5,125)+R(219,224)+[256,302,303,304]
    board_screws = R(242,245) if leader else [238,253,254,255]
    # Slide the adapter from the far side along the base.
    board_shift = (228,4,-8)
    yield (board, board_shift, [(board_screws,(0,0,41))], (-1,.42,-.53))
    logo = R(300,303) if leader else R(307,310)
    yield (logo,(0,0,54 if leader else 79),[(R(247,250) if leader else R(258,261),(0,0,32 if leader else 55))],(1,.47,.83) if leader else (.93,.65,1))


def render(folder, arm, steps, selected=()):
    leader = arm == "Leader"
    meshes = {}
    for name, count in [('parts',251 if leader else 268), ('shells',4 if leader else 11)]:
        with np.load(folder / (name+'.npz')) as data:
            if len(data.files)!=count*2:
                raise ValueError(f"Unexpected {arm} {name} count. Check the STEP export.")
            for key in data.files:
                if key.startswith('v'):
                    meshes[int(key[1:])] = (data[key],data['t'+key[1:]])
    # The STEP exports include displaced fasteners. Move these to the horn
    # plane before applying the page-specific explosion.
    def translate(ids, displacement):
        for i in ids:
            v,t = meshes[i]
            meshes[i] = (v + displacement, t)

    translate(R(165,168) if leader else R(173,176), [0,-51,0])
    if not leader:
        translate(R(234,237), [0,0,-24.7])
    # Central servo-kit screw, with the head facing the wrist roll.
    v,t = meshes[165 if leader else 173]
    axis = (v - (v.min(0)+v.max(0))/2) @ np.array([[1,0,0],[0,0,1],[0,-1,0]])
    meshes[401] = (axis + [7.1,151.7,174.3],t)
    old = []
    def picture(key, eye, groups, **kw):
        return draw(folder/(key+'.png'), eye, UP, groups, meshes.__getitem__, **kw)

    for step,(new, shift, fasteners, eye) in zip(steps,stages(leader),strict=True):
        key = step['id']
        screws = [i for ids,_ in fasteners for i in ids]
        if len(screws) != sum(step['hardware'].values()):
            raise ValueError(f"Check fastener count in {key}")
        if not selected or key in selected:
            print(arm,key,flush=True)
            number = key[1:]
            groups = [(old,gray,O)]
            guides, arrows = [], []
            offsets = {}
            if number=='7':
                offset = (125,0,0)
                for i in (R(148,150) if leader else R(150,152)):
                    offsets[i] = np.add(shift,offset)
            if number=='8':
                disk = 151 if leader else 153
                offsets[disk] = (0,0,40 if leader else 60)
                center_screw = (0,0,78 if leader else 99)
                guides.extend([(401,center_screw,offsets[disk]), (disk,offsets[disk],O)])
                if leader:
                    offsets[220] = (0,-65,135.5)
                    arrows.append(([33,74,362],[33,129,345]))
            for i in new:
                groups.append(([i],gold,offsets.get(i,shift)))
            for ids,delta in fasteners:
                target = shift
                if ids==[401]:
                    groups.append((ids,gold,center_screw))
                    continue
                # Use the installed receiving part for fasteners that cross
                # the exploded joint. A local subassembly keeps its own frame.
                first = ids[0] + (8 if leader else 0)
                if (number in ('2','3','6')
                        or number=='4' and first in (177,179)
                        or number=='5' and first in (189,191)
                        or number=='7' and first in (205,209)
                        or key=='F9' and first in (215,217)
                        or key=='L9' and ids[0] in (228,230)):
                    target = O
                if key=='L8' and ids==[226]:
                    # The screw enters the wrist through the lowered handle.
                    delta = np.add(delta, np.subtract(offsets[220],shift))
                for i in ids:
                    try:
                        move = np.add(target, axial_move(meshes[i],delta))
                    except ValueError as error:
                        raise ValueError(f"{key} fastener {i}: {error}") from error
                    if number=='11':
                        guides.append((i,shift,O))
                    groups.append(([i],gold,move))
                    guides.append((i,move,target))
            picture(key,eye,groups,guides=guides,arrows=arrows)
            # Reverse-side detail with hardware seated.
            local = np.concatenate([meshes[i][0] for i in new+screws])
            center = (local.min(0)+local.max(0))/2
            detail = (-eye[0],.53,eye[2])
            if key in ("F1","L1"):
                detail,center = ((.15,-1,.16), [0,28,35])
            if key=="L8":
                center = [7,142,195]
            if key=="F8":
                detail,center = ((-1,.61,.24),[26,151,199.5])
            if number=="11":
                detail,center = ((.58 if leader else .18,.16,1),[0,52,110])
            if key=="F9b":
                detail = (1,.5,.7)
            picture(key+'_detail',detail,[(old,gray,O),(new+screws,gold,O)],
                    focus=(center,42 if key=="F8" else 69 if key in ("F1","L1","L8") else max(58,np.ptp(local,0).max()*.92)),resolution=2,ink=1.4)
        old.extend(new+screws)
    if not leader and (not selected or 'disks' in selected):
        picture('disk_drive',(.7,1.25,.68),[([129],gray,O)])
        picture('disk_back',(.7,-1.25,.68),[([130],gray,O)])
    if selected and 'overview' not in selected:
        return

    wires = R(213,217)+[219] if leader else R(225,229)+[306]
    print(arm,'overview',flush=True)
    proj = picture('overview',(1,.5,.68),[(old+wires,gray,O)])
    picture('motor_map',(1,.5,.68),[(old,gray,O),(wires,gold,O)])
    motors = [130,135,138,143,148,224] if leader else [126,131,140,145,150,154]
    positions = [proj(meshes[i][0].mean(0)).tolist() for i in motors]
    (folder/'motors.json').write_text(json.dumps(positions))
    if not leader:
        # Use an axial screw from the assembly for the servo preparation diagram.
        v,t = meshes[173]
        meshes[400] = (v - (v.min(0)+v.max(0))/2 + [0,68,61.4], t)
        picture('servo',(1,.64,.85),[(R(126,128),gray,O),([129],gold,(0,19,0)),([130],gold,(0,-19,0)),([400],gold,(0,39,0))],
                guides=[(400,(0,39,0),(0,20,0)),(129,(0,19,0),O),(130,(0,-19,0),O)])
        picture('servo_detail',(-1,.87,.57),[(R(126,128),gray,O),([129,130],gold,O),([400],gold,(0,-4,0))],focus=([0,60,61],36))


if __name__ == '__main__':
    from pathlib import Path
    import sys
    root = Path(__file__).resolve().parents[1]
    for arm, steps in json.loads((root/'steps.json').read_text(encoding='utf8')).items():
        render(root/'_preview'/'views'/arm, arm, steps, sys.argv[1:])
