"""Unit 5 R5 wire yacht in the Unit 9 language space.

The source library holds the four original 3D poly curves, each with the
linear Object Info color from Unit 5 at frame 2110. The stroke weight is
tuned for the small projection. No flattened geometry or texture is used.

Optional re-extraction with Blender 4.3.2:
    blender -b --factory-startup -P kit/yacht09.py -- /path/to/Picture-05-GEN.blend
"""
from pathlib import Path
import hashlib
import sys
import bpy
from mathutils import Vector

SRC = Path(__file__).resolve().parents[1] / 'sources' / 'Yacht05.blend'
MASTER = '7fcacf25950fef663d159832be0d0c0c3819caed7bfa069836a99e53307efb38'
PREFIX = 'Wire boat | yacht | '
PARTS = ('rim', 'line', 'gold', 'detail')
INK_WEIGHT = 1.52


def extract(src):
    if hashlib.sha256(src.read_bytes()).hexdigest() != MASTER:
        raise ValueError('Expected original Unit 5 R5 Blender master')
    bpy.ops.wm.open_mainfile(filepath=str(src.resolve()), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    scene.frame_set(2110)
    curves = set()
    for part in PARTS:
        obj = scene.objects[PREFIX + part]
        c = obj.data.copy()
        c.materials.clear()
        c.materials.append(None)   # overridden on each independent placement
        c.animation_data_clear()
        c['color_05'] = list(obj.color)
        c['source_sha256'] = MASTER
        c['source_object'] = obj.name
        c['original_bevel'] = c.bevel_depth
        c.bevel_depth *= INK_WEIGHT
        c.name = '05 • Yacht • ' + part
        curves.add(c)
        obj.data = c
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    points = []
    for part in PARTS:
        ob = scene.objects[PREFIX + part].evaluated_get(deps)
        mesh = ob.to_mesh()
        points.extend(tuple(v.co) for v in mesh.vertices)
        ob.to_mesh_clear()
    lo, hi = (Vector([fn(axis) for axis in zip(*points)]) for fn in (min, max))
    for c in curves:
        c['centre'] = (hi + lo) * .5
        c['width'] = hi.x - lo.x
    bpy.data.libraries.write(str(SRC), curves, fake_user=True, compress=True)


def _curves():
    parts = {c['source_object']: c for c in bpy.data.curves
             if c.library and c.get('source_sha256') == MASTER}
    if not parts:
        with bpy.data.libraries.load(str(SRC), link=True, relative=True) as (src, dst):
            dst.curves = [n for n in src.curves if n.startswith('05 • Yacht • ')]
        parts = {c['source_object']: c for c in dst.curves}
    if set(parts) != {PREFIX + p for p in PARTS}:
        raise ValueError('Incomplete yacht library')
    return [parts[PREFIX + p] for p in PARTS]


def yacht(name, collection, material):
    """Return an Empty with four linked children. Unit width, XY, +Y up.

    The passed material can use Object Info Color and Alpha. Fade the four
    children via color[3]. Keep the Empty centered on the moving world tip.
    """
    root = bpy.data.objects.new(name, None)
    collection.objects.link(root)
    root.empty_display_size = .12
    root['source'] = 'Unit 5 R5 • yacht • frame 2110'
    for part, c in zip(PARTS, _curves()):
        ob = bpy.data.objects.new(name + ' | ' + part, c)
        collection.objects.link(ob)
        ob.parent = root
        ob.color = (*c['color_05'][:3], 1.0)
        ob.location = -Vector(c['centre']) / c['width']
        ob.scale = (1 / c['width'],) * 3
        ob.material_slots[0].link = 'OBJECT'
        ob.material_slots[0].material = material
        ob.visible_shadow = False
    return root


if __name__ == '__main__':
    extract(Path(sys.argv[sys.argv.index('--') + 1]))
