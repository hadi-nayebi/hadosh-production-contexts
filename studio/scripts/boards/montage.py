"""montage.py OUT ID1 ID2 ... : film frames of the named boards, 2 x N grid at 960 x 540, labelled"""
import sys, os
from PIL import Image, ImageDraw
D = '/home/claude/q4/wt/studio/02-boards'
out, ids = sys.argv[1], sys.argv[2:]
cols = 2
rows = (len(ids)+1)//2
S = Image.new('RGB', (1920, 540*rows), 'black')
dr = ImageDraw.Draw(S)
for k, i in enumerate(ids):
    p = os.path.join(D, 'key' if i.startswith('K') else 'boards', i+'.jpg')
    im = Image.open(p).crop((192, 180, 2112, 1260)).resize((960, 540))
    S.paste(im, ((k % 2)*960, (k//2)*540))
    dr.rectangle([(k % 2)*960, (k//2)*540, (k % 2)*960+70, (k//2)*540+22], fill='black')
    dr.text(((k % 2)*960+4, (k//2)*540+4), i, fill='white')
S.save(out, quality=85)
