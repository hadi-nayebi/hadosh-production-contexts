"""U3-PHOTO-REEXPOSE (G2, SCREENSHOT-TRACE.md): re-expose the B033 photo print
from the GEN build instead of the packed old-renderer frame (cam1385 plate,
old boat positions, fast compositor).

Run INSIDE Blender on the GEN blend that contains the shutter frame evaluated
(C5 chunk blend once built; a chunk-scoped blend whose anim does not reach the
capture frame refuses by name below):

  flock -w 1200 render-slot/blender.lock timeout 1200 \
    ~/workspace/tools/blender-4.3.2/blender -b <GEN.blend> --factory-startup -t 2 \
    --python-exit-code 1 -P unit3-build/photo_reexpose.py -- \
    --out-dir work/u3-photo-reexpose [--capture-frame N  (must equal the derived frame)]

Never saves the blend. Writes B033-exposure-final.png (1280x720, kit Cycles
preset), B033-exposure-draft.png (512x288, samples 1, draft policy) and
manifest.json binding blend SHA + capture frame + camera + evaluated map-pin
world positions + image SHAs. check_photo_reexpose.py judges the manifest
against the GEN dump in plain Python.

Capture frame (U3-PHOTO-REEXPOSE-2, REV-U3-PHOTO-REEXPOSE M1): derived, never
a constant. check_photo_reexpose.derive_capture_frame reads the v6 dump's
shutter-blade motion (blades = children of Flash in the v6 parent graph, quad
= Blender-evaluated mesh bbox, camera + matrices from the evaluated dump) and
returns the last frame before the blades enter the view = the instant the
shutter fires (v6: 2966; the old peak-4 = 2972 is ~61% covered). This script
imports that one function (single source of truth); --capture-frame, if
given, must equal it or the run refuses.

Rig hiding (M1 + M2): the whole camera rig is collected structurally,
roots Flash / B033 / B033 | Photograph plus children_recursive (never a name
list). GEN absence is keyed CONSTANT hide_render (spec/u3-hide-render.json,
kit.asset_place.add_presence), so for each rig object, IN MEMORY ONLY, the
action is replaced by a private copy whose hide_render fcurves are muted
(a shared action is never muted for a non-rig user), hide_render drivers are
muted, NLA strips keying hide_render refuse by name; then hide_render=True,
then a final frame_set(capture) and the EVALUATED hide_render of every rig
member is asserted and recorded in the manifest (rig_visibility). Nothing is
saved. B033 | Photograph is a WORLD object (parent=None); only the
viewfinder (B033) and Flash are camera-parented -- asserted, not assumed.
"""
import argparse, hashlib, json, math, os, sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import render_preset  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_photo_reexpose as cpr  # noqa: E402  (derivation + rig roots: one source)

PRINT_ROOT = 'B033 | Photograph'
REF_PREFIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dump-gen', 'v6')


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def hide_rig(scene, frame, roots=None):
    """M1+M2: collect the camera rig structurally, mute its keyed hide_render
    in memory (private action copy), hide it, final frame_set(frame), and
    return (rig dict, rig_visibility, muted, depsgraph). Refuses by name if any
    rig member still evaluates render-visible. Never saves."""
    roots = roots or cpr.RIG_ROOTS
    # Rig, structurally: roots + every descendant (children_recursive).
    rig = {}
    for root_name in roots:
        root = bpy.data.objects.get(root_name)
        if root is None:
            raise SystemExit('REFUSE: rig root %r not in scene' % root_name)
        for ob in [root] + list(root.children_recursive):
            rig[ob.name] = ob
    extra = [ob for ob in bpy.data.objects if ob.get('photo_surface') and ob.name not in rig]
    if extra:
        raise SystemExit('REFUSE: photo_surface objects outside the rig %r; rig shape unexpected'
                         % sorted(o.name for o in extra))

    # M2: keyed CONSTANT hide_render would overwrite a manual hide on re-evaluation.
    muted = []
    for name, ob in sorted(rig.items()):
        ad = ob.animation_data
        if ad is None:
            continue
        for track in ad.nla_tracks:
            for strip in track.strips:
                if strip.action and any(fc.data_path == 'hide_render' for fc in strip.action.fcurves):
                    raise SystemExit('REFUSE: %r keys hide_render in NLA strip %r; not handled'
                                     % (name, strip.name))
        if ad.action and any(fc.data_path == 'hide_render' for fc in ad.action.fcurves):
            ad.action = ad.action.copy()   # private, in memory: never mutes a shared user
            for fc in ad.action.fcurves:
                if fc.data_path == 'hide_render':
                    fc.mute = True
                    muted.append(name)
        for drv in ad.drivers:
            if drv.data_path == 'hide_render':
                drv.mute = True
                muted.append(name + ' (driver)')
    for ob in rig.values():
        ob.hide_render = True

    # Final frame jump: what render will evaluate.
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    rig_visibility = {}
    visible = []
    for name, ob in sorted(rig.items()):
        hr = bool(ob.evaluated_get(dg).hide_render)
        rig_visibility[name] = {'hide_render_eval': hr, 'type': ob.type,
                                'parent': ob.parent.name if ob.parent else None}
        if not hr:
            visible.append(name)
    if visible:
        raise SystemExit('REFUSE: rig objects still render-visible after final frame_set: %r' % visible)
    return rig, rig_visibility, muted, dg


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--capture-frame', type=int, default=None)
    a = ap.parse_args(argv)
    derived, table = cpr.derive_capture_frame(REF_PREFIX)
    if a.capture_frame is None:
        a.capture_frame = derived
    elif a.capture_frame != derived:
        raise SystemExit('REFUSE: --capture-frame %d != %d derived from the shutter-blade motion %r'
                         % (a.capture_frame, derived, table))
    scene = bpy.context.scene
    blend = bpy.data.filepath
    if not blend or not os.path.exists(blend):
        raise SystemExit('REFUSE: no saved GEN blend loaded (filepath %r)' % blend)
    if not (scene.frame_start <= a.capture_frame <= scene.frame_end):
        raise SystemExit('REFUSE: capture frame %d outside scene range %d-%d'
                         % (a.capture_frame, scene.frame_start, scene.frame_end))
    cam = scene.camera
    if cam is None or cam.data is None:
        raise SystemExit('REFUSE: scene has no camera')
    photo = bpy.data.objects.get(PRINT_ROOT)
    if photo is None:
        raise SystemExit('REFUSE: %r not in scene' % PRINT_ROOT)
    if photo.parent is not None:
        raise SystemExit('REFUSE: %r parented to %r; print must be a world object'
                         % (PRINT_ROOT, photo.parent.name))
    parents = {}
    for name in ('B033', 'Flash'):
        ob = bpy.data.objects.get(name)
        parents[name] = ob.parent.name if ob is not None and ob.parent else None

    scene.frame_set(a.capture_frame)
    dg = bpy.context.evaluated_depsgraph_get()

    def evaluated(ob):
        return ob.evaluated_get(dg)

    pins = {}
    for ob in bpy.data.objects:
        if ob.name.startswith('Map pin | '):
            ev = evaluated(ob)
            if ev.hide_render:
                raise SystemExit('REFUSE: %r hide_render at frame %d; wrong chunk blend?'
                                 % (ob.name, a.capture_frame))
            loc = [float(v) for v in ev.matrix_world.translation]
            if not all(math.isfinite(v) for v in loc):
                raise SystemExit('REFUSE: %r non-finite world loc %r' % (ob.name, loc))
            pins[ob.name] = loc
    if not pins:
        raise SystemExit('REFUSE: no Map pin objects in scene')

    if cam.data.sensor_fit == 'VERTICAL':
        raise SystemExit('REFUSE: camera sensor_fit VERTICAL; the check projects horizontal fit')

    rig, rig_visibility, muted, dg = hide_rig(scene, a.capture_frame)
    for name in pins:
        if bpy.data.objects[name].evaluated_get(dg).hide_render:
            raise SystemExit('REFUSE: %r became hidden after the rig hide' % name)
    cam_matrix = [[float(v) for v in row] for row in cam.evaluated_get(dg).matrix_world]
    for name in pins:   # re-read after the final jump: bind to what render evaluates
        pins[name] = [float(v) for v in bpy.data.objects[name].evaluated_get(dg).matrix_world.translation]

    os.makedirs(a.out_dir, exist_ok=True)
    rows = render_preset.apply(scene)
    bad = [r for r in rows if not r[1]]
    if bad:
        raise SystemExit('REFUSE: render preset not applied: %r' % (bad,))
    images = {}
    for tag, percent, samples in (('final', 100, render_preset.PRESET['samples']),
                                  ('draft', 40, 1)):
        scene.render.resolution_percentage = percent
        scene.cycles.samples = samples
        path = os.path.join(a.out_dir, 'B033-exposure-%s.png' % tag)
        scene.render.filepath = path
        scene.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        if not os.path.exists(path):
            raise SystemExit('REFUSE: render wrote no file %s' % path)
        images[tag] = {'path': os.path.basename(path), 'sha256': sha256_file(path),
                       'resolution': [scene.render.resolution_x * percent // 100,
                                      scene.render.resolution_y * percent // 100],
                       'samples': samples}
    manifest = {
        'job': 'U3-PHOTO-REEXPOSE-2',
        'blend': blend, 'blend_sha256': sha256_file(blend),
        'capture_frame': a.capture_frame,
        'capture_derivation': {'rule': 'last frame before the shutter blades (children of Flash) '
                                       'enter the view = shutter firing instant; from v6 dump motion',
                               'blade_coverage': table},
        'camera': cam.name, 'camera_matrix_world': cam_matrix,
        'lens_mm': float(cam.data.lens), 'sensor_width_mm': float(cam.data.sensor_width),
        'sensor_height_mm': float(cam.data.sensor_height),
        'sensor_fit': cam.data.sensor_fit,
        'photograph_parent': None, 'camera_child_parents': parents,
        'rig_roots': list(cpr.RIG_ROOTS), 'rig': sorted(rig),
        'rig_visibility': rig_visibility, 'hide_render_keys_muted': muted,
        'pins_world': pins, 'images': images,
        'engine': scene.render.engine,
    }
    mpath = os.path.join(a.out_dir, 'manifest.json')
    with open(mpath, 'w') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    print('PHOTO-REEXPOSE OK frame', a.capture_frame, 'pins', len(pins),
          'final', images['final']['sha256'][:12], 'draft', images['draft']['sha256'][:12])


if __name__ == '__main__':
    main()
