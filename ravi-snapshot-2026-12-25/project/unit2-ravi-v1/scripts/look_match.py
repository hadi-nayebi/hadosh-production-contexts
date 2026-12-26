"""Look match: the SAME tray frame drawn two ways.
  fast  = opening/fast raster over the Cycles plate (taken from the rendered segment / render.py)
  cycles = the whole scene (set + actors) rendered natively in Cycles with the scene's own settings
Usage (cycles part, inside Blender):  blender -b Picture-02-Ravi-v1.blend -t 2 -P look_match.py -- render FRAME out.png
Usage (compare, plain python):        python3 look_match.py compare fast.png cycles.png out_prefix"""
import sys
if sys.argv[sys.argv.index('--') + 1 if '--' in sys.argv else 1] == 'render':
    import bpy
    a = sys.argv[sys.argv.index('--') + 1:]
    f, out = int(a[1]), a[2]
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.render.use_sequencer = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'
    s.frame_set(f); s.render.filepath = out
    print('SETTINGS', s.cycles.samples, s.cycles.use_denoising, s.view_settings.view_transform, s.view_settings.look,
          [v.name for v in s.view_layers if v.use], s.use_nodes)
    bpy.ops.render.render(write_still=True)
    print('RENDERED', out)
else:
    import numpy as np, json
    from PIL import Image, ImageDraw, ImageFont
    _, _, fa, fb, pre = sys.argv[:5]
    A = np.asarray(Image.open(fa).convert('RGB'), np.float32); B = np.asarray(Image.open(fb).convert('RGB'), np.float32)
    D = np.abs(A - B).mean(2)
    # shadow region: pixels darker than the plate in EITHER image by > 6 levels, near actors (tray area)
    plate = np.asarray(Image.open(sys.argv[5]).convert('RGB'), np.float32) if len(sys.argv) > 5 else None
    res = dict(mean_absdiff=round(float(D.mean()), 2), max_absdiff=round(float(D.max()), 1),
               p99_absdiff=round(float(np.percentile(D, 99)), 1), pixels_over_10=int((D > 10).sum()), pixels_over_25=int((D > 25).sum()))
    if plate is not None:
        la, lb, lp = A.mean(2), B.mean(2), plate.mean(2)
        sa, sb = (lp - la) > 6, (lp - lb) > 6
        actor = (np.abs(A - plate).mean(2) > 25) & (np.abs(B - plate).mean(2) > 25)
        shadow = (sa | sb) & ~actor
        res['shadow_pixels_fast'] = int((sa & ~actor).sum()); res['shadow_pixels_cycles'] = int((sb & ~actor).sum())
        res['shadow_region_mean_absdiff'] = round(float(D[shadow].mean()), 2) if shadow.any() else None
        res['shadow_region_max_absdiff'] = round(float(D[shadow].max()), 1) if shadow.any() else None
        res['shadow_darkening_fast_mean'] = round(float((lp - la)[sa & ~actor].mean()), 2) if (sa & ~actor).any() else None
        res['shadow_darkening_cycles_mean'] = round(float((lp - lb)[sb & ~actor].mean()), 2) if (sb & ~actor).any() else None
        res['actor_region_mean_absdiff'] = round(float(D[actor].mean()), 2) if actor.any() else None
    heat = Image.fromarray(np.clip(D * 6, 0, 255).astype(np.uint8)).convert('RGB')
    W = Image.new('RGB', (1920, 360 + 30), 'black'); dr = ImageDraw.Draw(W); ft = ImageFont.load_default()
    for i, (im, t) in enumerate(((Image.open(fa).convert('RGB'), 'fast tray path (Cut 13 method)'), (Image.open(fb).convert('RGB'), 'full Cycles'), (heat, 'difference x6'))):
        W.paste(im.resize((640, 360)), (640 * i, 30)); dr.text((640 * i + 8, 8), t, fill=(255, 255, 255), font=ft)
    W.save(pre + '.jpg', quality=90)
    json.dump(res, open(pre + '.json', 'w'), indent=1); print(json.dumps(res))
