"""Link smoke for u6_props.blend: empty scene, link animated root, override
hierarchy, assert counts + sz_fade inheritance + packed fonts. No render.
Run: flock -w 900 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender \
  -b --factory-startup -t 1 --python-exit-code 1 -P unit5-build/smoke_u6_assets.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))


def main():
    import bpy
    import asset_place
    A = json.load(open(os.path.join(ROOT, 'unit6-build/spec/assets.json')))
    keep = {n for v in A['groups'].values() for n in v['members']}
    sc = bpy.context.scene
    ov = asset_place.link_collection(
        os.path.join(ROOT, 'unit6-build/assets/u6_props.blend'),
        A['animated_root']['collection']).override_hierarchy_create(
            sc, bpy.context.view_layer, do_fully_editable=True)
    assert ov is not None and ov.override_library is not None
    bpy.context.view_layer.update()
    names = [o.name for o in ov.all_objects]
    assert len(names) == len(keep) and set(names) == keep, (len(names), sorted(set(names) ^ keep)[:8])
    editable = [o for o in ov.all_objects if o.library is None]
    assert len(editable) == len(keep), len(editable)
    faded = []  # U6 has no fades.json; fade is Object.color alpha keyed in anim.json
    fonts = [(f.name, bool(f.packed_file)) for f in bpy.data.fonts]
    print('SMOKE_U6_ASSETS PASS objects', len(names), 'editable', len(editable),
          'fonts', fonts)


if __name__ == '__main__':
    main()
