# Authoring aid: the soft grade for image plates (plan/SOFT.md). The Blender rooms and the stone facades were graded for the old
# night look (navy shadows, hard black). This lifts each plate into the dusk palette the world now uses, by one rule for all:
#  stone (facades, window frames): shadows lose their navy cast (colour moves toward a violet-slate of the same brightness,
#    weight (1-1.2*lum)^2 * 0.85, so the darks and mids lose the saturated navy) and black lifts to 60% of the city's wall tone #272b42, so the facade is the same street
#  room (the Blender interiors): no hue shift, the rooms are already lamp-lit; black lifts to a warm plum (#2b2331 x 0.7), so the
#    room behind the glass reads as a warm place at dusk, not a dark box
#  both: highlights warm slightly (x 1.05, 1.0, 0.9 by brightness): lamps and paper read as warm light, as in the series' workshop
# Alpha is kept. Writes NAME_soft.EXT beside each source; the soft layer points the plates at those files.
import sys, numpy as np
from PIL import Image
VIOLET = np.array([1.06, 1.0, 1.32])            # violet-slate hue at equal luminance (the wall #272b42 / its lum)
MODE = sys.argv[1]; FILES = sys.argv[2:]
LIFT = np.array([0x27, 0x2b, 0x42])/255.0*0.6 if MODE == 'stone' else np.array([0x2b, 0x23, 0x31])/255.0*0.7
SHIFT = 0.85 if MODE == 'stone' else 0.0
WARM = np.array([1.05, 1.0, 0.90])
for src in FILES:
    im = Image.open(src); has_a = im.mode in ('RGBA', 'LA') or 'transparency' in im.info
    a = np.asarray(im.convert('RGBA')).astype(np.float32)/255.0
    c = a[..., :3]
    lum = (c*np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
    w = np.clip(1 - lum*(2 if MODE == 'room' else 1.2), 0, 1)**2*SHIFT
    v = lum*VIOLET/(VIOLET*np.array([0.2126, 0.7152, 0.0722])).sum()
    c = c*(1 - w) + v*w
    c = LIFT + c*(1 - LIFT)
    c = c*(1 + (WARM - 1)*np.clip(lum*1.6, 0, 1))
    a[..., :3] = np.clip(c, 0, 1)
    out = Image.fromarray((a*255 + 0.5).astype(np.uint8), 'RGBA' if has_a else 'RGBA')
    if not has_a: out = out.convert('RGB')
    stem, ext = src.rsplit('.', 1); dst = stem + '_soft.' + ext
    out.save(dst, **({'quality': 92} if ext == 'webp' else {}))
    print(dst)
