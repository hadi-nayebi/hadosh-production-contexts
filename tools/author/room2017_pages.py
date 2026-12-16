# Authoring aid (round 7, review r6 blocker 1: act 3 was text on a window for 37 s): makes the 2017 room's plates so the camera can
# enter the room and the ideas can be written on the paper's own pages.
#  room_2017_blank.webp  the Blender render of the desk (room_2017_base.webp, the blank sheet before paper2017.py prints on it), with the
#                        front sheet lit 1.3x: the page is where the lamp's light falls, and ink on it needs paper bright enough for 4.5:1
#  page_2017.webp        the front sheet alone (px 588-1088 x 100-782 of the render, 2 px inside its edges), 2x: one blank page that can be
#                        lifted off the stack (a page turn) to show the identical blank sheet beneath
#  title_2017.webp       the same page with the paper's first page printed on it (paper2017.py's layout)
#  wall_2017_l/r.png, ceil_2017.png, roof_2017.png: the room's walls, ceiling and the roof over it, dark warm (the room's own darks,
#                        sampled from the render's edges) and a little lighter toward the lamp at the back
import subprocess, numpy as np
from PIL import Image, ImageFilter
W = '/home/claude/q4/wt/'; A = W + 'assets/world/'
GAIN = 1.3
SHEET = (586, 98, 1090, 786)             # the front sheet in the render (its edges, measured on the blank render)
CROP = (588, 100, 1088, 782)
base = Image.open(A + 'room_2017_base.webp').convert('RGB')
a = np.asarray(base).astype(np.float32)
m = Image.new('L', base.size, 0); m.paste(255, SHEET); m = np.asarray(m.filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255
lit = a*(1 + (GAIN - 1)*m[..., None])
blank = Image.fromarray(lit.clip(0, 255).astype(np.uint8))
blank.save(A + 'room_2017_blank.webp', quality=94)
blank.crop(CROP).resize(((CROP[2]-CROP[0])*2, (CROP[3]-CROP[1])*2), Image.LANCZOS).save(A + 'page_2017.webp', quality=94)
blank.save('/tmp/r17_blank.png')
subprocess.run(['python3', W + 'tools/author/paper2017.py', '/tmp/r17_blank.png', '/tmp/r17_print.webp', '/tmp/r17_print_blur.webp'], check=True)
Image.open('/tmp/r17_print.webp').convert('RGB').crop(CROP).resize(((CROP[2]-CROP[0])*2, (CROP[3]-CROP[1])*2), Image.LANCZOS).save(A + 'title_2017.webp', quality=94)
def grad(w, h, c0, c1, axis):   # c0 at the start of the axis, c1 at its end, smooth
    t = np.linspace(0, 1, w if axis == 0 else h); t = t*t*(3 - 2*t)
    g = np.array(c0)[None, :]*(1 - t[:, None]) + np.array(c1)[None, :]*t[:, None]
    img = np.repeat(g[None, :, :], h, 0) if axis == 0 else np.repeat(g[:, None, :], w, 1)
    return Image.fromarray(img.astype(np.uint8))
NEAR, BACK = (14, 10, 6), (30, 22, 14)
grad(256, 128, NEAR, BACK, 0).save(A + 'wall_2017_l.png')       # left wall, yaw 90: the plate's u runs from the glass (u 0) to the back
grad(256, 128, BACK, NEAR, 0).save(A + 'wall_2017_r.png')       # right wall, yaw -90: u runs from the back to the glass
grad(256, 128, (9, 6, 4), (20, 15, 9), 1).save(A + 'ceil_2017.png')   # ceiling, pitch 90: v 0 (image top) at the glass
Image.new('RGB', (64, 64), (12, 14, 22)).save(A + 'roof_2017.png')   # the roof over the room, the city's roof colour
print('ok', blank.size)
