"""Quick review montage: python3 peek.py out.jpg KF01 KF02 ... (each tile 640x360, 3 per row, labelled)."""
import sys, glob, os
from PIL import Image, ImageDraw
out = sys.argv[1]; ids = sys.argv[2:]
T = '/home/claude/q4/wt/studio/05-keyframes/thumbs'
files = [sorted(glob.glob(os.path.join(T, i + '_*.png')))[0] for i in ids]
cols = 3 if len(files) > 2 else len(files); rows = (len(files) + cols - 1) // cols
W, H = 640, 360
im = Image.new('RGB', (cols * W, rows * (H + 18)), (20, 20, 24))
d = ImageDraw.Draw(im)
for k, f in enumerate(files):
    t = Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS)
    x, y = (k % cols) * W, (k // cols) * (H + 18)
    im.paste(t, (x, y)); d.text((x + 4, y + H + 3), os.path.basename(f), fill=(230, 230, 230))
im.save(out, quality=88)
