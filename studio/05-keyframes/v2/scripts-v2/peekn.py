"""montage of the newest thumbnail of each KF id: python3 peekn.py out.jpg 1 2 3 4 [--cols 2]"""
import glob, os, sys
from PIL import Image, ImageDraw
T = '/home/claude/q4/wt/studio/05-keyframes/thumbs'
args = sys.argv[1:]; out = args[0]; ids = [int(a) for a in args[1:] if not a.startswith('--')]
cols = 2; W, H = 960, 540
files = [sorted(glob.glob(os.path.join(T, 'KF%02d_*.png' % i)), key=os.path.getmtime)[-1] for i in ids]
rows = (len(files) + cols - 1) // cols
im = Image.new('RGB', (cols * W, rows * (H + 18)), (20, 20, 24)); d = ImageDraw.Draw(im)
for k, f in enumerate(files):
    t = Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS); x, y = (k % cols) * W, (k // cols) * (H + 18)
    im.paste(t, (x, y)); d.text((x + 4, y + H + 3), os.path.basename(f), fill=(230, 230, 230))
im.save(out, quality=88)
