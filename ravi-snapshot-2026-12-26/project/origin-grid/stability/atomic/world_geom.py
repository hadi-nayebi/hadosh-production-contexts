"""Pure numpy geometry for the Unit 5 world-space atomic edits (A04/A06/A07).
No bpy, no camera input: unit-tested with plain python (test_world_geom.py).
Quaternions are (w, x, y, z). Blender rods/heads: mesh along local +Z from 0..1,
scale = (r, r, length), rotation = track quaternion of the direction ('Z' track, 'Y' up)."""
import numpy as np

def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n < 1e-12, 1.0, n)

def qmul(a, b):
    w1, x1, y1, z1 = np.moveaxis(np.asarray(a, float), -1, 0)
    w2, x2, y2, z2 = np.moveaxis(np.asarray(b, float), -1, 0)
    return np.stack([w1*w2 - x1*x2 - y1*y2 - z1*z2, w1*x2 + x1*w2 + y1*z2 - z1*y2,
                     w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2], -1)

def qrot(q, v):
    q = np.asarray(q, float); v = np.asarray(v, float)
    u = q[..., 1:]; w = q[..., :1]
    t = 2 * np.cross(u, v)
    return v + w * t + np.cross(u, t)

def qconj(q):
    q = np.asarray(q, float).copy(); q[..., 1:] *= -1; return q

def track_quat_z_y(d):
    """Equivalent of mathutils Vector.to_track_quat('Z','Y'): local +Z -> d, local +Y as close to world +Y... 
    Blender's rule: the up axis is aligned with the world axis of the same name, projected.
    Implemented as rotation taking Z to d with minimal roll toward world Y (matches Blender within 1e-6 for
    directions not parallel to Y; checked in the bpy script against mathutils on the first frame)."""
    d = unit(d)
    z = d
    up = np.array([0.0, 1.0, 0.0])
    y = up - z * (z @ up)
    if np.linalg.norm(y) < 1e-9:
        y = np.array([0.0, 0.0, -1.0]) if z[1] > 0 else np.array([0.0, 0.0, 1.0])
        y = y - z * (z @ y)
    y = unit(y); x = np.cross(y, z)
    M = np.stack([x, y, z], 1)
    return mat_to_quat(M)

def mat_to_quat(M):
    m = M; tr = np.trace(m)
    if tr > 0:
        s = np.sqrt(tr + 1.0) * 2
        q = [0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
    elif m[1, 1] > m[2, 2]:
        s = np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
    else:
        s = np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    q = np.array(q); return q / np.linalg.norm(q)

def angle_deg(a, b):
    a = unit(a); b = unit(b)
    return np.degrees(np.arccos(np.clip(np.sum(a * b, -1), -1, 1)))

# ---------- A04: head along the shaft's world direction ----------
def a04_head(root, pin, head_loc, head_q, head_len, overlap=0.02):
    """root = shaft start (world), pin = pin centre (world), old head (loc, quat, length).
    Returns new head loc, new shaft end, dir, and the kept pin->cap distance.
    Sizes untouched: head length and radius are the caller's old values."""
    root = np.asarray(root, float); pin = np.asarray(pin, float)
    d = unit(pin - root)
    old_dir = qrot(head_q, [0, 0, 1])
    cap_old = np.asarray(head_loc, float) + old_dir * head_len
    keep = np.linalg.norm(pin - cap_old)          # pin->cap clearance, authored size, kept
    cap = pin - d * keep
    neck = cap - d * head_len
    shaft_end = neck + d * head_len * overlap
    ok = np.linalg.norm(neck - root) > 1e-6 and (neck - root) @ d > 0
    return dict(dir=d, head_loc=neck, cap=cap, shaft_end=shaft_end, keep=keep, ok=bool(ok),
                turn_deg=float(angle_deg(old_dir, d)))

# ---------- A06: world anchor + fixed world offset, billboard rotation ----------
def cam_basis(cam_q):
    return qrot(cam_q, [1, 0, 0]), qrot(cam_q, [0, 1, 0]), qrot(cam_q, [0, 0, 1])

def depth(cam_pos, cam_q, p):
    _, _, B = cam_basis(cam_q); return float((np.asarray(cam_pos) - np.asarray(p)) @ B)

def project(cam_pos, cam_q, p, F, W=1280, H=720):
    L, U, B = cam_basis(cam_q); d = np.asarray(p, float) - np.asarray(cam_pos, float)
    z = -(d @ B); return np.array([W / 2 + F * (d @ L) / z, H / 2 - F * (d @ U) / z])

def a06_span_offset(anchor_ref, label_ref, cam_pos_ref, cam_q_ref, scale_ref):
    """One visible span: move the label from its lens-pinned spot onto the ray through the same
    pixel at the anchor's depth; offset = that point - anchor (a fixed world vector for the span).
    World scale = old scale * depth ratio, so the on-screen size at the reference camera is unchanged."""
    c = np.asarray(cam_pos_ref, float); lab = np.asarray(label_ref, float)
    da = depth(c, cam_q_ref, anchor_ref); dl = depth(c, cam_q_ref, lab)
    assert da > 0 and dl > 0, (da, dl)
    target = c + (lab - c) * (da / dl)
    return dict(offset=target - np.asarray(anchor_ref, float), scale=np.asarray(scale_ref, float) * (da / dl),
                ratio=da / dl)

# ---------- A07: leader rod from pin to card edge ----------
def a07_leader(pin, card_loc, card_q, half_w, half_h):
    """World rod from the pin to where the pin->card line meets the card's rounded-rect ellipse
    clearance, the same rule memory.plate_tag used in pixels, now in the card's own world plane."""
    pin = np.asarray(pin, float); card = np.asarray(card_loc, float)
    v = card - pin
    cx = qrot(card_q, [1, 0, 0]); cy = qrot(card_q, [0, 1, 0])
    ox, oy = v @ cx, v @ cy
    ell = 1.0 / max(abs(ox) / half_w, abs(oy) / half_h, 1.0)
    end = pin + v * (1 - ell)
    return dict(start=pin, end=end, ell=ell, length=float(np.linalg.norm(end - pin)))
