import sys, pathlib
from PIL import Image, ImageDraw
d = pathlib.Path(sys.argv[1]); fs = sorted(d.glob('*.png')); cols = 3; tw = 640; th = 360
im = Image.new('RGB', (cols * tw, ((len(fs) + cols - 1) // cols) * (th + 22)), 'white'); dr = ImageDraw.Draw(im)
for i, f in enumerate(fs):
    x, y = (i % cols) * tw, (i // cols) * (th + 22)
    im.paste(Image.open(f).convert('RGB').resize((tw, th)), (x, y + 22)); dr.text((x + 4, y + 4), f'{f.stem}  t={int(f.stem)/30:.2f}', fill='black')
im.save(sys.argv[2], quality=85)
