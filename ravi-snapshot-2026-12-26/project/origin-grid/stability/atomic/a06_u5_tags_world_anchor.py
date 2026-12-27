"""Atomic A06 (Unit 5): axis words and porcelain boat tags get world anchors; they only turn to face
the camera (rotation only). One aspect: label POSITION and SIZE source (lens-pinned -> world).

Old (memory.py:159 label(), 168-169 card()/label()): placed at screen(x, y, z=.83/.86/.92), i.e. a
fixed pixel position 0.83-0.92 units in front of the lens, scale = px * z / F (constant pixels).
New, per visible span of each object (a span = one contiguous run of visible frames):
  anchor(f)  = world point it labels, from world objects only, no camera:
               tags            -> 'Pin | <boat>' location
               'Axis word size'    -> + end of the size axis   (origin + delta*18)
               'Axis word history' -> near end of history axis (origin - delta*10*0.86)
               'Axis word speed'   -> + end of the speed axis  (origin + delta*13)
               where delta = loc('Axis <k> + 1') - loc('Axis <k> + 0') and
               origin = loc('Axis <k> + 0') - 0.28*delta  (memory.grille dash rule)
  offset     = fixed world vector for the span, set once at the span's reference frame (max opacity
               nearest the span middle): the point on the camera ray through the label's current
               pixel, at the anchor's depth, minus the anchor. So at the reference camera the label
               is on the same pixel at the same size; afterwards it rides its anchor in the world.
  scale      = old scale at the reference frame x depth ratio, then constant (world size).
  rotation   = unchanged old keys (camera-facing billboard: rotation only).
  lettering  = its card's position + card normal * eps (eps = 1% of the card's world half height),
               so the words stay on the card face.
Asserts per frame: loc == anchor(f) + offset(span) (<=1e-6), scale constant in a span, rotation
bit-equal to old and facing the camera (<=0.5 deg), and the position formula uses no camera term
after the reference frame (recomputed from world anchors only and compared).
Writes reports/A06.json and reports/A06-tags.json (the card frames A07 reuses)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy_tracks as T
import world_geom as G

AXES = {'size': ('+', 18, 1.0), 'history': ('-', 10, -0.86), 'speed': ('+', 13, 1.0)}
TAGS = ['speedboat', 'houseboat']

def axis_anchor(k, fr):
    _, count, sgn = AXES[k]
    d0 = T.read_all(T.ob(f'Axis {k} + 0'), fr); d1 = T.read_all(T.ob(f'Axis {k} + 1'), fr)
    delta = d1['location'] - d0['location']
    origin = d0['location'] - 0.28 * delta
    vis = T.visible(d0) & T.visible(d1)
    return origin + delta * count * sgn, vis

def ref_index(alpha, i0, i1):
    seg = alpha[i0:i1 + 1]; top = np.flatnonzero(seg >= seg.max() - 1e-6)
    mid = (i1 - i0) / 2; return i0 + int(top[np.argmin(abs(top - mid))])

def convert(o, anchor, anchor_vis, fr, cpos, cq, F, extra=None):
    """Rekey one label/card. Returns per-frame new locations and span info."""
    tr = T.read_all(o, fr); vis = T.visible(tr)
    miss = vis & ~anchor_vis
    assert not miss.any(), f'{o.name}: visible while its anchor is hidden at frames {fr[miss][:8].tolist()}'
    loc = tr['location'].copy(); scl = tr['scale'].copy(); info = []
    for i0, i1 in T.spans(vis):
        r = ref_index(tr['color'][:, 3], i0, i1)
        v = os.getenv('A06_REF_' + ''.join(ch for ch in o.name if ch.isalnum()))
        if v and i0 <= int(v) - int(fr[0]) <= i1: r = int(v) - int(fr[0])
        cv = G.a06_span_offset(anchor[r], tr['location'][r], cpos[r], cq[r], tr['scale'][r])
        loc[i0:i1 + 1] = anchor[i0:i1 + 1] + cv['offset']
        scl[i0:i1 + 1] = cv['scale']
        # reporting only: on-screen size ratio new/old and pixel drift vs old pin
        dn = np.array([G.depth(cpos[i], cq[i], loc[i]) for i in range(i0, i1 + 1)])
        do = np.array([G.depth(cpos[i], cq[i], tr['location'][i]) for i in range(i0, i1 + 1)])
        size_ratio = (cv['scale'][1] / dn) / (tr['scale'][i0:i1 + 1, 1] / do)
        px_old = np.array([G.project(cpos[i], cq[i], tr['location'][i], F) for i in range(i0, i1 + 1)])
        px_new = np.array([G.project(cpos[i], cq[i], loc[i], F) for i in range(i0, i1 + 1)])
        px_anchor = np.array([G.project(cpos[i], cq[i], anchor[i], F) for i in range(i0, i1 + 1)])
        cam_move = float(np.linalg.norm(cpos[i0:i1 + 1] - cpos[r], axis=1).max())
        cam_turn = float(G.angle_deg(G.qrot(cq[i0:i1 + 1], [0, 0, 1]), G.qrot(cq[r], [0, 0, 1])).max())
        info.append(dict(frames=[int(fr[i0]), int(fr[i1])], ref=int(fr[r]), offset_world=cv['offset'].round(6).tolist(),
                         depth_ratio=round(cv['ratio'], 4),
                         px_at_ref_old=px_old[r - i0].round(2).tolist(), px_at_ref_new=px_new[r - i0].round(2).tolist(),
                         px_offset_from_anchor_at_ref=(px_old[r - i0] - px_anchor[r - i0]).round(1).tolist(),
                         size_ratio_min=round(float(size_ratio.min()), 3), size_ratio_max=round(float(size_ratio.max()), 3),
                         px_move_vs_old_max=round(float(np.linalg.norm(px_new - px_old, axis=1).max()), 1),
                         camera_move_world=round(cam_move, 4), camera_turn_deg=round(cam_turn, 2)))
    return tr, vis, loc, scl, info

def check(o, tr, vis, anchor, loc_expect, fr, cq):
    t2 = T.read_all(o, fr)
    assert np.allclose(t2['location'][vis], loc_expect[vis], atol=1e-6), f'{o.name}: position not anchor+offset'
    assert np.array_equal(t2['rotation_quaternion'], tr['rotation_quaternion']), f'{o.name}: rotation changed'
    for i0, i1 in T.spans(vis):
        s = t2['scale'][i0:i1 + 1]; assert np.ptp(s, axis=0).max() <= 1e-9, f'{o.name}: scale varies in span'
        off = t2['location'][i0:i1 + 1] - anchor[i0:i1 + 1]
        assert np.ptp(off, axis=0).max() <= 1e-6, f'{o.name}: offset not world-fixed in span'
    face = G.angle_deg(G.qrot(G.unit(t2['rotation_quaternion'][vis]), [0, 0, 1]), G.qrot(cq[vis], [0, 0, 1]))
    assert len(face) == 0 or face.max() <= 0.5, f'{o.name}: not a camera-facing billboard ({face.max():.2f} deg)'
    assert np.allclose(t2['location'][~vis], tr['location'][~vis]), f'{o.name}: touched hidden frames'
    return float(face.max()) if len(face) else 0.0

def run():
    tm = T.Timer('A06'); fr = T.frames(); cpos, cq, F = T.cam_track(fr); rep = {}; tagframes = {}
    for k in AXES:
        o = T.ob('Axis word ' + k); anc, av = axis_anchor(k, fr)
        tr, vis, loc, scl, info = convert(o, anc, av, fr, cpos, cq, F)
        T.write(o, 'location', fr, loc); T.write(o, 'scale', fr, scl)
        rep[o.name] = dict(anchor=f'axis {k} ' + ('+ end' if AXES[k][2] > 0 else 'near end'), spans=info,
                           face_dev_deg_max=round(check(o, tr, vis, anc, loc, fr, cq), 3))
    for k in TAGS:
        pin = T.read_all(T.ob('Pin | ' + k), fr); anc, av = pin['location'], T.visible(pin)
        card = T.ob(f'Tag | {k} • porcelain'); let = T.ob(f'Tag | {k} • lettering')
        tr, vis, loc, scl, info = convert(card, anc, av, fr, cpos, cq, F)
        T.write(card, 'location', fr, loc); T.write(card, 'scale', fr, scl)
        rep[card.name] = dict(anchor='Pin | ' + k, spans=info, face_dev_deg_max=round(check(card, tr, vis, anc, loc, fr, cq), 3))
        # lettering: on the card face, eps along the card normal
        lt = T.read_all(let, fr); lv = T.visible(lt)
        assert not (lv & ~vis).any(), f'{let.name}: visible without its card'
        lloc = lt['location'].copy(); lscl = lt['scale'].copy(); linfo = []
        for i0, i1 in T.spans(vis):
            r = next(s['ref'] for s in info if s['frames'][0] == int(fr[i0])) - int(fr[0])
            # eps: just enough for the words to sort in front of the card face (1% of the card's world
            # half height). The old lens-pinned depth gap (.92 vs .86) scaled to world would float the
            # words ~2/3 of a card width off the face and slide them across it as the camera turns.
            ys = [v.co.y for v in card.data.vertices]
            eps = 0.01 * (max(ys) - min(ys)) / 2 * scl[r][1]
            n = G.qrot(G.unit(tr['rotation_quaternion'][i0:i1 + 1]), [0, 0, 1])
            lloc[i0:i1 + 1] = loc[i0:i1 + 1] + n * eps
            ratio = G.depth(cpos[r], cq[r], lloc[r]) / G.depth(cpos[r], cq[r], lt['location'][r])
            lscl[i0:i1 + 1] = lt['scale'][r] * ratio
            linfo.append(dict(frames=[int(fr[i0]), int(fr[i1])], eps_world=round(float(eps), 6), depth_ratio=round(float(ratio), 4)))
        keep = ~lv; lloc[keep] = lt['location'][keep]; lscl[keep] = lt['scale'][keep]
        T.write(let, 'location', fr, lloc); T.write(let, 'scale', fr, lscl)
        l2 = T.read_all(let, fr)
        assert np.allclose(l2['location'][lv], lloc[lv], atol=1e-6) and np.array_equal(l2['rotation_quaternion'], lt['rotation_quaternion'])
        rep[let.name] = dict(on_card=card.name, spans=linfo)
        cw = card.data.vertices; xs = [v.co.x for v in cw]; ys = [v.co.y for v in cw]
        tagframes[k] = dict(half_w_mesh=(max(xs) - min(xs)) / 2, half_h_mesh=(max(ys) - min(ys)) / 2,
                            spans=[[s['frames'][0], s['frames'][1], s['ref']] for s in info])
    (T.REPORTS).mkdir(exist_ok=True); (T.REPORTS / 'A06-tags.json').write_text(json.dumps(tagframes, indent=1))
    return tm.report(dict(objects=rep))

if __name__ == '__main__':
    run()
    if os.getenv('A_SAVE'):
        import bpy; bpy.ops.wm.save_as_mainfile(filepath=os.environ['A_SAVE'])
