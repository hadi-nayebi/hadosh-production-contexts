"""Unit 6 reusable label entrance: grow in place from a 3 % dot to exactly 100 % on the spoken word, then the
kit's Unit 1 three bounces (screen-up hops), with an optional leader line that stays attached and arrives WITH
the label. Written by W04 (U6-04, ID labels "houseboat"/"cutter"); other workers call it for the role labels
("a home"/"patrol") and the "house" label.

    import sys; sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04')
    import label_grow as LG
    info = LG.grow_label(bpy.data.objects['ID houseboat'], bpy.data.objects['ID houseboat • leader'],
                         P=62, first_visible=50, bounce=True)

Args
  label          bpy object (FONT or mesh), origin = its visual centre (Unit 6 text is CENTER/CENTER aligned).
  leader         optional bpy MESH line: local z 0..1, origin = far (arrow) end, scale.z = length, z-end touches the
                 label. Its far end stays where the baked scene puts it; its label end is the attach point taken
                 at full size, scaled by k about the label centre and carried with every hop. Direction (rotation
                 quaternion) and length (scale.z) are re-solved each frame; thickness kept. alpha = full_alpha * k.
  P              frame where the label is exactly 100 % (= first bounce contact). Put it ON the word frame.
  first_visible  old first frame the label/leader could be seen (start of its old fade). Frames first_visible..
                 P-apex_i-1 become hidden (scale HIDDEN, alpha 0). Default P-apex_i.
  bounce         True: kit U1_HOPS (9, 6, 4 frames, one gravity) along camera-up, first hop U1_HOP_PX on screen,
                 evaluated per frame (works under a moving camera). False: grow only.
  apex_i         grow length in frames (default 8 = KIT.FLIGHT_FRAMES//2, as the Unit 5 tags).
  rest           frame whose values are "full size" (default: first frame >= first_visible where the label's
                 alpha reaches its max within 150 frames, or P if later).
Rules (kit/motion.py): k = grow_profile(apex_i, apex_i, DOT): 3 % at P-apex_i, quadratic ease-out, 1.0 at P, never
above 1. Label alpha = its full alpha from the dot frame (scale does the reveal, as Unit 5 tags). Everything is
written on top of the baked values, keys only from first_visible to the guard frame (last contact + 1), where every
written channel is given back its original value, so later motion (tracking, exit fades) is untouched. Channels the
object had no curve for get a curve holding the original static value outside the written range.
Returns a params dict (frames, g, px per unit, contacts) for verify.txt.
"""
import sys
import bpy
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import motion as KIT

HIDDEN = 1e-9          # the scene's own hidden scale (Cut 16 keys 9.99e-10)
CHANNELS = (('location', 3), ('rotation_quaternion', 4), ('scale', 3), ('color', 4))


def _find(obj, path, i):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path == path and fc.array_index == i:
                return fc
    return None


def _ev(obj, path, n, f):
    out = []
    for i in range(n):
        fc = _find(obj, path, i)
        out.append(fc.evaluate(f) if fc else getattr(obj, path)[i])
    return out


def _fc(obj, path, i, hold_frames):
    """Existing curve, or a new one holding the object's static value at hold_frames (outside the written range)."""
    fc = _find(obj, path, i)
    if fc is None:
        static = getattr(obj, path)[i]
        if obj.animation_data is None:
            obj.animation_data_create()
        fc = obj.animation_data.action.fcurves.new(path, index=i, action_group=obj.name)
        for f in hold_frames:
            k = fc.keyframe_points.insert(f, static, options={'FAST'}); k.interpolation = 'CONSTANT'
    return fc


def _key(obj, path, f, vals, hold):
    for i, v in enumerate(vals):
        k = _fc(obj, path, i, hold).keyframe_points.insert(f, v, options={'REPLACE', 'FAST'})
        k.interpolation = 'LINEAR'


def _px(scene, cam, p):
    c = world_to_camera_view(scene, cam, p)
    return Vector((c.x * scene.render.resolution_x, (1 - c.y) * scene.render.resolution_y))


def _ppu(scene, cam, p, u, eps=1e-4):
    return (_px(scene, cam, p) - _px(scene, cam, p + u * eps)).length / eps


def grow_label(label, leader=None, P=None, first_visible=None, bounce=True, apex_i=KIT.FLIGHT_FRAMES // 2,
               hops=KIT.U1_HOPS, hop_px=KIT.U1_HOP_PX, dot=KIT.DOT, rest=None):
    scene, cam = bpy.context.scene, bpy.context.scene.camera
    S0 = P - apex_i
    contacts = KIT.contact_frames(P, hops) if bounce else [P]
    end = contacts[-1]
    G = end + 1
    first_visible = S0 if first_visible is None else min(first_visible, S0)
    obs = [label] + ([leader] if leader else [])

    # ---- read the original (baked) state before writing anything
    def snap(o, f):
        return {p: _ev(o, p, n, f) for p, n in CHANNELS}
    lo = first_visible - 1
    orig = {o.name: {f: snap(o, f) for f in range(lo, G + 1)} for o in obs}
    if rest is None:
        fa = _find(label, 'color', 3)
        al = [(fa.evaluate(f) if fa else label.color[3], f) for f in range(first_visible, first_visible + 151)]
        mx = max(a for a, _ in al)
        rest = max(P, next(f for a, f in al if a >= mx - 1e-6))
    full = {o.name: snap(o, rest) for o in obs}
    hold = (lo, G)                                  # new curves hold the static value at these frames

    L0 = full[label.name]
    if leader:
        D0 = full[leader.name]
        q_full = Quaternion(D0['rotation_quaternion']).normalized()
        tip_full = Vector(D0['location']) + q_full @ Vector((0, 0, D0['scale'][2]))
        attach = tip_full - Vector(L0['location'])  # attach point relative to the label centre at full size

    # ---- hop offsets: camera-up per frame, sized to screen px at each point's own depth
    hop1 = 0.5 * (hops[0] // 2) * (hops[0] - hops[0] // 2)
    heights_px = [h * hop_px / hop1 for h in KIT.bounce_heights(1.0, hops)] if bounce else [0.0]
    ups = {}
    for f in range(P, end + 1):
        scene.frame_set(f)
        ups[f] = (cam.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    scene.frame_set(P)
    ppu_P = _ppu(scene, cam, Vector(orig[label.name][P]['location']), ups[P])
    prof = KIT.grow_profile(apex_i, apex_i, dot)

    for f in range(first_visible, G):
        if f < S0:                                  # hidden (was the start of the old fade)
            for o in obs:
                _key(o, 'scale', f, [HIDDEN] * 3, hold)
                _key(o, 'color', f, list(full[o.name]['color'][:3]) + [0.0], hold)
            continue
        k = prof[f - S0] if f <= P else 1.0
        o = orig[label.name][f]
        lc = Vector(o['location'])
        h = heights_px[f - P] if f >= P else 0.0
        if h:
            scene.frame_set(f)
            lc = lc + ups[f] * (h / _ppu(scene, cam, lc, ups[f]))
        _key(label, 'location', f, list(lc), hold)
        _key(label, 'scale', f, [L0['scale'][i] * k for i in range(3)], hold)
        _key(label, 'color', f, list(L0['color']), hold)
        if leader:
            d = orig[leader.name][f]
            a_end = Vector(d['location'])
            tip = Vector(o['location']) + attach * k
            if h:
                tip = tip + ups[f] * (h / _ppu(scene, cam, tip, ups[f]))
            dvec = tip - a_end
            q = (q_full @ Vector((0, 0, 1))).rotation_difference(dvec.normalized()) @ q_full
            if q.dot(q_full) < 0:
                q.negate()
            _key(leader, 'location', f, list(a_end), hold)
            _key(leader, 'rotation_quaternion', f, list(q), hold)
            _key(leader, 'scale', f, [D0['scale'][0], D0['scale'][1], dvec.length], hold)
            _key(leader, 'color', f, list(D0['color'][:3]) + [D0['color'][3] * k], hold)

    # ---- guard: give every written channel back its original value at G
    for ob in obs:
        og = orig[ob.name][G]
        for p, n in CHANNELS:
            if p == 'rotation_quaternion' and ob is label:
                continue
            if p == 'location' or p == 'rotation_quaternion':
                if ob is label and p == 'location' or ob is leader:
                    _key(ob, p, G, og[p], hold)
            else:
                _key(ob, p, G, og[p], hold)
        for fc in ob.animation_data.action.fcurves:
            fc.update()
    if scene.frame_current != P:
        scene.frame_set(P)
    return dict(label=label.name, leader=leader.name if leader else None, P=P, dot_frame=S0,
                first_visible_old=first_visible, rest=rest, apex_i=apex_i, dot=dot, bounce=bounce,
                hops=list(hops), contacts=contacts, hop_px=hop_px if bounce else 0.0,
                px_per_world_unit_at_P=ppu_P, guard_frame=G, grow=[round(x, 4) for x in prof])
