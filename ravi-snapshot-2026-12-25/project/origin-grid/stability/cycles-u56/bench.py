# CYCLES-U56 benchmark: render the same frames with `light` and with Cycles (kit/light_to_cycles.py) on a COPY.
# blender -b COPY.blend -t 2 -P bench.py -- OUTDIR f1 f2 f3
import sys, os, time, json, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'unit5-ravi-v1', 'work', 'project'))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
args = sys.argv[sys.argv.index('--') + 1:]
out = args[0]; frames = [int(f) for f in args[1:]]
os.makedirs(out, exist_ok=True)
s = bpy.context.scene
rep = dict(file=bpy.data.filepath, frames=frames, n_objects=len(s.objects),
           types={}, camera_props={}, light={}, cycles={})
for o in s.objects:
    rep['types'][o.type] = rep['types'].get(o.type, 0) + 1
cam = s.camera
for f in frames:
    s.frame_set(f)
    rep['camera_props'][f] = dict(interior=float(cam.get('interior', cam.data.get('interior', 1.0))),
                                  halo=float(cam.get('halo', 0.0)))
# 1) light (reference), same file, same frames
import light
t0 = time.time(); r = light.Renderer(s); rep['light']['init_s'] = round(time.time() - t0, 2)
try:
    for f in frames:
        s.frame_set(f); t = time.time(); r.render(os.path.join(out, 'light_f%04d.png' % f))
        rep['light']['f%d' % f] = round(time.time() - t, 3)
finally:
    r.close()
# 2) Cycles with the Units 1-4 preset and the light look
import light_to_cycles as L
t = time.time(); rep['convert'] = L.convert(s, threads=2); rep['convert_s'] = round(time.time() - t, 2)
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.color_depth = '8'
for f in frames:
    s.frame_set(f); s.render.filepath = os.path.join(out, 'cycles_f%04d.png' % f)
    t = time.time(); bpy.ops.render.render(write_still=True)
    rep['cycles']['f%d' % f] = round(time.time() - t, 2)
try:
    import resource
    rep['peak_rss_mb'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
except Exception:
    pass
json.dump(rep, open(os.path.join(out, 'bench.json'), 'w'), indent=1)
print('BENCH', json.dumps(rep))
