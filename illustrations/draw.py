"""Orthographic STEP views. Adapted from roboninecom/SO-ARM-102-Kitting-Assembly-Instruction, 97e3c93."""
from pathlib import Path
import numpy as np
import cv2, subprocess


root=Path(__file__).resolve().parent


def unit(v):
    length = np.linalg.norm(v)
    if length < 1e-9:
        raise ValueError("Choose nonzero, nonparallel eye and up vectors")
    return v / length


gold=('#dfa014','#ffcb28','#ffdf68','#593803')
gray=('#d6d2cd','#eeeae4','#fffdf5','#635f59')
red=('#99201c','#dc3025','#ff6550','#611412')
def draw(name,eye,up,groups,geometry,ink=1,light_dir=(-.35,-.76,.54),resolution=2,focus=None,guides=(),arrows=()):
    normal=unit(np.array(eye))
    right=unit(np.cross(up,normal))
    basis=np.array([right,np.cross(right,normal),normal]).T
    instances=[(i,col,np.array(delta)) for ids,col,delta in groups for i in ids]
    if not instances or len({i for i, _, _ in instances}) != len(instances):
        raise ValueError(f"{name} requires a nonempty list of unique solid IDs")
    points=np.concatenate([(geometry(i)[0]+d)@basis for i,_,d in instances])
    scale=min(1400/np.ptp(points[:,0]),900/np.ptp(points[:,1]))
    offset=np.array([800,550,0])-(points.min(0)+points.max(0))*scale/2
    if focus is not None:
        center,span_mm=focus
        scale=900/span_mm
        offset=np.array([800,550,0])-np.array(center)@basis*scale
    res=resolution
    w,h=1600*res,1100*res
    chunks=[];palette=[None];parts=[0]
    for i,col,d in instances:
        v,t=geometry(i)
        xyz=((v+d)@basis*scale+offset)*res
        triangles=xyz[t[:,:3]]
        n=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        n=np.stack([np.bincount(t[:,3],weights=c) for c in n.T],axis=1)
        light=(-n@np.array(light_dir))/np.maximum(1e-8,np.linalg.norm(n,axis=1))
        chunks.append(np.column_stack([triangles.reshape(-1,9),t[:,3]+len(palette)]).astype('f'))
        palette.extend((col[0 if a<-.12 else 2 if a>.66 else 1],col[3]) for a in light)
        parts.extend([i+1]*len(n))
    raw=subprocess.check_output(['node',str(root/'depth.cjs'),str(w),str(h)],input=np.concatenate(chunks).tobytes())
    labels=np.frombuffer(raw,np.int32).reshape(h,w)
    def bgr(color):
        return tuple(bytes.fromhex(color[1:])[::-1])

    colors = np.array([(255, 255, 255)] + [bgr(c[0]) for c in palette[1:]], dtype=np.uint8)
    image = colors[labels]
    # Outline visible face boundaries, then emphasize part silhouettes.
    for ids, width in ((labels, .92), (np.asarray(parts, dtype=np.int32)[labels], 1.6)):
        edges = np.zeros_like(labels, dtype=np.uint8)
        edges[1:] |= ids[1:] != ids[:-1]
        edges[:, 1:] |= ids[:, 1:] != ids[:, :-1]
        size = max(1, round(width * ink * res))
        mask = cv2.dilate(edges, np.ones((size, size), np.uint8))
        image[mask > 0] = bgr("#433c35")
    def project(point):
        return (np.asarray(point) @ basis * scale + offset)[:2]

    def pixel(p):
        return tuple(np.rint(p * res).astype(int))

    for i, delta, target in guides:
        vertices = geometry(i)[0]
        center = (vertices.min(0) + vertices.max(0)) / 2
        a, b = project(center + delta), project(center + target)
        length = np.linalg.norm(b-a)
        if length < 10:
            continue
        direction = (b-a) / length
        for t in np.arange(0, length, 13):
            cv2.line(image, pixel(a+t*direction), pixel(a+min(t+7,length)*direction),
                     (64, 70, 81), max(2, int(res*1.65)), cv2.LINE_AA)
    for a,b in arrows:
        start, end = project(a), project(b)
        for color, width in [((255,255,255), 14), ((30,29,27), 9)]:
            cv2.arrowedLine(image, pixel(start), pixel(end), color, width*res, cv2.LINE_AA, tipLength=.23)
    result = cv2.resize(image, (1600, 1100), interpolation=cv2.INTER_AREA)
    Path(name).write_bytes(cv2.imencode(".png", result)[1].tobytes())
    return project
