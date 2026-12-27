#!/usr/bin/env python3
"""Make a labelled contact sheet of stills from a film.

usage: contact_sheet.py FILM START_SEC END_SEC STEP_SEC OUT.png [--cols 6] [--width 320]
Labels each still with film time (m:ss.s) and film frame number (1-based, 30 fps).
"""
import argparse, subprocess as sp, tempfile, pathlib
from PIL import Image, ImageDraw, ImageFont

p = argparse.ArgumentParser()
p.add_argument('film'); p.add_argument('start', type=float); p.add_argument('end', type=float)
p.add_argument('step', type=float); p.add_argument('out')
p.add_argument('--cols', type=int, default=6); p.add_argument('--width', type=int, default=320)
p.add_argument('--fps', type=int, default=30)
a = p.parse_args()

times = []
t = a.start
while t <= a.end + 1e-6:
    times.append(round(t, 3)); t += a.step
w = a.width; h = round(w * 9 / 16); lab = 22
cols = a.cols; rows = (len(times) + cols - 1) // cols
sheet = Image.new('RGB', (cols * w, rows * (h + lab)), (20, 20, 20))
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except OSError:
    font = ImageFont.load_default()
with tempfile.TemporaryDirectory() as d:
    for i, t in enumerate(times):
        frame = int(round(t * a.fps))  # 0-based index -> film frame frame+1
        out = pathlib.Path(d) / f'{i}.png'
        # accurate input seek: decodes from the previous keyframe to the exact frame
        sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{frame / a.fps:.4f}', '-i', a.film,
                '-vf', f'scale={w}:{h}', '-frames:v', '1', str(out)], check=True)
        im = Image.open(out).convert('RGB')
        x, y = (i % cols) * w, (i // cols) * (h + lab)
        sheet.paste(im, (x, y + lab))
        m, s = divmod(t, 60)
        ImageDraw.Draw(sheet).text((x + 4, y + 3), f'{int(m)}:{s:04.1f}  f{frame + 1}', fill=(255, 220, 120), font=font)
sheet.save(a.out)
print('saved', a.out, len(times), 'stills')
