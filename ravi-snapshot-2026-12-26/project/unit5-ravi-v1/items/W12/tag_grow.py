"""Reusable grow-in-place + kit bounce for a Unit 5 scene tag (plate + lettering + leader line to its arrow).
Written by W12 for SPEEDBOAT (U5-12); W14 calls the same function for HOUSEBOAT with params.json.

Mechanism (one rule, all from kit/motion.py):
  * plate + lettering are ONE unit: both scale by k(f) about the plate centre, and the lettering's offset from that
    centre is scaled by the same k, so the pair never drifts apart.
  * k(f) = kit.grow_profile(apex_i, apex_i): 3 % dot at P-apex_i, quadratic ease-out, exactly 1.0 at P, never above.
  * full opacity (the tag's own final alpha) from the first visible frame; hidden (scale 1e-9, alpha 0) before it.
  * P = first contact C; then kit bounce_heights(g, U1_HOPS) along camera-up (pure screen-up at constant depth),
    g chosen so the first hop peak is U1_HOP_PX on screen (Unit 1 measured 22.9 px).
  * leader: its arrow end (the baked leader origin) stays where the scene puts it; its tag end is the attach point on
    the plate (taken from the baked leader at full size), scaled by k about the plate centre and moved with the hop.
    Length (scale.z, local z 0..1) and direction are re-solved each frame; roll and line thickness kept.
Everything is added on top of the baked curves evaluated at each frame, so later motion (lift, exit) is untouched;
a guard key at C_end+1 holds the original value there.
"""
import sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import motion as KIT

HIDDEN = 1e-9


def _fc(obj, path, i):
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path == path and fc.array_index == i:
            return fc
    raise KeyError((obj.name, path, i))


def _ev(obj, path, n, f):
    return [_fc(obj, path, i).evaluate(f) for i in range(n)]


def _key(obj, path, f, vals, interp='LINEAR'):
    for i, v in enumerate(vals):
        fc = _fc(obj, path, i)
        k = fc.keyframe_points.insert(f, v, options={'REPLACE', 'FAST'})
        k.interpolation = interp


def _px(scene, cam, p):
    c = world_to_camera_view(scene, cam, p)
    return Vector((c.x * scene.render.resolution_x, (1 - c.y) * scene.render.resolution_y))


def grow_tag_in_place(plate, lettering, leader, P, first_visible=None, apex_i=KIT.FLIGHT_FRAMES // 2,
                      hops=KIT.U1_HOPS, hop_px=KIT.U1_HOP_PX, dot=KIT.DOT, bounce=True):
    """plate/lettering/leader: bpy objects (baked, one key per frame or held keys). P: frame of 100 % (first contact).
    first_visible: the old first visible frame (frames first_visible..P-apex_i-1 become hidden). Returns params dict."""
    scene = bpy.context.scene
    cam = scene.camera
    S0 = P - apex_i                                   # dot frame
    contacts = KIT.contact_frames(P, hops) if bounce else [P]
    end = contacts[-1]
    first_visible = S0 if first_visible is None else first_visible

    # --- original (baked) state, read before writing anything
    frames = list(range(first_visible, end + 2))
    orig = {}
    for f in frames:
        orig[f] = dict(
            pl=Vector(_ev(plate, 'location', 3, f)), ps=_ev(plate, 'scale', 3, f), pa=_ev(plate, 'color', 4, f),
            tl=Vector(_ev(lettering, 'location', 3, f)), ts=_ev(lettering, 'scale', 3, f), ta=_ev(lettering, 'color', 4, f),
            ll=Vector(_ev(leader, 'location', 3, f)), lq=_ev(leader, 'rotation_quaternion', 4, f),
            ls=_ev(leader, 'scale', 3, f), la=_ev(leader, 'color', 4, f))
    full = orig[P]                                    # the tag fully shown (old fade done by P in both tags)
    from mathutils import Quaternion
    alpha = (full['pa'][3], full['ta'][3], full['la'][3])

    def leader_end(o):
        q = Quaternion(o['lq']).normalized()
        return o['ll'] + q @ Vector((0, 0, o['ls'][2]))

    # camera-up per frame (the camera moves), scaled to px at the plate depth, so every hop is pure screen-up
    hop1 = 0.5 * (hops[0] // 2) * (hops[0] - hops[0] // 2)          # first-hop peak in units of g (=10 for 9 frames)
    heights_px = [h * hop_px / hop1 for h in KIT.bounce_heights(1.0, hops)] if bounce else [0.0]
    eps = 1e-3
    upv, ppus = {}, {}
    for f in range(P, end + 1):
        scene.frame_set(f)
        u = (cam.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        ppu = (_px(scene, cam, orig[f]['pl']) - _px(scene, cam, orig[f]['pl'] + u * eps)).length / eps
        upv[f] = u * (heights_px[f - P] / ppu); ppus[f] = ppu
    scene.frame_set(P)
    px_per_unit = ppus[P]
    g = hop_px / hop1 / px_per_unit if bounce else 0.0
    up = (cam.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    prof = KIT.grow_profile(apex_i, apex_i, dot)

    for f in frames[:-1]:
        o = orig[f]
        if f < S0:                                   # not yet visible (was the dark fade-in rectangle)
            _key(plate, 'scale', f, [HIDDEN] * 3); _key(lettering, 'scale', f, [HIDDEN] * 3); _key(leader, 'scale', f, [HIDDEN] * 3)
            for ob, c in ((plate, o['pa']), (lettering, o['ta']), (leader, o['la'])):
                _key(ob, 'color', f, list(c[:3]) + [0.0])
            continue
        k = prof[f - S0] if f <= P else 1.0
        off = upv[f] if f >= P else Vector((0, 0, 0))
        pc = o['pl'] + off
        _key(plate, 'location', f, list(pc))
        _key(plate, 'scale', f, [full['ps'][i] * k for i in range(3)])
        _key(lettering, 'location', f, list(pc + (o['tl'] - o['pl']) * k))
        _key(lettering, 'scale', f, [full['ts'][i] * k for i in range(3)])
        for ob, c, a in ((plate, full['pa'], alpha[0]), (lettering, full['ta'], alpha[1]), (leader, full['la'], alpha[2])):
            _key(ob, 'color', f, list(c[:3]) + [a])
        # leader: arrow end fixed (baked), tag end = attach point on the grown, hopping plate
        a_end = o['ll']
        d_full = leader_end(full if f < P else o) - (full['pl'] if f < P else o['pl'])
        tip = pc + d_full * k
        dir_o = Quaternion(o['lq']).normalized() @ Vector((0, 0, 1))
        if o['ls'][2] < 1e-6:                        # leader hidden in the old curves at this frame: use full direction
            dir_o = Quaternion(full['lq']).normalized() @ Vector((0, 0, 1)); q0 = Quaternion(full['lq']).normalized()
        else:
            q0 = Quaternion(o['lq']).normalized()
        dvec = tip - a_end
        q = dir_o.rotation_difference(dvec.normalized()) @ q0
        if q.dot(q0) < 0: q.negate()
        _key(leader, 'location', f, list(a_end))
        _key(leader, 'rotation_quaternion', f, list(q))
        _key(leader, 'scale', f, [full['ls'][0], full['ls'][1], dvec.length])

    # guard key: hold the original value at end+1 on every channel we wrote
    G = end + 1
    o = orig[G]
    _key(plate, 'location', G, list(o['pl'])); _key(plate, 'scale', G, o['ps']); _key(plate, 'color', G, o['pa'])
    _key(lettering, 'location', G, list(o['tl'])); _key(lettering, 'scale', G, o['ts']); _key(lettering, 'color', G, o['ta'])
    _key(leader, 'location', G, list(o['ll'])); _key(leader, 'rotation_quaternion', G, o['lq'])
    _key(leader, 'scale', G, o['ls']); _key(leader, 'color', G, o['la'])
    for ob in (plate, lettering, leader):
        for fc in ob.animation_data.action.fcurves:
            fc.update()
    return dict(P=P, dot_frame=S0, first_visible_old=first_visible, apex_i=apex_i, dot=dot, hops=list(hops),
                contacts=contacts, hop_px=hop_px, g_world=g, px_per_world_unit=px_per_unit, up=list(up),
                alpha_full=list(alpha), guard_frame=G, bounce=bounce)
