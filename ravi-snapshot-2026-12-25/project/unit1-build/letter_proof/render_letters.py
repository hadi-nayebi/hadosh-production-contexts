"""U1-LETTER-PROOF Blender render script (run ONLY by Ravi, under render-slot/blender.lock).

blender -b <file.blend> --factory-startup -t 2 --python-exit-code 1 -P render_letters.py -- <label> <out_dir> <f1,f2,...>

Opens the scene as given on the command line (read-only use: never saves; wrapper checks the .blend SHA-256
before/after), renders full Cycles frames with the file's own scene settings (the Unit 1 locked look), writes
<out_dir>/<label>-f<frame>.png, and records per-frame seconds and font provenance (catches a missing font file
silently falling back to Blender's built-in font).
"""
import json, os, sys, time
import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
label, out_dir, frames = argv[0], argv[1], [int(x) for x in argv[2].split(',')]
assert label in ('GEN', 'FIX1'), label
src = bpy.data.filepath
assert not src.endswith('FINAL.blend'), 'FINAL is not a proof subject'
sc = bpy.context.scene
assert sc.render.engine == 'CYCLES', sc.render.engine
assert (sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage) == (1280, 720, 100)
os.makedirs(out_dir, exist_ok=True)

fonts = []
for vf in bpy.data.fonts:
    p = bpy.path.abspath(vf.filepath, library=vf.library) if vf.filepath else ''
    fonts.append(dict(name=vf.name, filepath=vf.filepath, packed=vf.packed_file is not None,
                      on_disk=bool(p) and os.path.isfile(p), lib=vf.library.filepath if vf.library else None,
                      builtin=vf.filepath == '<builtin>'))
bad_fonts = [f for f in fonts if not f['builtin'] and not f['packed'] and not f['on_disk'] and f['filepath']]

sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.image_settings.color_depth = '8'
log = dict(label=label, blend=src, frames=[], fonts=fonts, missing_font_files=bad_fonts,
           samples=sc.cycles.samples, threads=sc.render.threads)
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out_dir, f'{label}-f{f:04d}.png')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    ok = os.path.isfile(sc.render.filepath)
    log['frames'].append(dict(frame=f, path=sc.render.filepath, seconds=round(dt, 2), written=ok))
    print(f'LETTER {label} f{f} {dt:.1f}s written={ok}', flush=True)
    assert ok, sc.render.filepath
json.dump(log, open(os.path.join(out_dir, f'render-{label}.json'), 'w'), indent=1)
if bad_fonts:
    print('LETTER FONT FLAG missing font files (Blender falls back to built-in font):',
          [f['name'] for f in bad_fonts], flush=True)
print(f'LETTER {label} DONE', flush=True)
# no save: bpy.ops.wm.save_mainfile is never called
