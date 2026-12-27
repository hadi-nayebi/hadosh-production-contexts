"""U3-DUMP-EXTRAS-2 Blender side: read-only geometry / rotation / sequencer dump of the Unit 3 v6 scene.

Runs inside the ONE Ravi-admitted U3-DUMP session (run_u3_dump.sh step 3b); never saves, never renders.
It is the in-Blender counterpart of the pure-Python SDNA extraction (sdna_u3.py): compare_extras2.py
asserts the two agree (rotation values/modes, base mesh bbox, strip set, scene flags), so neither reader is
trusted alone. Adds what only Blender can know: the EVALUATED mesh bbox (modifiers applied, depsgraph at
frame_start; Blender API Depsgraph / Object.evaluated_get / to_mesh) and whether anything animates
modifier or mesh-data settings (then a single-frame bbox would not hold for the whole unit). Evaluated at
the loaded frame (scene.frame_current, recorded); never frame_set (it would rewrite animated originals).

Run (inside Blender): blender -b v6.blend --factory-startup -t 1 --python-exit-code 1 -P dump_u3_geometry.py -- OUT.json
Core functions take duck-typed objects so they are proven in plain Python with fakes (test_dump_extras2.py).
"""
import json
import os
import sys

VOL_PREFIX = 'sequence_editor.sequences_all["'
VOL_SUFFIX = '"].volume'


def bbox(coords):
    coords = [tuple(c) for c in coords]
    if not coords:
        return None
    lo = [min(c[k] for c in coords) for k in range(3)]
    hi = [max(c[k] for c in coords) for k in range(3)]
    return dict(bbox_min=lo, bbox_max=hi, dims=[hi[k] - lo[k] for k in range(3)])


def surface_record(mesh):
    """Second reader of the tray triangles: base vertex positions in index order + polygon corner lists.
    compare_extras2 fan-triangulates the polygons and requires exact agreement with sdna_u3.surface()."""
    verts = [list(v.co) for v in mesh.vertices]
    polys = [list(p.vertices) for p in mesh.polygons]
    if not verts or not polys:
        raise RuntimeError('surface mesh %r has no vertices/polygons' % getattr(mesh, 'name', '?'))
    return dict(verts=verts, polys=polys)


def rotation_record(ob):
    return dict(rotmode=ob.rotation_mode,
                rot=list(ob.rotation_euler), drot=list(ob.delta_rotation_euler),
                quat=list(ob.rotation_quaternion), dquat=list(ob.delta_rotation_quaternion),
                rot_axis_angle=list(ob.rotation_axis_angle),
                parentinv=[list(r) for r in ob.matrix_parent_inverse])


def animated_geometry_paths(fcurve_paths):
    """F-curve data paths that change geometry over time (modifier settings, shape keys, mesh data)."""
    return sorted(p for p in fcurve_paths if p.startswith('modifiers[') or p.startswith('data.')
                  or p.startswith('key_blocks['))


def shape_key_record(mesh):
    """Mesh shape keys as {key, reference, blocks[{name, curval}], animated[key_blocks paths]}, or None
    when the mesh has none (declared absence) — the in-Blender twin of sdna_u3.shape_keys(). A
    non-reference keyblock with curval != 0 deforms the evaluated mesh with no modifier and no action
    (v6 turning dictionary leaves, Curl 09 curval 1), and shape-key animation lives on the Key
    datablock's animation_data, which collect() never read before (KIT-EXTRAS2-SHAPEKEYS)."""
    sk = getattr(mesh, 'shape_keys', None)
    if sk is None:
        return None
    blocks = [dict(name=kb.name, curval=kb.value) for kb in sk.key_blocks]
    if not blocks:
        raise RuntimeError('shape keys %r on mesh %r have no keyblocks' % (sk.name, mesh.name))
    paths = []
    ad = getattr(sk, 'animation_data', None)
    if ad is not None:
        if getattr(ad, 'action', None) is not None:
            paths += [fc.data_path for fc in ad.action.fcurves]
        paths += [fc.data_path for fc in getattr(ad, 'drivers', [])]
    return dict(key=sk.name, reference=sk.reference_key.name, blocks=blocks,
                animated=sorted({p for p in paths if p.startswith('key_blocks[')}))


def strip_records(strips, fcurves):
    """strips: iterable of sequencer strips; fcurves: iterable of (data_path, [(frame, value)]) of the
    SCENE action. Absence is declared: volume_keys [] + volume_animated False."""
    keys = {}
    for path, pts in fcurves:
        if path.startswith(VOL_PREFIX) and path.endswith(VOL_SUFFIX):
            keys[path[len(VOL_PREFIX):-len(VOL_SUFFIX)]] = [list(p) for p in pts]
    out = []
    for s in strips:
        out.append(dict(name=s.name, type=s.type, channel=s.channel,
                        final_start=s.frame_final_start, final_end=s.frame_final_end,
                        volume=getattr(s, 'volume', None),
                        volume_keys=keys.get(s.name, []), volume_animated=s.name in keys))
    orphan = sorted(set(keys) - {r['name'] for r in out})
    if orphan:
        raise RuntimeError('volume F-curves for strips not in the sequencer: %r' % orphan)
    out.sort(key=lambda r: (r['channel'], r['final_start'], r['name']))
    return out


def scene_record(sc, n_sounds):
    eng = sc.render.engine
    return dict(engine=eng, use_nodes=bool(sc.use_nodes), frame_start=sc.frame_start,
                frame_current=getattr(sc, 'frame_current', None),
                frame_end=sc.frame_end, fps=sc.render.fps,
                cycles_written=eng == 'CYCLES', compositor_written=bool(sc.use_nodes),
                sequencer_present=sc.sequence_editor is not None, sound_datablocks=n_sounds)


def collect(bpy, surface_names=()):
    sc = bpy.context.scene
    # No frame_set: stored values are read at the loaded (saved) frame, the same state the SDNA holds and
    # dump_build.py reads; frame_set would flush animated values onto the originals first.
    dg = bpy.context.evaluated_depsgraph_get()
    objs, meshes = {}, {}
    for ob in bpy.data.objects:
        rec = rotation_record(ob)
        paths = []
        ad = getattr(ob, 'animation_data', None)
        if ad and ad.action:
            paths += [fc.data_path for fc in ad.action.fcurves]
        dad = getattr(getattr(ob, 'data', None), 'animation_data', None)
        if dad and dad.action:
            paths += ['data.' + fc.data_path for fc in dad.action.fcurves]
        rec['modifiers'] = [[m.name, m.type] for m in ob.modifiers]
        rec['animated_geometry'] = animated_geometry_paths(paths)
        objs[ob.name] = rec
        if ob.type == 'MESH':
            base = bbox(v.co for v in ob.data.vertices)
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            try:
                evb = bbox(v.co for v in me.vertices)
            finally:
                ev.to_mesh_clear()
            meshes[ob.name] = dict(mesh=ob.data.name, totvert=len(ob.data.vertices), base=base, evaluated=evb,
                                   shape_keys=shape_key_record(ob.data))
    fcs = []
    if sc.animation_data and sc.animation_data.action:
        fcs = [(fc.data_path, [tuple(k.co) for k in fc.keyframe_points]) for fc in sc.animation_data.action.fcurves]
    seq = sc.sequence_editor
    strips = strip_records(seq.sequences_all if seq else [], fcs)
    surfaces = {}
    for n in surface_names:
        ob = bpy.data.objects.get(n)
        if ob is None or ob.type != 'MESH':
            raise RuntimeError('surface object %r missing or not a mesh' % n)
        surfaces[n] = surface_record(ob.data)
    return dict(objects=objs, meshes=meshes, surfaces=surfaces, sequencer=dict(strips=strips),
                scene=scene_record(sc, len(bpy.data.sounds)))


def main():
    import bpy
    args = sys.argv[sys.argv.index('--') + 1:]
    out = args[0]
    surf = args[args.index('--surface') + 1:] if '--surface' in args else []
    before = bpy.data.is_dirty
    res = collect(bpy, surf)
    res['source'] = bpy.data.filepath
    tmp = out + '.part'
    with open(tmp, 'w') as fh:
        json.dump(res, fh)
    os.replace(tmp, out)
    print('GEOM OK objects=%d meshes=%d strips=%d dirty_before=%s' % (
        len(res['objects']), len(res['meshes']), len(res['sequencer']['strips']), before))


if __name__ == '__main__':
    main()
