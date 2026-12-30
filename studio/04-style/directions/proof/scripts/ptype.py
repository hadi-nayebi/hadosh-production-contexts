"""Condition 7: the type rules on every frame of a move, not only the key.
For each frame: the text's projected box and true em from the camera geometry (exact), then a render cropped to the
box plus 40 px (Cycles border render, same settings as the still), measured as the reviewers measure (pkit.type_measure:
core against the 2-6 px glyph ring, the halo band); title-safe from the measured ink box."""
import os
import json
import time
import bpy
import pkit as K

D = K.D


def run_crops(name, sc, cams, text_objs, txt_loc, em_m, bbox_of, pad=40, frames=None, tilt_deg=None):
    fdir = f'{K.PROOF}/frames/{name}_type'
    os.makedirs(fdir, exist_ok=True)
    out = {}
    r = sc.render
    for f in (frames or range(1, len(cams) + 1)):
        sc.frame_set(f)
        c = cams[f - 1]
        box = bbox_of(text_objs, c)
        x0, y0, x1, y1 = max(0, box[0] - pad), max(0, box[1] - pad), min(D.W, box[2] + pad), min(D.H, box[3] + pad)
        r.use_border = True
        r.use_crop_to_border = True
        r.border_min_x, r.border_max_x = x0 / D.W, x1 / D.W
        r.border_min_y, r.border_max_y = 1 - y1 / D.H, 1 - y0 / D.H
        p = f'{fdir}/c{f:03d}.png'
        r.filepath = p
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        emp = round(float(D.em_px(c, txt_loc, em_m)), 1)
        m = K.type_measure(p, box, offset=(x0, y0), tilt_deg=tilt_deg, em_px=emp)
        m.update(em_px=emp, box=box, render_s=round(time.time() - t0, 1),
                 box_title_safe=bool(box[0] >= 96 and box[2] <= 1824 and box[1] >= 54 and box[3] <= 1026))
        out[f] = m
        print('TYPE', f, m, flush=True)
        json.dump(out, open(f'{fdir}/type.json', 'w'), indent=1)
    r.use_border = False
    return out


def bbox_of(obs, c):
    """the projected box (px) of text objects' evaluated glyph meshes through camera c"""
    import numpy as np
    P = []
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in obs:
        me = ob.evaluated_get(dg).to_mesh()
        P += [ob.matrix_world @ vv.co for vv in me.vertices]
        ob.evaluated_get(dg).to_mesh_clear()
    P = np.array(P)
    uu, vv, z = c.px(P)
    return [int(uu.min()), int(vv.min()), int(uu.max()) + 1, int(vv.max()) + 1]
