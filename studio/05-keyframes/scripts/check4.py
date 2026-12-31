"""Round 4 checks and contact sheet (pure Python + PIL/numpy, no Blender).
For every key frame: the text checks recorded by the builders (measure4/KFnn.json: true em, ring contrast, halo,
bright within 16 px, title-safe), streams (count, crossings, closest pair), the largest plain surface (share of the
frame in one connected region whose 9x9 luminance spread is under 0.8 % of white, measured at 384x216), and a
390 px copy. Writes measure4/checks.json and the sheet keyframes-sheet.jpg (film order; the line and the shot under
each frame). usage: python3 check4.py"""
import os
import sys
import json
import glob
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import keys4  # noqa: E402

KF = os.path.dirname(HERE)
MEAS = KF + '/measure4'
SCRIPT = {}
for ln in open(KF + '/../01-script/script-v8.md'):
    p = [q.strip() for q in ln.split('|')]
    if len(p) > 3 and p[1].isdigit():
        SCRIPT[p[1]] = p[2]


def lum(a):
    c = a.astype(np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def plain_share(img):
    from scipy import ndimage
    a = np.asarray(img.convert('RGB').resize((384, 216), Image.BILINEAR))
    L = lum(a)
    mx = ndimage.maximum_filter(L, 9); mn = ndimage.minimum_filter(L, 9)
    flat = (mx - mn) < 0.008
    lab, n = ndimage.label(flat)
    if n == 0:
        return 0.0
    sizes = ndimage.sum(flat, lab, range(1, n + 1))
    return float(sizes.max() / flat.size)


def tname(k):
    t = k['t']
    return 'KF%02d_%d%03d.png' % (k['id'], int(t // 60), int(round((t % 60) * 10)))


def main():
    out = {}
    for k in keys4.KEYS:
        p = KF + '/thumbs/' + tname(k)
        if not os.path.exists(p):
            out[k['id']] = dict(missing=True)
            continue
        im = Image.open(p)
        m = json.load(open('%s/KF%02d.json' % (MEAS, k['id']))) if os.path.exists('%s/KF%02d.json' % (MEAS, k['id'])) else {}
        r = dict(size=im.size, plain_share=round(plain_share(im), 3))
        txt = []
        for t in m.get('text', []):
            if 'em_px' not in t:
                txt.append(dict(label=t.get('label'), ok=False, note=t.get('error', 'offscreen'))); continue
            must = 'recognition' not in t.get('label', '')
            ok = (t['em_px'] >= 63 or not must) and (t['ratio'] >= 4.5 or not must) and t['title_safe'] and t['halo_ratio'] <= 1.15 and t['near16_bright_px'] == 0
            txt.append(dict(label=t['label'], em=t['em_px'], ratio=t['ratio'], p99=t['ratio_p99'], halo=t['halo_ratio'], bright16=t['near16_bright_px'],
                            title_safe=t['title_safe'], must_read=must, ok=bool(ok)))
        r['text'] = txt
        for kk in ('streams', 'speech_streams', 'delta', 'words', 'rows', 'place', 'cloud2024_px', 'title_em_px', 'build_s', 'render_s'):
            if kk in m:
                r[kk] = m[kk]
        im.resize((390, 219), Image.LANCZOS).save('/tmp/kf4_390_%02d.png' % k['id'])
        out[k['id']] = r
    json.dump(out, open(MEAS + '/checks.json', 'w'), indent=1, default=float)
    sheet()
    for i, r in out.items():
        print(i, json.dumps(r, default=float)[:300])


def sheet(cols=4, tw=480):
    th = int(tw * 9 / 16)
    cap = 92
    rows = (len(keys4.KEYS) + cols - 1) // cols
    W = Image.new('RGB', (cols * (tw + 12) + 12, 60 + rows * (th + cap + 12)), (22, 22, 28))
    d = ImageDraw.Draw(W)
    try:
        f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
        f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
        f0 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    except Exception:
        f0 = f1 = f2 = ImageFont.load_default()
    d.text((12, 16), 'Quadrillion key frames, round 4: the locked Afterglow look with a camera pass (film order; line and shot under each)', fill=(235, 230, 220), font=f0)
    for n, k in enumerate(keys4.KEYS):
        x = 12 + (n % cols) * (tw + 12); y = 60 + (n // cols) * (th + cap + 12)
        p = KF + '/thumbs/' + tname(k)
        if os.path.exists(p):
            W.paste(Image.open(p).resize((tw, th), Image.LANCZOS), (x, y))
        t = k['t']
        line = ' '.join(SCRIPT.get(q, '') for q in k['line'].split(' ')[0].split('-'))
        d.text((x, y + th + 4), 'KF%02d %d:%04.1f  line %s  %s %.0f mm' % (k['id'], int(t // 60), t % 60, k['line'], k['fam'], k['lens']), fill=(245, 200, 140), font=f1)
        yy = y + th + 22
        for ln_ in textwrap.wrap('"%s"' % line, 74)[:2]:
            d.text((x, yy), ln_, fill=(220, 220, 225), font=f2); yy += 14
        for ln_ in textwrap.wrap(k['idea'], 74)[:3]:
            d.text((x, yy), ln_, fill=(160, 170, 190), font=f2); yy += 14
    W.save(KF + '/keyframes-sheet.jpg', quality=88)


if __name__ == '__main__':
    main()
