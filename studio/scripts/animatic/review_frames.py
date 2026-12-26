"""Review aids for the animatic.

python3 review_frames.py sheet   -> 03-animatic/animatic-sheet.jpg (1 fps contact sheet, labelled
                                    with film time and the line being spoken)
python3 review_frames.py beats   -> 03-animatic/review/beats_NN.jpg: for each script line, frames at
                                    its first word, its middle and its last word, labelled
python3 review_frames.py holds   -> prints every stretch of the picture with no visible change
                                    longer than 1.0 s (mean abs difference between 10 fps frames)
"""
import os
import sys
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import v8_times                              # noqa: E402

D = '/home/claude/q4/wt/studio/03-animatic'
MP4 = os.path.join(D, 'animatic.mp4')
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
FONTB = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'


def grab(t, w=320):
    h = w*9//16
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', MP4, '-frames:v', '1', '-vf', f'scale={w}:{h}',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True)
    return Image.frombytes('RGB', (w, h), r.stdout)


def frames_at(fps, w, h):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP4, '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo',
                        '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, np.uint8)
    return a.reshape(-1, h, w, 3)


def line_at(t, L):
    for (n, s, e, txt) in L:
        if s-0.05 <= t <= e+0.05:
            return n, txt
    return None, ''


def sheet():
    L = v8_times.lines()
    w, h = 256, 144
    F = frames_at(1, w, h)
    cols = 10
    rows = (len(F)+cols-1)//cols
    lab = 30
    im = Image.new('RGB', (cols*w, rows*(h+lab)), (24, 22, 20))
    dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 11)
    for k, a in enumerate(F):
        x, y = (k % cols)*w, (k//cols)*(h+lab)
        im.paste(Image.fromarray(a), (x, y))
        t = k+0.0
        n, txt = line_at(t, L)
        dr.text((x+3, y+h+2), f'{v8_times.mmss(t)}' + (f'  line {n}' if n else '  (no voice)'), fill=(240, 230, 210), font=f)
        dr.text((x+3, y+h+15), txt[:44], fill=(170, 165, 155), font=f)
    im.save(os.path.join(D, 'animatic-sheet.jpg'), quality=88)
    print('sheet', im.size, len(F), 'frames')


def beats():
    L = v8_times.lines()
    od = os.path.join(D, 'review'); os.makedirs(od, exist_ok=True)
    W_ = v8_times.load()[1]
    fb = ImageFont.truetype(FONTB, 14); f = ImageFont.truetype(FONT, 12)
    per = 8
    for p in range(0, 40, per):
        im = Image.new('RGB', (3*320, per*(180+34)), (24, 22, 20))
        dr = ImageDraw.Draw(im)
        for r, (n, s, e, txt) in enumerate(L[p:p+per]):
            ts = [s+0.05, (s+e)/2, e-0.05]
            for c, t in enumerate(ts):
                im.paste(grab(t), (c*320, r*214+34))
                dr.text((c*320+4, r*214+18), f'{v8_times.mmss2(t)}', fill=(240, 230, 210), font=f)
            dr.text((4, r*214+2), f'line {n}: {txt[:120]}', fill=(250, 220, 150), font=fb)
        im.save(os.path.join(od, f'beats_{p//per+1:02d}.jpg'), quality=85)
    print('beats written')


def holds():
    F = frames_at(10, 320, 180).astype(np.int16)
    d = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2, 3))
    still = d < 0.6
    run = 0; out = []
    for k, s in enumerate(still):
        if s:
            run += 1
        else:
            if run >= 10:
                out.append(((k-run)/10, k/10))
            run = 0
    if run >= 10:
        out.append(((len(still)-run)/10, len(still)/10))
    for a, b in out:
        print(f'no visible change {v8_times.mmss2(a)}-{v8_times.mmss2(b)} ({b-a:.1f} s)')
    print('diff percentiles', np.percentile(d, [5, 25, 50]))


if __name__ == '__main__':
    {'sheet': sheet, 'beats': beats, 'holds': holds}[sys.argv[1]]()
