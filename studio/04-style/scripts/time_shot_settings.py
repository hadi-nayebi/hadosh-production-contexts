"""Quadrillion stage 3: each style frame's .blend rendered at the shots' settings (32 spp, denoiser off; section 9.2 of the
style guide), cold and warm, to /tmp (the frames themselves are not touched). Usage: python3.13 time_shot_settings.py"""
import bpy, time, json, sys
OUT = '/home/claude/q4/wt/studio/04-style'
res = {}
for tag in ('sf1_0003', 'sf6_0025', 'sf7_0045', 'sf2_0112', 'sf3_0120', 'sf5_0150', 'sf4_0205'):
    bpy.ops.wm.open_mainfile(filepath=f'{OUT}/{tag}.blend')
    sc = bpy.context.scene
    sc.cycles.samples = 32
    sc.cycles.use_denoising = False
    sc.render.use_persistent_data = True
    sc.render.filepath = f'/tmp/sf/shot32_{tag}.png'
    t0 = time.time(); bpy.ops.render.render(write_still=True); t1 = time.time()
    bpy.ops.render.render(write_still=True); t2 = time.time()
    res[tag] = dict(cold=round(t1-t0, 2), warm=round(t2-t1, 2))
    print(tag, res[tag], flush=True)
json.dump(res, open(f'{OUT}/frames/shot_settings_times.json', 'w'), indent=1)
