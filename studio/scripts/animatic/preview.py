"""Quick look at the one world: renders film times to /tmp/prev/p_<t>.jpg (1536 x 960, the 1280 x 720
film frame inside) and an optional contact sheet. Not part of the delivery; a working tool.
Run: python3.13 preview.py 13.2 15.0 21.0 [--sheet name] [--out /tmp/prev]"""
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', 'boards')))
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')


def main():
    args = sys.argv[1:]
    out = '/tmp/prev'
    sheet = None
    if '--out' in args:
        i = args.index('--out'); out = args[i+1]; del args[i:i+2]
    if '--sheet' in args:
        i = args.index('--sheet'); sheet = args[i+1]; del args[i:i+2]
    ts = [float(a) for a in args]
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import moving_boards as M
    os.makedirs(out, exist_ok=True)
    paths = []
    for t in ts:
        p = os.path.join(out, f'p_{t:07.2f}.jpg')
        t0 = time.time()
        cv = M.render_frame(t, p)
        print(f't={t:.2f} {time.time()-t0:.1f}s', [m for m in cv.measures][:6], flush=True)
        paths.append((t, p))
    if sheet:
        from PIL import Image, ImageDraw
        ims = []
        for t, p in paths:
            im = Image.open(p).crop((128, 120, 1408, 840)).resize((640, 360))
            d = ImageDraw.Draw(im); d.rectangle((0, 0, 90, 22), fill=(0, 0, 0)); d.text((4, 4), f'{t:.2f}', fill=(255, 255, 255))
            ims.append(im)
        cols = 3 if len(ims) > 4 else 2
        rows = (len(ims)+cols-1)//cols
        S = Image.new('RGB', (640*cols, 360*rows), (30, 30, 30))
        for k, im in enumerate(ims):
            S.paste(im, ((k % cols)*640, (k//cols)*360))
        S.save(os.path.join(out, sheet+'.jpg'), quality=88)


if __name__ == '__main__':
    main()
