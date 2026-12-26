"""Shared helpers for Unit 6 atomic world-space edits B9 (labels) and B10 (lines).

Rule (Hadi 15:18/15:21): position comes from a world anchor, never from the camera. Text may face the camera
(rotation only). How a lens-pinned track becomes a world track (one visible span at a time):
  * ref frame r = max opacity nearest the span middle (override: env B_REF_<alnum name>=<frame>).
  * ratio = depth(anchor)/depth(old point) at r; world size = old size x ratio (so at r: same pixel, same size).
  * offset(f) = new(f) - anchor(f) is a world vector. At r it is the point on the ref camera ray through the
    old pixel at the anchor's depth. Moving away from r frame by frame:
      - camera MOVED between the two frames -> offset held (world-fixed: the camera cannot drag it);
      - camera STILL -> the old track's own motion relative to its anchor (grow arcs, bounces, authored slides)
        is carried over, measured in camera space at the anchor depth and turned into world with the REF
        camera basis. With a still camera that motion cannot be camera compensation, so it is authored.
  * Result: on every frame where the camera moves, the object rides only its world anchor.
Anchor specs: ('obj', name) follows an object's world location; ('mean', [names]) follows their mean;
('static', name) a fixed point = that object's location (asserted constant over its visible frames, else its
value at the span ref frame)."""
import os, numpy as np
import bpy_tracks as T
import world_geom as G

def ob_any(name):
    """Like T.ob but any rotation mode (FONT labels may be Euler; rotation is never rewritten here)."""
    import bpy
    o = bpy.data.objects.get(name)
    assert o is not None, f'missing object: {name}'
    assert o.parent is None and not o.constraints, f'{name}: parent/constraints'
    ad = o.animation_data
    if ad: assert not ad.nla_tracks and not ad.drivers, f'{name}: NLA/drivers'
    return o

def track(o, fr):
    tr = {p: T.read(o, p, fr) for p in ('location', 'scale', 'color')}
    rm = 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler'
    if rm == 'rotation_quaternion':
        tr['rot'] = T.read(o, rm, fr)
    else:   # read Euler without adding it to T.CH (read_all iterates T.CH)
        act = o.animation_data.action if o.animation_data else None
        st = list(o.rotation_euler)
        tr['rot'] = np.stack([[fc.evaluate(float(f)) for f in fr] if (fc := (act.fcurves.find(rm, index=i) if act else None)) else
                              np.full(len(fr), st[i]) for i in range(3)], 1)
    tr['rot_mode'] = rm
    return tr

def anchor_track(spec, fr, ref_index=None):
    import bpy
    kind, arg = spec
    if kind == 'obj':
        o = ob_any(arg); return T.read(o, 'location', fr)
    if kind == 'mean':
        return np.mean([T.read(ob_any(n), 'location', fr) for n in arg if n in bpy.data.objects], axis=0)
    if kind == 'static':
        o = ob_any(arg); tr = track(o, fr); v = T.visible(tr)
        pts = tr['location'][v] if v.any() else tr['location']
        if np.ptp(pts, axis=0).max() <= 1e-6: return np.repeat(pts[:1], len(fr), 0)
        i = ref_index if ref_index is not None else len(fr) // 2
        return np.repeat(tr['location'][i:i + 1], len(fr), 0)
    raise ValueError(spec)

def ref_index(alpha, i0, i1, name):
    v = os.getenv('B_REF_' + ''.join(c for c in name if c.isalnum()))
    if v and i0 <= int(v) - 1 <= i1: return int(v) - 1  # frames start at 1
    seg = alpha[i0:i1 + 1]; top = np.flatnonzero(seg >= seg.max() - 1e-6)
    return i0 + int(top[np.argmin(abs(top - (i1 - i0) / 2))])

def cam_still(cpos, cq):
    """still[i] True when the camera did not move between frame i-1 and i."""
    s = np.zeros(len(cpos), bool)
    dp = np.linalg.norm(np.diff(cpos, axis=0), axis=1)
    da = G.angle_deg(G.qrot(cq[1:], [0, 0, 1]), G.qrot(cq[:-1], [0, 0, 1]))
    du = G.angle_deg(G.qrot(cq[1:], [0, 1, 0]), G.qrot(cq[:-1], [0, 1, 0]))
    s[1:] = (dp < 1e-7) & (da < 1e-5) & (du < 1e-5)
    return s

def to_cam(cpos, cq, p):
    L, U, B = G.cam_basis(cq); d = p - cpos
    return np.stack([(d * L).sum(-1), (d * U).sum(-1), (d * B).sum(-1)], -1)   # z negative in front

def world_span(old, anchor, i0, i1, r, cpos, cq, still):
    """old/anchor: (N,3) world tracks. Returns new world points for i0..i1 and the size ratio."""
    ca = to_cam(cpos, cq, anchor); co = to_cam(cpos, cq, old)
    za, zo = -ca[:, 2], -co[:, 2]
    assert za[r] > 0 and zo[r] > 0, ('behind camera at ref', za[r], zo[r])
    ratio = za[r] / zo[r]
    q = co * (za / np.where(zo == 0, 1, zo))[:, None]           # old point slid along its ray to anchor depth
    rel = q - ca                                                  # apparent offset from anchor, camera space
    L, U, B = G.cam_basis(cq[r]); Rr = np.stack([L, U, B], 1)     # ref camera basis (columns)
    off = np.zeros((len(old), 3))
    off[r] = cpos[r] + (old[r] - cpos[r]) * ratio - anchor[r]
    for i in range(r + 1, i1 + 1):
        off[i] = off[i - 1] + (Rr @ (rel[i] - rel[i - 1]) if still[i] else 0)
    for i in range(r - 1, i0 - 1, -1):
        off[i] = off[i + 1] + (Rr @ (rel[i] - rel[i + 1]) if still[i + 1] else 0)
    new = anchor + off
    return new[i0:i1 + 1], ratio, off[i0:i1 + 1]

def riding(anchor, i0, i1, cpos, cq):
    """True if the anchor itself is lens-pinned over the span (camera moves, anchor's camera coords don't)."""
    ca = to_cam(cpos[i0:i1 + 1], cq[i0:i1 + 1], anchor[i0:i1 + 1])
    cam_move = np.linalg.norm(cpos[i0:i1 + 1] - cpos[i0], axis=1).max()
    cam_turn = G.angle_deg(G.qrot(cq[i0:i1 + 1], [0, 0, 1]), G.qrot(cq[i0], [0, 0, 1])).max()
    return bool((cam_move > 1e-4 or cam_turn > 0.05) and np.ptp(ca, axis=0).max() < 1e-5)

def check_world(new_loc, anchor, still, vis, name, tol=1e-6):
    """Per frame: wherever the camera moved, offset from the anchor is unchanged from the previous frame."""
    off = new_loc - anchor
    for i0, i1 in T.spans(vis):
        for i in range(i0 + 1, i1 + 1):
            if not still[i]:
                assert np.abs(off[i] - off[i - 1]).max() <= tol, f'{name}: offset changed while camera moved at index {i}'
