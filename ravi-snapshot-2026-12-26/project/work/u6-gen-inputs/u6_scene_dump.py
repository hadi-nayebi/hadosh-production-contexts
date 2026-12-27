"""U6-GEN-INPUTS: read-only key-level scene dump of the Unit 6 reference (no save, no render, no frame_set).
Run (under render-slot/blender.lock):
  blender -b unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend --factory-startup -t 1 \
     --python-exit-code 1 -P work/u6-gen-inputs/u6_scene_dump.py -- work/u6-gen-inputs/scene-keys.json
Why not inv_method/dump_build.py: measured 18:53 UTC Dec 26 it times out (>180 s) because it
evaluates every F-curve on every frame: this scene holds 11,267 objects, 49,105 F-curves,
8,117,004 keys (u6count probe: 2.5 ms per F-curve x 2346 frames). Here keys are read with
foreach_get; values/spans come from the keys themselves (exact for CONSTANT/LINEAR, key-envelope
for BEZIER, flagged per curve).
"""
import bpy, sys, json, time
t0 = time.time()
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene

FULL = True
def fcinfo(fc):
    kp = fc.keyframe_points
    n = len(kp)
    co = [0.0] * (2 * n)
    if n:
        kp.foreach_get('co', co)
    xs = co[0::2]; ys = co[1::2]
    interp = sorted({k.interpolation for k in kp}) if n <= 64 else sorted({kp[0].interpolation, kp[n // 2].interpolation, kp[-1].interpolation})
    # change frames: first/last key where value differs from neighbour
    ch = [xs[i] for i in range(1, n) if abs(ys[i] - ys[i - 1]) > 1e-6]
    return dict(path=fc.data_path, idx=fc.array_index, nkeys=n,
                span=[xs[0], xs[-1]] if n else None,
                vmin=min(ys) if n else None, vmax=max(ys) if n else None,
                v_first=ys[0] if n else None, v_last=ys[-1] if n else None,
                first_change=(ch[0] - 1) if ch else None, last_change=ch[-1] if ch else None,
                interp=interp,
                full=([[round(x, 3) for x in xs], [float('%.4g' % y) for y in ys]] if FULL and (fc.data_path, fc.array_index) in (('color', 3), ('scale', 0), ('scale', 2)) else None), dense=(n > 0 and xs[-1] - xs[0] + 1 <= n * 1.01 and n > 20),
                # hide_render / scale curves: on-frames summary (keys where value says drawn)
                drawn_keys=([[xs[i], ys[i]] for i in range(n) if (i == 0 or abs(ys[i] - ys[i - 1]) > 1e-6)][:400]
                            if fc.data_path in ('hide_render', 'hide_viewport', 'scale') or fc.data_path.endswith('default_value') or 'color' in fc.data_path else None))

objs = []
for ob in bpy.data.objects:
    ad = ob.animation_data
    fcs = [fcinfo(fc) for fc in ad.action.fcurves] if ad and ad.action else []
    mats = []
    if getattr(ob.data, 'materials', None) is not None:
        mats = [m.name if m else None for m in ob.data.materials]
    objs.append(dict(
        name=ob.name, type=ob.type, data=ob.data.name if ob.data else None,
        colls=[c.name for c in ob.users_collection], parent=ob.parent.name if ob.parent else None,
        parent_type=ob.parent_type if ob.parent else None,
        hide_render=ob.hide_render, loc=list(ob.location), scale=list(ob.scale), rot=list(ob.rotation_euler),
        mats=mats, constraints=[[c.type, getattr(getattr(c, 'target', None), 'name', None)] for c in ob.constraints],
        modifiers=[m.type for m in ob.modifiers],
        drivers=[[d.data_path, d.driver.expression] for d in (ad.drivers if ad else [])],
        nla=bool(ad and ad.nla_tracks), action=(ad.action.name if ad and ad.action else None),
        body=(ob.data.body[:80] if ob.type == 'FONT' else None),
        fcurves=fcs))

mat_anim = []
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action:
        mat_anim.append(dict(name=m.name, users=m.users, fcurves=[fcinfo(fc) for fc in m.node_tree.animation_data.action.fcurves]))
    elif m.animation_data and m.animation_data.action:
        mat_anim.append(dict(name=m.name, users=m.users, fcurves=[fcinfo(fc) for fc in m.animation_data.action.fcurves]))

cam = sc.camera
res = dict(
    source=bpy.data.filepath, scene=sc.name, frames=[sc.frame_start, sc.frame_end], fps=sc.render.fps,
    resolution=[sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage],
    engine=sc.render.engine, view_transform=sc.view_settings.view_transform,
    camera=cam.name if cam else None,
    camera_lens=cam.data.lens if cam else None, camera_sensor=cam.data.sensor_width if cam else None,
    camera_markers=[[m.name, m.frame, m.camera.name if m.camera else None] for m in sc.timeline_markers],
    collections=[[c.name, len(c.objects), [ch.name for ch in c.children]] for c in bpy.data.collections],
    libraries=[l.filepath for l in bpy.data.libraries],
    fonts=[[f.name, f.filepath, bool(f.packed_file)] for f in bpy.data.fonts],
    images=[[i.name, i.filepath, bool(i.packed_file)] for i in bpy.data.images],
    sequencer=bool(sc.sequence_editor and len(sc.sequence_editor.sequences_all)),
    sounds=[s.name for s in bpy.data.sounds],
    world=sc.world.name if sc.world else None,
    world_anim=bool(sc.world and sc.world.animation_data),
    compositor=bool(sc.use_nodes),
    counts=dict(objects=len(bpy.data.objects), actions=len(bpy.data.actions), materials=len(bpy.data.materials),
                meshes=len(bpy.data.meshes), curves=len(bpy.data.curves), node_groups=len(bpy.data.node_groups)),
    materials_animated=mat_anim, objects=objs)
res['seconds'] = round(time.time() - t0, 1)
json.dump(res, open(out, 'w'))
print('U6 SCENE DUMP OK', len(objs), 'objects', res['seconds'], 's')
