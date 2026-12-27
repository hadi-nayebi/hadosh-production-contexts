# AS-IS draft render (Hadi 16:37 Dec 26): every 3rd frame on global grid, 40%, Cycles samples 1, PNGs to OUTDIR.
import bpy, sys, os
a = sys.argv[sys.argv.index('--')+1:]
out, f0, f1 = a[0], int(a[1]), int(a[2])
sc = bpy.context.scene
sc.render.resolution_percentage = 40
try:
    sc.cycles.samples = 1; sc.cycles.use_denoising = False
except Exception: pass
sc.render.image_settings.file_format = 'PNG'
os.makedirs(out, exist_ok=True)
for f in range(f0, f1+1):
    if (f-1) % 3: continue
    p = os.path.join(out, 'f%05d.png' % f)
    if os.path.exists(p) and os.path.getsize(p) > 0: continue
    sc.frame_set(f); sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print('ASIS FRAME', f, flush=True)
print('ASIS RENDER DONE')
