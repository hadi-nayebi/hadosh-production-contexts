import bpy, sys, json
a = sys.argv[sys.argv.index('--')+1:]
cam_json, frame, out = a[0], int(a[1]), a[2]
dof = a[3] if len(a) > 3 else 'on'
c = json.load(open(cam_json)); ds = c['dof_settings']
sc = bpy.context.scene; cd = sc.camera.data
if cd.animation_data and cd.animation_data.action:
    for fc in list(cd.animation_data.action.fcurves):
        if fc.data_path.startswith('dof.'): cd.animation_data.action.fcurves.remove(fc)
cd.dof.use_dof = (dof == 'on')
for f, v in ds['focus_keys']:
    cd.dof.focus_distance = v; cd.keyframe_insert('dof.focus_distance', frame=f)
for f, v in ds['fstop_keys']:
    cd.dof.aperture_fstop = v; cd.keyframe_insert('dof.aperture_fstop', frame=f)
sc.frame_set(frame)
print('DOF at', frame, cd.dof.use_dof, round(cd.dof.focus_distance, 3), round(cd.dof.aperture_fstop, 3), 'cam', [round(x, 3) for x in sc.camera.matrix_world.translation])
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
sc.cycles.samples = 3; r.image_settings.file_format = 'PNG'; r.filepath = out
bpy.ops.render.render(write_still=True)
print('STILL', out)
