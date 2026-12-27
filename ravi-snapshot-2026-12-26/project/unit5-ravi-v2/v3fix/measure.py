import json, os
import numpy as np
from PIL import Image
P = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
# card interiors from probe bboxes (porcelain), shrunk to exclude rim
CARDS = {
 440: {'speedboat': (790,181,954,216)},
 500: {'speedboat': (790,91,957,126), 'houseboat': (397,515,568,551)},
 530: {'speedboat': (790,91,957,126), 'houseboat': (397,551,569,587)},
}
out = {}
for f, cards in CARDS.items():
    rgb = np.fromfile(f'{P}v3fix/proofs/f{f}.rgb', dtype=np.uint8).reshape(720,1280,3)
    Image.fromarray(rgb).save(f'{P}v3fix/proofs/f{f}.png')
    Image.fromarray(rgb).resize((400,225)).save(f'{P}v3fix/proofs/f{f}-phone400.png')
    for boat,(x0,y0,x1,y1) in cards.items():
        crop = rgb[y0:y1, x0:x1].astype(int)
        ink = crop.max(axis=2) < 110
        rows = ink.sum(axis=1); cols = ink.sum(axis=0)
        nz = np.where(rows>0)[0]; ncz = np.where(cols>0)[0]
        top = int(nz[0]); lo=top+10; baseline = int(lo+np.argmax(rows[lo:]))  # widest row in lower half = baseline
        out[f'{boat}@{f}'] = dict(
            card=[x0,y0,x1,y1], ink_top_row=top, baseline_row=baseline,
            ascender_px=baseline-top+1,
            ink_bottom_row=int(nz[-1]), ink_width=int(ncz[-1]-ncz[0]+1),
            pad_left=int(ncz[0]), pad_right=int((x1-x0)-1-ncz[-1]),
            pad_top=top, pad_bottom=int((y1-y0)-1-nz[-1]),
            row_counts=[int(rows[i]) for i in range(top, int(nz[-1])+1)])
print(json.dumps(out, indent=1))
json.dump(out, open(P+'v3fix/measure.json','w'), indent=1)
