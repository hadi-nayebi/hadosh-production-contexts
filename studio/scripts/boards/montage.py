"""review helper: montage of boards (frame area only), 3 per row, with the id written in"""
import sys
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
W, H, C = 640, 360, 3
rows = (len(files)+C-1)//C
M = Image.new('RGB', (W*C+8*(C-1), (H+8)*rows), 'white')
d = ImageDraw.Draw(M)
for i, f in enumerate(files):
    im = Image.open(f).convert('RGB').crop((192, 180, 192+1920, 180+1080)).resize((W, H))
    x, y = (i % C)*(W+8), (i//C)*(H+8)
    M.paste(im, (x, y))
    d.rectangle([x, y, x+60, y+18], fill='white'); d.text((x+3, y+3), f.split('/')[-1][:-4], fill='black')
M.save(out)
