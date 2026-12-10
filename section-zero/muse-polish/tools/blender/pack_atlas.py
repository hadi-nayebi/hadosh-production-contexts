"""Asset tool: pack Blender pose renders (pose-00.png ... ) into one transparent atlas WebP.
python pack_atlas.py POSE_DIR OUT.webp COLS"""
import sys, glob
from PIL import Image
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = sorted(glob.glob(d + '/pose-*.png'))
ims = [Image.open(f).convert('RGBA') for f in fs]
w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGBA', (w * cols, h * rows), (0, 0, 0, 0))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(out, 'WEBP', lossless=False, quality=92, alpha_quality=100, method=6)
print(len(ims), 'poses', cols, 'x', rows, 'cell', w, h)
