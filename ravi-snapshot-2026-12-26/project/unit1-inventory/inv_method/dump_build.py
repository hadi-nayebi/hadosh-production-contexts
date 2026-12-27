"""INV-U1: read-only build-method dump of a Unit 1 scene (no save, no render).
Run: blender -b SCENE.blend --factory-startup -t 1 --python-exit-code 1 -P dump_build.py -- OUT.json
Records, for every datablock that can appear or move on screen: type, data, materials/shader nodes,
images, fonts, library (linked vs local), collections, parent, constraints, modifiers, drivers,
NLA, shape keys, and every F-curve with key count, key span, interpolations, and change intervals.
"""
import bpy, sys, json
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
F0, F1 = sc.frame_start, sc.frame_end

def lib(idb):
    if idb is None: return None
    if getattr(idb, 'library', None): return 'linked:' + idb.library.filepath
    if getattr(idb, 'override_library', None): return 'override'
    return 'local'

def fc_info(fc):
    kp = fc.keyframe_points
    xs = [k.co.x for k in kp]
    interp = sorted({k.interpolation for k in kp})
    lo, hi = (int(min(xs)), int(max(xs))) if xs else (None, None)
    vals = [fc.evaluate(f) for f in range(F0, F1 + 1)]
    iv = []
    for i in range(1, len(vals)):
        if abs(vals[i] - vals[i - 1]) > 1e-6:
            f = F0 + i
            if iv and f - iv[-1][1] <= 1: iv[-1][1] = f
            else: iv.append([f - 1, f])
    # densest run of consecutive integer-frame keys (baked indicator)
    fr = sorted({round(x) for x in xs if abs(x - round(x)) < 1e-3})
    best = run = 1 if fr else 0
    for a, b in zip(fr, fr[1:]):
        run = run + 1 if b - a == 1 else 1; best = max(best, run)
    return dict(path=fc.data_path, idx=fc.array_index, nkeys=len(xs), span=[lo, hi], interp=interp,
                max_consec_frame_keys=best, mods=[m.type for m in fc.modifiers], intervals=iv,
                vmin=min(vals) if vals else None, vmax=max(vals) if vals else None,
                v_first=vals[0] if vals else None, v_last=vals[-1] if vals else None)

def anim(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad: return None
    r = {}
    if ad.action:
        r['action'] = ad.action.name; r['action_lib'] = lib(ad.action)
        r['fcurves'] = [fc_info(fc) for fc in ad.action.fcurves]
    if ad.drivers:
        r['drivers'] = [dict(path=d.data_path, idx=d.array_index, type=d.driver.type, expr=d.driver.expression,
                             vars=[[v.name, v.type, [t.id.name if t.id else None for t in v.targets]] for v in d.driver.variables])
                        for d in ad.drivers]
    if ad.nla_tracks:
        r['nla'] = [[t.name, [[s.name, s.action.name if s.action else None, s.frame_start, s.frame_end] for s in t.strips]] for t in ad.nla_tracks]
    return r or None

def nodes(nt, detail=False):
    if not nt: return None
    r = {'types': sorted({n.bl_idname for n in nt.nodes}), 'images': [], 'groups': [], 'anim': anim(nt)}
    if detail:
        # U4-DUMP-ACCEPT (additive): compositor wiring a checker must prove, not infer from types:
        # node counts, mute, Mix blend/Fac default+link state, RLayers scene/layer, links by socket INDEX
        # (Mix has two inputs both named 'Image'; names alone cannot prove Image 1 vs Image 2).
        def sock(s):
            dv = getattr(s, 'default_value', None)
            return [s.name, s.type, bool(s.is_linked),
                    dv if isinstance(dv, (int, float)) and not isinstance(dv, bool) else None]
        r['detail'] = {'nodes': [dict(name=n.name, type=n.bl_idname, mute=bool(n.mute),
                                      blend_type=getattr(n, 'blend_type', None),
                                      use_alpha=getattr(n, 'use_alpha', None),
                                      use_clamp=getattr(n, 'use_clamp', None),
                                      layer=getattr(n, 'layer', None),
                                      scene=(n.scene.name if getattr(n, 'scene', None) else None),
                                      inputs=[sock(s) for s in n.inputs],
                                      outputs=[[s.name, s.type] for s in n.outputs]) for n in nt.nodes],
                       'links': [[l.from_node.name, list(l.from_node.outputs).index(l.from_socket),
                                  l.to_node.name, list(l.to_node.inputs).index(l.to_socket)] for l in nt.links]}
    for n in nt.nodes:
        if n.bl_idname == 'ShaderNodeTexImage' and n.image:
            r['images'].append(n.image.name)
        if n.bl_idname == 'ShaderNodeGroup' and n.node_tree:
            r['groups'].append([n.node_tree.name, lib(n.node_tree)])
        if n.bl_idname == 'ShaderNodeAttribute':
            r.setdefault('attributes', []).append([n.attribute_type, n.attribute_name])
        if n.name.startswith('SZ fade |'):   # U2-FADES-EXPORT (additive): kit/fades node names, for check_fades C6
            r.setdefault('sz_fade_nodes', []).append([n.name, n.bl_idname, n.operation if n.bl_idname == 'ShaderNodeMath' else None,
                                                      n.inputs[1].default_value if n.bl_idname == 'ShaderNodeMath' else None])
    return r

def data_info(o):
    d = o.data
    if d is None:
        r = {'kind': 'EMPTY', 'empty_display': o.empty_display_type}
        if o.instance_type == 'COLLECTION' and o.instance_collection:
            r['instance_collection'] = [o.instance_collection.name, lib(o.instance_collection)]
        if o.empty_display_type == 'IMAGE' and o.data: r['image'] = o.data.name
        return r
    r = {'kind': o.type, 'name': d.name, 'lib': lib(d), 'users': d.users, 'anim': anim(d)}
    if o.type == 'MESH':
        r.update(verts=len(d.vertices), faces=len(d.polygons),
                 attrs=[a.name for a in d.attributes if not a.name.startswith('.')])
        sk = d.shape_keys
        if sk:
            r['shape_keys'] = dict(n=len(sk.key_blocks), names=[k.name for k in sk.key_blocks][:20], anim=anim(sk))
    elif o.type == 'FONT':
        r.update(body=d.body, font=d.font.name if d.font else None, font_path=d.font.filepath if d.font else None,
                 extrude=d.extrude, bevel_depth=d.bevel_depth, offset=d.offset, size=d.size, align_x=d.align_x)
    elif o.type == 'CURVE':
        r.update(splines=len(d.splines), dims=d.dimensions, bevel_depth=d.bevel_depth, bevel_object=d.bevel_object.name if d.bevel_object else None,
                 extrude=d.extrude, offset=d.offset, bevel_factor=[d.bevel_factor_start, d.bevel_factor_end],
                 taper=d.taper_object.name if d.taper_object else None)
    elif o.type == 'CAMERA':
        r.update(lens=d.lens, sensor=d.sensor_width, type=d.type, dof=d.dof.use_dof, clip=[d.clip_start, d.clip_end],
                 shift=[d.shift_x, d.shift_y])
    elif o.type == 'LIGHT':
        r.update(light_type=d.type, energy=d.energy, color=list(d.color), use_nodes=d.use_nodes,
                 shadow=getattr(d, 'use_shadow', None), size=getattr(d, 'shadow_soft_size', None))
    elif o.type == 'GPENCIL' or o.type == 'GREASEPENCIL':
        r.update(layers=len(getattr(d, 'layers', [])))
    return r

res = {'file': bpy.data.filepath, 'blender': bpy.app.version_string, 'frames': [F0, F1]}
res['scene'] = dict(name=sc.name, engine=sc.render.engine, res=[sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage],
    fps=sc.render.fps, view_transform=sc.view_settings.view_transform, look=sc.view_settings.look,
    exposure=sc.view_settings.exposure, gamma=sc.view_settings.gamma,
    camera=sc.camera.name if sc.camera else None, compositor=sc.use_nodes,
    motion_blur=sc.render.use_motion_blur, film_transparent=sc.render.film_transparent,
    custom_props={k: str(sc[k])[:200] for k in sc.keys() if not k.startswith('_')},
    world=sc.world.name if sc.world else None, anim=anim(sc),
    markers=[[m.name, m.frame, m.camera.name if m.camera else None] for m in sc.timeline_markers],
    handlers={k: [getattr(h, '__name__', str(h)) for h in getattr(bpy.app.handlers, k)] for k in ('frame_change_pre', 'frame_change_post', 'render_pre', 'render_post', 'load_post')})
res['scene']['view_layers'] = [[v.name, v.use] for v in sc.view_layers]   # U2-FADES-EXPORT (additive), check_fades C4
# U4-DUMP-ACCEPT (additive): post-processing switches + per-layer collection exclude/hide_render tree,
# so check_dump proves which layer's picture the compositor can show instead of trusting build code.
res['scene']['render_post'] = dict(use_compositing=sc.render.use_compositing,
                                   use_sequencer=sc.render.use_sequencer,
                                   use_single_layer=sc.render.use_single_layer)
def _lc_rows(lc, path=''):
    rows = [[path + lc.name, bool(lc.exclude), bool(lc.collection.hide_render)]]
    for c in lc.children:
        rows += _lc_rows(c, path + lc.name + '/')
    return rows
res['scene']['view_layer_collections'] = {v.name: _lc_rows(v.layer_collection) for v in sc.view_layers}
if sc.render.engine == 'CYCLES':
    c = sc.cycles
    res['scene']['cycles'] = dict(samples=c.samples, adaptive=c.use_adaptive_sampling, denoise=c.use_denoising, max_bounces=c.max_bounces,
        transparent=c.transparent_max_bounces, device=c.device, persistent=sc.render.use_persistent_data, filter=c.filter_width,
        light_tree=getattr(c, 'use_light_tree', None))
if sc.use_nodes and sc.node_tree:
    res['scene']['compositor_nodes'] = nodes(sc.node_tree, detail=True)
seq = sc.sequence_editor
res['sequencer'] = [dict(name=s.name, type=s.type, channel=s.channel, start=s.frame_final_start, end=s.frame_final_end,
                         src=(s.sound.filepath if s.type == 'SOUND' and s.sound else getattr(s, 'filepath', None)),
                         packed=bool(s.type == 'SOUND' and s.sound and s.sound.packed_file), volume=getattr(s, 'volume', None),
                         anim_volume=None) for s in (seq.sequences_all if seq else [])]
res['libraries'] = [[l.name, l.filepath] for l in bpy.data.libraries]
res['images'] = [dict(name=i.name, src=i.source, path=i.filepath, packed=bool(i.packed_file), size=list(i.size), lib=lib(i), users=i.users) for i in bpy.data.images]
res['fonts'] = [dict(name=f.name, path=f.filepath, packed=bool(f.packed_file), users=f.users) for f in bpy.data.fonts]
res['texts'] = [[t.name, len(t.as_string())] for t in bpy.data.texts]
res['node_groups'] = [[g.name, g.bl_idname, lib(g), g.users] for g in bpy.data.node_groups]
res['collections'] = [dict(name=c.name, lib=lib(c), objects=len(c.objects), children=[x.name for x in c.children],
                           hide_render=c.hide_render) for c in bpy.data.collections]
w = sc.world
if w:
    res['world'] = dict(name=w.name, lib=lib(w), use_nodes=w.use_nodes, color=list(w.color), nodes=nodes(w.node_tree) if w.use_nodes else None, anim=anim(w))
res['materials'] = {}
for m in bpy.data.materials:
    res['materials'][m.name] = dict(lib=lib(m), users=m.users, blend=getattr(m, 'blend_method', None),
        nodes=nodes(m.node_tree) if m.use_nodes else None, anim=anim(m), diffuse=list(m.diffuse_color))
res['objects'] = []
vl = bpy.context.view_layer
for o in bpy.data.objects:
    try: vis = o.visible_get(view_layer=vl)
    except Exception: vis = None
    res['objects'].append(dict(
        name=o.name, type=o.type, lib=lib(o), in_scene=o.name in sc.objects,
        collections=[[c.name, lib(c)] for c in o.users_collection],
        parent=o.parent.name if o.parent else None, parent_type=o.parent_type,
        hide_render=o.hide_render, hide_viewport=o.hide_viewport, visible=vis,
        loc=list(o.location), rot_mode=o.rotation_mode, scale=list(o.scale),
        world_loc=list(o.matrix_world.translation), color=list(o.color),
        constraints=[[c.type, c.name, getattr(getattr(c, 'target', None), 'name', None), c.influence, c.mute] for c in o.constraints],
        modifiers=[[m.type, m.name, (m.node_group.name if m.type == 'NODES' and m.node_group else None),
                    getattr(getattr(m, 'object', None), 'name', None)] for m in o.modifiers],
        materials=[s.material.name if s.material else None for s in o.material_slots],
        mat_link=[s.link for s in o.material_slots],
        data=data_info(o), anim=anim(o),
        custom_props={k: str(o[k])[:120] for k in o.keys() if not k.startswith('_') and k != 'cycles'},
        cycles_vis=dict(camera=o.visible_camera, shadow=o.visible_shadow, glossy=o.visible_glossy, transmission=o.visible_transmission),
        holdout=o.is_holdout, shadow_catcher=o.is_shadow_catcher))
# shared datablocks of actions not attached (orphans)
res['actions'] = [[a.name, a.users, len(a.fcurves), lib(a)] for a in bpy.data.actions]
res['counts'] = {k: len(getattr(bpy.data, k)) for k in ('objects', 'meshes', 'curves', 'materials', 'images', 'actions', 'node_groups', 'collections', 'lights', 'cameras', 'fonts', 'libraries', 'texts')}
json.dump(res, open(out, 'w'), indent=1, default=str)
print('INV DUMP OK', res['counts'])
