#!/usr/bin/env python3
"""identity_png.py ROOT OUTTXT [F0 F1]: full-size PNG frames, same path as review.py Renderer.png (= capture2 --only:
viewport = scene size, dpr 1, stage unscaled, overlay hidden, museFilm.renderFrame(f), clipped PNG screenshot), cold,
of ROOT's root scene, frames F0..F1 at film fps. Hashes each PNG in memory (md5), writes 'frame md5' lines. No files."""
import sys, hashlib, pathlib, time
root = pathlib.Path(sys.argv[1]).resolve(); out = sys.argv[2]
f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 423)
sys.path.insert(0, str(root / 'system' / 'capture'))
import review, scene_include
assert pathlib.Path(review.__file__).resolve().is_relative_to(root), review.__file__
scene = root / 'system' / 'scenes' / 'section-zero-b001-035.final.json'
spec = scene_include.load(scene); W, H = spec['size']
T = time.time(); r = review.Renderer()
try:
    vp = (int(W * 0.5) // 2 * 2, int(H * 0.5) // 2 * 2)
    page = r._page(scene, vp)
    r.rev += 1
    info = page.evaluate('window.museReady') if (r.fresh and r.first_scene == scene) else page.evaluate(review.LOAD_JS, review.scene_url(scene, r.rev))
    print('loaded', info, round(time.time() - T, 1), 's', flush=True)
    page.set_viewport_size({"width": W//2, "height": H//2})
    page.evaluate("""() => { const st=document.getElementById('stage'); st.style.transform='scale(0.5)'; st.style.transformOrigin='0 0';
        document.querySelectorAll('body>div[style*="z-index: 2147483647"]').forEach(e => e.style.visibility = 'hidden'); }""")
    with open(out, 'w') as fo:
        for f in range(f0, f1 + 1):
            page.evaluate('f => window.museFilm.renderFrame(f)', f)
            fo.write('%05d %s\n' % (f, hashlib.md5(page.screenshot(clip={"x":0,"y":0,"width":W//2,"height":H//2}, type='png', timeout=180000)).hexdigest()))
finally:
    r.b.close(); r.pw.stop()
print('done', f1 - f0 + 1, 'frames', W, 'x', H, round(time.time() - T, 1), 's')
