# -*- coding: utf-8 -*-
"""LEGO-look cel-shaded renderer: painter's algorithm + quantized lambert + black outlines."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def _rot(az_deg, el_deg):
    az, el = np.radians(az_deg), np.radians(el_deg)
    Rz = np.array([[np.cos(az),-np.sin(az),0],[np.sin(az),np.cos(az),0],[0,0,1]])
    Rx = np.array([[1,0,0],[0,np.cos(el),-np.sin(el)],[0,np.sin(el),np.cos(el)]])
    return Rx @ Rz

def render(groups, colors, *, az=-35, el=22, width=1600, ss=3, pad=0.08,
           outline=True, shadow=True, bg=(255,255,255), focus=None,
           edge_width=2, crease_deg=52, bands=(0.62, 0.82, 1.0), return_ctx=False):
    """
    groups: list of (name, tris) or (name, tris, outline_flag) in world units
    colors: dict name -> (r,g,b) base color
    focus: optional (cx,cy,cz,radius) world sphere to frame instead of whole scene
    returns PIL RGB image
    """
    R = _rot(az, el)
    groups = [g if len(g)==3 else (g[0], g[1], True) for g in groups]
    tris_all = np.concatenate([g[1] for g in groups])
    cam_all = tris_all.reshape(-1,3) @ R.T           # x right, y depth, z up
    if focus is not None:
        c = np.array(focus[:3]) @ R.T; r = focus[3]
        mnx, mxx = c[0]-r, c[0]+r
        mnz, mxz = c[2]-r, c[2]+r
    else:
        mnx, mxx = cam_all[:,0].min(), cam_all[:,0].max()
        mnz, mxz = cam_all[:,2].min(), cam_all[:,2].max()
    spanx, spanz = mxx-mnx, mxz-mnz
    mnx -= spanx*pad; mxx += spanx*pad; mnz -= spanz*pad; mxz += spanz*pad
    spanx, spanz = mxx-mnx, mxz-mnz

    W = width*ss
    scale = W/spanx
    H = int(spanz*scale)+1
    img = Image.new('RGB', (W, H), bg)

    # ---- ground shadow (project all tris to z=min plane of scene) ----
    if shadow and focus is None:
        zmin = tris_all[:,:,2].min()
        sh = tris_all.copy(); sh[:,:,2] = zmin
        shc = sh.reshape(-1,3) @ R.T
        sx = (shc[:,0]-mnx)*scale
        sy = H - (shc[:,2]-mnz)*scale
        smask = Image.new('L',(W,H),0); sd = ImageDraw.Draw(smask)
        q = np.stack([sx,sy],1).reshape(-1,3,2)
        for t in q[::2]:
            sd.polygon([tuple(t[0]),tuple(t[1]),tuple(t[2])], fill=44)
        smask = smask.filter(ImageFilter.GaussianBlur(6*ss))
        black = Image.new('RGB',(W,H),(120,116,108))
        img.paste(black, (0,0), smask)

    d = ImageDraw.Draw(img)
    light = np.array([0.35,-0.55,0.75]); light /= np.linalg.norm(light)

    # ---- collect per-group face data ----
    all_faces=[]   # (depth, px(3,2), color)
    all_edges=[]   # (depth, p0, p1)
    for name, tris, oflag in groups:
        col = np.array(colors.get(name, (200,200,200)), float)
        camv = tris.reshape(-1,3) @ R.T
        camt = camv.reshape(-1,3,3)
        px = np.empty((len(camt),3,2))
        px[:,:,0] = (camt[:,:,0]-mnx)*scale
        px[:,:,1] = H - (camt[:,:,2]-mnz)*scale
        depth = camt[:,:,1].mean(1)
        n = np.cross(tris[:,1]-tris[:,0], tris[:,2]-tris[:,0])
        nl = np.linalg.norm(n,axis=1); nl[nl==0]=1; n = n/nl[:,None]
        lum = np.abs(n @ light)
        # quantize to bands
        b = np.digitize(lum, [0.45, 0.75])
        shade = np.array(bands)[b]
        cols = np.clip(col[None,:]*shade[:,None] + 14, 0, 255).astype(int)
        for i in range(len(camt)):
            all_faces.append((depth[i], px[i], tuple(cols[i])))

        if outline and oflag:
            # silhouette + crease edges via edge->faces map
            v = tris.reshape(-1,3)
            vr = np.round(v, 6)
            uverts, inv = np.unique(vr, axis=0, return_inverse=True)
            f = inv.reshape(-1,3)
            # drop duplicate (incl. reversed double-sided) faces before edge analysis
            fkey = np.sort(f, axis=1)
            _, keep_idx = np.unique(fkey, axis=0, return_index=True)
            keep_idx = np.sort(keep_idx)
            f = f[keep_idx]
            n_e = n[keep_idx]
            cam_n = (n_e @ R.T)                   # normals in cam space; y = view dir
            facing = cam_n[:,1] < 0
            vr = uverts
            edges = {}
            for fi in range(len(f)):
                for a,bb in ((0,1),(1,2),(2,0)):
                    key = (min(f[fi,a],f[fi,bb]), max(f[fi,a],f[fi,bb]))
                    edges.setdefault(key, []).append(fi)
            pxv = np.empty((len(vr),2))
            camvv = vr @ R.T
            pxv[:,0] = (camvv[:,0]-mnx)*scale
            pxv[:,1] = H - (camvv[:,2]-mnz)*scale
            depv = camvv[:,1]
            cosc = np.cos(np.radians(crease_deg))
            for (a,bb), fl in edges.items():
                if abs(pxv[a][0]-pxv[bb][0])+abs(pxv[a][1]-pxv[bb][1]) < 1.2: continue
                draw_e = False
                if len(fl)==1:
                    draw_e = False   # boundary edges of non-manifold CAD -> interior hatching
                else:
                    f0,f1 = fl[0], fl[1]
                    if facing[f0] != facing[f1]:
                        draw_e = True                     # silhouette
                    elif facing[f0] and (n_e[f0] @ n_e[f1]) < cosc:
                        draw_e = True                     # crease
                if draw_e:
                    all_edges.append(((depv[a]+depv[bb])/2, tuple(pxv[a]), tuple(pxv[bb])))

    # ---- paint far->near with edges interleaved at their own depth ----
    # (a nearer face painted later covers a farther edge -> approximate hidden-line removal;
    #  edge depth biased slightly toward viewer so it wins over its own faces)
    prims = [(-dep, 0, p, c) for dep, p, c in all_faces]
    prims += [(-(dep - 0.0002), 1, p0, p1) for dep, p0, p1 in all_edges]
    prims.sort(key=lambda t: t[0])
    ec = (30,28,26)
    for it in prims:
        if it[1]==0:
            _,_,p,c = it
            d.polygon([tuple(p[0]),tuple(p[1]),tuple(p[2])], fill=c)
        else:
            _,_,p0,p1 = it
            d.line([p0,p1], fill=ec, width=edge_width*ss)

    img = img.resize((width, int(H/ss)), Image.LANCZOS)
    if return_ctx:
        def world_to_px(p3):
            c = np.asarray(p3) @ R.T
            return ((c[0]-mnx)*scale/ss, (H - (c[2]-mnz)*scale)/ss)
        return img, world_to_px
    return img
