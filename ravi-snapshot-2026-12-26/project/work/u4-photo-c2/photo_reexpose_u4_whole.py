"""U4-PHOTO-C2: re-expose the B040 photograph (drawn f708-791, 1962 basis) from the
whole-unit Unit 4 GEN blend, with the LANGUAGE MODELS sign visible. Prepared
(no Blender run yet) from work/u5-photo-reexpose/photo_reexpose_u4.py; the U5
exposure is bound to the old C1 blend sha and is stale for any rebuild.

Same method as the reviewed Unit 3 re-exposure (unit3-build/photo_reexpose.py,
U3-PHOTO-REEXPOSE-2 right way): the capture frame is DERIVED, never a constant --
check_photo_reexpose.derive_capture_frame on the shutter-blade motion (children of
Flash) of the Blender-evaluated dump OF THIS VERY BLEND (--dump-prefix, whose sha256_before must equal the loaded blend's sha, else refuse); the camera rig
(Flash / B040 / B040 | Photograph + children_recursive) is hidden in memory via the
Unit 3 hide_rig; the blend is never saved.

Sign proof (F12): at the capture frame 'B007 | LANGUAGE MODELS' must evaluate
render-visible, its bbox must project inside the frame, and camera rays to a grid of
points on the sign's front face must reach the sign (ray_cast hits the sign or one of
its children) for at least MIN_UNOCCLUDED of the samples; otherwise refuse by name.

Run (under blender.lock only; never saves; whole-unit blend + its dump):
  flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender \
    -b <WHOLE-UNIT-GEN.blend> --factory-startup -t 2 --python-exit-code 1 \
    -P work/u4-photo-c2/photo_reexpose_u4_whole.py -- \
    --dump-prefix <whole-unit dump prefix> --out-dir work/u4-photo-reexpose
"""
import argparse, hashlib, json, math, os, sys

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import render_preset  # noqa: E402
import check_photo_reexpose as cpr  # noqa: E402
cpr.RIG_ROOTS = ('Flash', 'B040', 'B040 | Photograph')
import photo_reexpose as u3  # noqa: E402  (hide_rig: one source)

GRAPH = os.path.join(ROOT, 'unit4-build', 'dump', 'dump-v3.json')
GEOM = os.path.join(ROOT, 'unit4-build', 'dump', 'geom-v3.json')
SIGN = 'B007 | LANGUAGE MODELS'
MIN_UNOCCLUDED = 0.5   # refuse only when most of the sign's letters are hidden; the still is also judged by eye


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def sign_proof(scene, dg, cam):
    sign = bpy.data.objects.get(SIGN)
    if sign is None:
        raise SystemExit('REFUSE: %r not in scene' % SIGN)
    fam = [sign] + list(sign.children_recursive)
    meshes = [o for o in fam if o.type in ('MESH', 'FONT', 'CURVE') and not o.evaluated_get(dg).hide_render]
    if not meshes:
        raise SystemExit('REFUSE: %r has no render-visible geometry at the capture frame' % SIGN)
    pts = []
    for o in meshes:
        ev = o.evaluated_get(dg)
        pts += [ev.matrix_world @ Vector(c) for c in ev.bound_box]
    ndc = [world_to_camera_view(scene, cam, p) for p in pts]
    inside = [0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0 for v in ndc]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    camloc = cam.evaluated_get(dg).matrix_world.translation
    names = {o.name for o in fam}
    # Rays to the sign's own evaluated vertices (letters), not to bbox points: a text
    # sign's bbox is mostly gaps between letters, so bbox sampling hits the wall behind
    # (first run 17:3x: 21/45 bbox rays, i.e. the letters' share of the box, not occlusion).
    verts = []
    for o in meshes:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        vs = [mw @ v.co for v in me.vertices]
        ev.to_mesh_clear()
        step = max(1, len(vs) // 300)
        verts += vs[::step]
    if not verts:
        raise SystemExit('REFUSE: %r has no evaluated vertices' % SIGN)
    hits = total = 0
    if True:
        for p in verts:
                d = p - camloc
                d = d * 0.999   # stop just short of the vertex: hit = something in front of it
                ok, loc, nrm, idx, ob, mat = scene.ray_cast(dg, camloc, d.normalized(), distance=d.length)
                total += 1
                if (not ok) or (ob is not None and (ob.original.name if ob.original else ob.name) in names):
                    hits += 1
    frac = hits / total
    sx = [v.x for v in ndc]; sy = [v.y for v in ndc]
    rec = {'object': SIGN, 'visible_members': sorted(o.name for o in meshes),
           'bbox_corners_in_frame': '%d/%d' % (sum(inside), len(inside)),
           'screen_box_ndc': [min(sx), min(sy), max(sx), max(sy)],
           'sign_vertices_unoccluded': '%d/%d' % (hits, total), 'unoccluded_fraction': frac}
    if sum(inside) < len(inside) // 2:
        raise SystemExit('REFUSE: sign not in frame at capture: %r' % rec)
    if frac < MIN_UNOCCLUDED:
        raise SystemExit('REFUSE: sign occluded at capture (%.2f < %.2f): %r' % (frac, MIN_UNOCCLUDED, rec))
    return rec


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--dump-prefix', required=True, help='evaluated dump prefix of THIS blend')
    ap.add_argument('--spec', default='unit4-build/spec/photo.json')
    a = ap.parse_args(argv)
    blend = bpy.data.filepath
    bsha = sha(blend)
    dump = os.path.join(ROOT, a.dump_prefix)
    dsha = json.load(open(dump + '.json'))['sha256_before']
    if bsha != dsha:
        raise SystemExit('REFUSE: loaded blend sha %s != dump sha %s (dump is of another build)' % (bsha[:12], dsha[:12]))
    frame, table = cpr.derive_capture_frame(dump, GRAPH, GEOM)
    spec = json.load(open(os.path.join(ROOT, a.spec)))
    if frame != spec['capture_frame']:
        raise SystemExit('REFUSE: derived capture %d != spec capture_frame %d' % (frame, spec['capture_frame']))
    scene = bpy.context.scene
    if not (scene.frame_start <= frame <= scene.frame_end):
        raise SystemExit('REFUSE: capture %d outside %d-%d' % (frame, scene.frame_start, scene.frame_end))
    cam = scene.camera
    rig, rig_vis, muted, dg = u3.hide_rig(scene, frame, roots=cpr.RIG_ROOTS)
    sp = sign_proof(scene, dg, cam)
    cam_m = [[float(v) for v in r] for r in cam.evaluated_get(dg).matrix_world]
    os.makedirs(a.out_dir, exist_ok=True)
    rows = render_preset.apply(scene)
    bad = [r for r in rows if not r[1]]
    if bad:
        raise SystemExit('REFUSE: render preset not applied: %r' % (bad,))
    images = {}
    for tag, pct, smp in (('final', 100, render_preset.PRESET['samples']), ('draft', 40, 1)):
        scene.render.resolution_percentage = pct
        scene.cycles.samples = smp
        p = os.path.join(os.path.abspath(a.out_dir), 'B040-exposure-%s.png' % tag)
        scene.render.filepath = p
        scene.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        if not os.path.exists(p):
            raise SystemExit('REFUSE: no file %s' % p)
        images[tag] = {'path': os.path.basename(p), 'sha256': sha(p), 'samples': smp,
                       'resolution': [scene.render.resolution_x * pct // 100, scene.render.resolution_y * pct // 100]}
    man = {'job': 'U4-PHOTO-C2', 'print': 'B040 photograph (Unit 4 C2)', 'blend': blend, 'blend_sha256': bsha,
           'capture_frame': frame, 'capture_frame_retimed_1950': frame - 9 if frame > 128 else frame,
           'capture_derivation': {'rule': 'last frame before shutter blades (children of Flash) enter the view; '
                                          'derive_capture_frame on the evaluated dump of this blend',
                                  'dump': dump, 'graph': GRAPH, 'blade_coverage': table},
           'camera': cam.name, 'camera_matrix_world': cam_m, 'rig_roots': list(cpr.RIG_ROOTS), 'rig': sorted(rig),
           'rig_visibility': rig_vis, 'hide_render_keys_muted': muted, 'sign_proof': sp, 'images': images,
           'engine': scene.render.engine}
    with open(os.path.join(a.out_dir, 'manifest.json'), 'w') as f:
        json.dump(man, f, indent=1, sort_keys=True)
    print('U4-PHOTO-C2 REEXPOSE OK frame', frame, 'sign', sp['sign_vertices_unoccluded'], sp['bbox_corners_in_frame'],
          'final', images['final']['sha256'][:12], 'draft', images['draft']['sha256'][:12])


if __name__ == '__main__':
    main()
