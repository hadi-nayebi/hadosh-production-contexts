"""Build kit/workshop_set.blend: the workshop as ONE linked set, sign included.

Source: Unit 3 v2d RETIMED scene (the current workshop look; Units 1-4 share it).
Kept collections (environment + permanent props, rest pose at frame 2700):
  00 Camera & light, 01 Atelier, 02 Cherry workbench, 03 Brush jar,
  04 English dictionary, 05 Terminal & keyboard, 06 B007 idea (sign), 10 Ceramic tray.
Removed: every beat collection (03.01-03.04, 07 task words, 08 prompt card, hull/paper),
the B007 lamp + amber spill + CRT 'Google' text (beat props, gone by Unit 3),
and ALL animation. The LANGUAGE MODELS sign parent is restored to scale 1 at its
back-bench rest pose (in Units 2-3 scenes it sits at scale 0.0001 because the fast
backdrop plate carries it; in the set it must be real geometry, Hadi's rule:
the sign appears in Unit 1 and never disappears).

Run: blender -b unit3-ravi-v2/work/project/opening/Picture-03-Ravi-v2d-RETIMED.blend \
       -t 1 --python kit/build_workshop_set.py
Never edits the source file; writes kit/workshop_set.blend beside this script.
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = ['00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench',
        '03  •  Brush jar', '04  •  B001–02   /   English dictionary',
        '05  •  Terminal & keyboard', '06  •  B007   /   The idea',
        '10  •  B008   /   Ceramic tray']
REMOVE_OBJECTS = ['B007 | Lamp', 'B007 | Amber spill', 'B007 | Google']
REST_FRAME = 2700


def main():
    scene = bpy.context.scene
    scene.frame_set(REST_FRAME)
    keep_colls = []
    for name in KEEP:
        c = bpy.data.collections.get(name)
        assert c, 'missing collection %r' % name
        keep_colls.append(c)
    keep_objs = set()
    for c in keep_colls:
        keep_objs.update(c.objects)
    for name in REMOVE_OBJECTS:
        o = bpy.data.objects.get(name)
        if o:
            keep_objs.discard(o)
            for child in o.children_recursive:
                keep_objs.discard(child)
    # delete everything that is not set dressing
    for o in list(bpy.data.objects):
        if o not in keep_objs:
            bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        if c not in keep_colls:
            bpy.data.collections.remove(c)
    # rest pose is now static: clear all animation (objects, materials, world, camera)
    for coll in (bpy.data.objects, bpy.data.materials, bpy.data.curves,
                 bpy.data.cameras, bpy.data.lights, bpy.data.worlds):
        for o in coll:
            if o.animation_data:
                o.animation_data_clear()
            nt = getattr(o, 'node_tree', None)
            if nt and nt.animation_data:
                nt.animation_data_clear()
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    scene.timeline_markers.clear()
    # the sign, real geometry at rest scale on the back bench
    bench = bpy.data.objects['B007 | On the back bench']
    bench.scale = (1, 1, 1)
    bench.location = (0.0, 4.22, 0.552)
    bench.hide_render = False
    # wide workshop camera (Unit 1 opening framing) so the set renders as itself;
    # unit scenes add their own camera and never render through this one
    cam = bpy.data.objects['Camera | Wide → Tray']
    cam.location = (0, -11, 8.3)
    cam.rotation_euler = (Vector((0, 0, 1.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    # one master collection to link: Workshop set > the kept subcollections
    master = bpy.data.collections.new('Workshop set')
    scene.collection.children.link(master)
    for c in keep_colls:
        if c.name in scene.collection.children:
            scene.collection.children.unlink(c)
        master.children.link(c)
    scene.name = 'Workshop set'
    scene.frame_start = 1
    scene.frame_end = 30
    scene.render.use_sequencer = False
    # render preset (kit/render_preset values; inlined so the set file is self-describing)
    sys.path.insert(0, HERE)
    import render_preset
    render_preset.apply(scene, threads=1)
    scene['kit_workshop_set'] = 'Section Zero workshop, sign permanent; link collection "Workshop set"'
    scene['kit_source'] = os.path.basename(bpy.data.filepath) + ' frame %d' % REST_FRAME
    import asset_place
    fonts = asset_place.repoint_fonts_to_kit(
        [f for f in bpy.data.fonts if f.library is None],
        os.path.join(HERE, 'fonts'))
    print('fonts repointed to kit/fonts', fonts)
    try:
        bpy.ops.file.pack_all()
    except Exception as e:  # packed fonts may already be packed; never fail the build on it
        print('pack_all note:', e)
    out = os.path.join(HERE, 'workshop_set.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    sign = bpy.data.objects['B007 | LANGUAGE MODELS']
    print('WORKSHOP SET SAVED', out)
    print('objects', len(bpy.data.objects), 'collections', [c.name for c in bpy.data.collections])
    print('sign world scale', [round(v, 4) for v in sign.matrix_world.to_scale()],
          'sun', bpy.data.objects['Window wash'].data.energy)


if __name__ == '__main__':
    main()
