"""U2-BENCH: Cycles benchmark of Unit 2 reference frames with the one kit preset.
Frames 9 (sign visible), 783 (look-match frame), 1690 (FA-J22 stretch), 1485 (walnut fade, two-layer reference).
Run: blender -b --factory-startup FIX1.blend -P unit2-build/bench_u2.py
Writes unit2-build/bench/f_####.png and bench.json (s/frame per frame, view layers used). Reference file is never saved.
"""
import bpy, sys, os, time, json
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import render_preset
sc = bpy.context.scene
rows = render_preset.apply(sc, threads=2)
bad = [r for r in rows if not r[1] and r[0] not in ('engine',)]
out = os.environ.get('SZ_BENCH_OUT') or os.path.join(ROOT, 'unit2-build', 'bench')
if not os.path.isabs(out): out = os.path.join(ROOT, out)
os.makedirs(out, exist_ok=True)
sc.render.image_settings.file_format = 'PNG'
layers = [vl.name for vl in sc.view_layers if vl.use]
res = dict(preset_mismatch=[list(map(str, r)) for r in bad], view_layers=layers, frames={})
for f in (9, 783, 1690, 1485):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, 'f_%04d.png' % f)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    res['frames'][f] = round(dt, 2)
    print('BENCH f%d %.2f s layers=%d' % (f, dt, len(layers)), flush=True)
json.dump(res, open(os.path.join(out, 'bench.json'), 'w'), indent=1)
print('BENCH DONE', json.dumps(res['frames']), flush=True)
