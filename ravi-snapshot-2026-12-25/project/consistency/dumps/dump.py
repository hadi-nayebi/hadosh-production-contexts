import bpy, json, sys, os
out = sys.argv[sys.argv.index('--')+1]
s = bpy.context.scene
r = s.render
d = {}
d['file'] = bpy.data.filepath
d['scenes'] = [x.name for x in bpy.data.scenes]
d['scene'] = s.name
d['engine'] = r.engine
d['res'] = [r.resolution_x, r.resolution_y, r.resolution_percentage]
d['fps'] = [r.fps, r.fps_base]
d['frames'] = [s.frame_start, s.frame_end]
try:
    d['cycles'] = dict(samples=s.cycles.samples, denoise=s.cycles.use_denoising, adaptive=s.cycles.use_adaptive_sampling,
                       max_bounces=s.cycles.max_bounces, device=s.cycles.device, filter_width=r.filter_size if hasattr(r,'filter_size') else None,
                       pixel_filter=s.cycles.pixel_filter_type, film_transparent=r.film_transparent)
except Exception as e:
    d['cycles'] = str(e)
try:
    d['eevee'] = dict(taa=s.eevee.taa_render_samples)
except Exception: pass
vs = s.view_settings
d['color'] = dict(view=vs.view_transform, look=vs.look, exposure=vs.exposure, gamma=vs.gamma, display=s.display_settings.display_device, seq=s.sequencer_colorspace_settings.name)
d['motion_blur'] = r.use_motion_blur
d['units'] = dict(system=s.unit_settings.system, scale=s.unit_settings.scale_length)
d['use_compositing'] = r.use_compositing
d['use_sequencer'] = r.use_sequencer
d['view_layers'] = [v.name for v in s.view_layers]
d['compositor_nodes'] = [n.bl_idname for n in s.node_tree.nodes] if s.node_tree else []
w = s.world
if w:
    d['world'] = dict(name=w.name, nodes=[(n.bl_idname, [ (i.name, list(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value) for i in n.inputs if hasattr(i,'default_value') and i.name in ('Color','Strength')]) for n in w.node_tree.nodes] if w.use_nodes else None)
cam = s.camera
if cam:
    c = cam.data
    d['camera'] = dict(name=cam.name, lens=c.lens, sensor=c.sensor_width, fit=c.sensor_fit, dof=c.dof.use_dof, fstop=c.dof.aperture_fstop, focus_dist=c.dof.focus_distance, clip=[c.clip_start, c.clip_end], type=c.type)
    if cam.animation_data and cam.animation_data.action:
        interp = {}
        for fc in cam.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                interp[k.interpolation] = interp.get(k.interpolation, 0)+1
        d['camera']['keys'] = sum(len(fc.keyframe_points) for fc in cam.animation_data.action.fcurves)
        d['camera']['interp'] = interp
d['cameras_all'] = [(o.name, o.data.lens) for o in bpy.data.objects if o.type=='CAMERA']
d['lights'] = [(o.name, o.data.type, round(o.data.energy,3), [round(x,3) for x in o.data.color], round(getattr(o.data,'angle',0) or 0,4), [round(x,3) for x in o.rotation_euler]) for o in bpy.data.objects if o.type=='LIGHT']
d['fonts'] = sorted(set((f.name, os.path.basename(f.filepath)) for f in bpy.data.fonts))
fu = {}
for o in s.objects:
    if o.type=='FONT':
        k = o.data.font.name if o.data.font else None
        fu[k] = fu.get(k,0)+1
d['font_usage'] = fu
d['n_objects'] = len(s.objects)
types = {}
for o in s.objects: types[o.type] = types.get(o.type,0)+1
d['obj_types'] = types
# naming prefixes
pre = {}
for o in s.objects:
    p = o.name.split(' | ')[0] if ' | ' in o.name else o.name.split('.')[0].split(' ')[0]
    pre[p] = pre.get(p,0)+1
d['name_prefixes'] = dict(sorted(pre.items(), key=lambda x:-x[1])[:60])
d['collections'] = [c.name for c in bpy.data.collections]
# materials: shader graph signatures
sig = {}
for m in bpy.data.materials:
    if m.use_nodes:
        k = tuple(sorted(n.bl_idname for n in m.node_tree.nodes))
    else:
        k = ('no-nodes',)
    sig[str(k)] = sig.get(str(k),0)+1
d['material_signatures'] = sig
d['n_materials'] = len(bpy.data.materials)
# palette: base colors of materials named with hex or Inlay
cols = {}
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.bl_idname=='ShaderNodeRGB':
                v = n.outputs[0].default_value
                cols[m.name] = '#%02X%02X%02X' % tuple(int(round(max(0,min(1,x))**(1/2.2)*255)) for x in v[:3])
            elif n.bl_idname=='ShaderNodeBsdfPrincipled' and m.name not in cols:
                v = n.inputs['Base Color'].default_value
                cols[m.name] = '#%02X%02X%02X' % tuple(int(round(max(0,min(1,x))**(1/2.2)*255)) for x in v[:3])
d['material_colors'] = cols
# animation: interpolation, drivers, fcurve modifiers
interp = {}; nfc = 0; mods = {}; drivers = 0
for a in bpy.data.actions:
    for fc in a.fcurves:
        nfc += 1
        for m in fc.modifiers: mods[m.type] = mods.get(m.type,0)+1
        for k in fc.keyframe_points:
            interp[k.interpolation] = interp.get(k.interpolation,0)+1
for idb in list(bpy.data.objects)+list(bpy.data.materials)+list(bpy.data.shape_keys):
    ad = getattr(idb,'animation_data',None)
    if ad: drivers += len(ad.drivers)
d['anim'] = dict(actions=len(bpy.data.actions), fcurves=nfc, interp=interp, modifiers=mods, drivers=drivers,
                 nla=sum(1 for o in bpy.data.objects if o.animation_data and o.animation_data.nla_tracks))
# custom props on objects
props = {}
for o in s.objects:
    for k in o.keys():
        if k.startswith('_'): continue
        props[k] = props.get(k,0)+1
d['custom_props'] = props
# text objects: extrude/bevel/size stats
txt = []
for o in s.objects:
    if o.type=='FONT':
        txt.append((o.name, o.data.body[:30], o.data.font.name if o.data.font else None, round(o.data.extrude,4), round(o.data.bevel_depth,4), round(o.data.size,3), [round(x,3) for x in o.matrix_world.to_scale()], o.data.offset))
d['texts'] = txt
d['sounds'] = [(sq.name, sq.type, sq.frame_final_start, sq.frame_final_end) for sq in (s.sequence_editor.sequences_all if s.sequence_editor else [])]
d['libraries'] = [l.filepath for l in bpy.data.libraries]
d['texts_blocks'] = [t.name for t in bpy.data.texts]
d['markers'] = len(s.timeline_markers)
d['image_settings'] = dict(fmt=r.image_settings.file_format, codec=r.ffmpeg.codec if r.image_settings.file_format=='FFMPEG' else None)
d['persistent'] = r.use_persistent_data
json.dump(d, open(out,'w'), indent=1, default=str)
print('OK', out)
