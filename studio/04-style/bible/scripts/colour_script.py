"""The colour script, round 2 (review-bible-v1 4.6): keys by act, painted over our renders, with a value strip.

Each key is one of our scenes rendered in its act's light (acts.py), then painted over the same way for every key:
an edge-preserving simplification into flat value shapes (OpenCV stylization), soft paper, no new content. Under each
key a value strip: the frame's mean L* and its focal L* (the region the act is about), and each act's swatches.
usage: python3.13 colour_script.py [--render] [--compose]"""
import os, sys, json, subprocess, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw

S = os.path.dirname(os.path.abspath(__file__))
B = '/home/claude/q4/wt/studio/04-style/bible'
OUT = B+'/renders/v2/cs'
KEYS = [  # (id, act, time, label, command, focal box as fractions x0 y0 x1 y1)
    ('k1', 1, '0:00-0:40', 'Act 1: her street under the deck, a word rising', None, (0.25, 0.30, 0.75, 0.70)),
    ('k2', 1, '0:10-0:25', 'Act 1: the city under its cloud', ['city_sheet2.py', 'skyline'], (0.2, 0.05, 0.8, 0.45)),
    ('k3', 2, '1:01-1:07', 'Act 2: the plant and the cloud light the same block', ['city_sheet2.py', 'parallel'], (0.3, 0.2, 0.9, 0.8)),
    ('k4', 2, '0:54-1:00', 'Act 2: the rain on every roof', ['city_sheet2.py', 'skyline'], (0.2, 0.3, 0.8, 0.7)),
    ('k5', 3, '1:14-1:19', 'Act 3: the night land, the industrial age', ['cs_night.py'], (0.3, 0.3, 0.7, 0.7)),
    ('k6', 3, '1:19-1:22', 'Act 3: "cognitive": honey grows inside the lights', ['cs_night.py', '--honey', '0.55'], (0.3, 0.3, 0.7, 0.7)),
    ('k7', 3, '1:45-1:56', 'Act 3: a lit window at blue hour', ['char_sheet2.py', 'window'], (0.4, 0.4, 0.6, 0.7)),
    ('k8', 4, '1:58-2:03', 'Act 4: the newborn seed', ['cloud_test2.py', OUT, '--views', 'seed', '--tag', 'k8'], (0.3, 0.3, 0.7, 0.7)),
    ('k9', 4, '2:06-2:25', 'Act 4: the city under the grown deck, warm', ['city_sheet2.py', 'skyline'], (0.2, 0.05, 0.8, 0.45)),
]
ACTN = {1: 'lavender dusk', 2: 'rose dusk', 3: 'blue hour into night', 4: 'warm dusk'}


def render():
    os.makedirs(OUT, exist_ok=True)
    env = dict(os.environ, MESA_SHADER_CACHE_DISABLE='true')
    for (kid, act, t, lab, cmd, fb) in KEYS:
        out = f'{OUT}/{kid}.png'
        if cmd is None or os.path.exists(out):
            continue
        env['ACT'] = str(act)
        if cmd[0] == 'cloud_test2.py':
            args = ['python3.13', f'{S}/{cmd[0]}'] + cmd[1:] + ['--res', '640', '360']
        elif cmd[0] == 'cs_night.py':
            args = ['python3.13', f'{S}/{cmd[0]}', out] + cmd[1:] + ['--res', '640', '360']
        else:
            args = ['python3.13', f'{S}/{cmd[0]}'] + cmd[1:2] + [out] + cmd[2:] + ['--res', '640', '360']
        print('RENDER', kid, ' '.join(args), flush=True)
        subprocess.run(args, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1500)
        if cmd[0] == 'cloud_test2.py' and os.path.exists(f'{OUT}/k8_seed.png'):
            os.replace(f'{OUT}/k8_seed.png', out)


def lstar(img):
    a = np.asarray(img.convert('RGB'), float)/255
    a = np.where(a <= 0.04045, a/12.92, ((a+0.055)/1.055)**2.4)
    Y = 0.2126*a[..., 0]+0.7152*a[..., 1]+0.0722*a[..., 2]
    return np.where(Y > 0.008856, 116*np.cbrt(Y)-16, 903.3*Y)


def paint(img):
    import cv2
    a = cv2.cvtColor(np.asarray(img.convert('RGB')), cv2.COLOR_RGB2BGR)
    # edge-preserving smoothing only (no drawn outlines: the film has none)
    s = cv2.edgePreservingFilter(a, flags=2, sigma_s=50, sigma_r=0.35)
    s = cv2.edgePreservingFilter(s, flags=1, sigma_s=30, sigma_r=0.25)
    return Image.fromarray(cv2.cvtColor(s, cv2.COLOR_BGR2RGB))


def compose():
    import compose as C
    W, KW, KH = 3000, 640, 360
    cols = 5
    rows = (len(KEYS)+cols-1)//cols
    head = 160
    cell_h = KH + 210
    out = Image.new('RGB', (W, head + rows*cell_h + 360), C.PAPER)
    d = ImageDraw.Draw(out)
    d.text((48, 40), 'Colour script, round 2: the keys by act, painted over our renders, with a value strip', font=C.font(C.LORA, 44), fill=C.INK)
    d.text((48, 100), 'Each key is one of our scenes in its act\'s light (acts.py; the cloud re-lit per act too), simplified into flat value shapes (edge-preserving, no outlines); under it the frame\'s mean L* (grey bar) and focal L* (white tick), 0-100.',
           font=C.font(C.SANS, 22), fill=C.MUTED)
    gap = (W - 96 - cols*KW)//(cols-1)
    stats = {}
    for i, (kid, act, t, lab, cmd, fb) in enumerate(KEYS):
        p = f'{OUT}/{kid}.png' if cmd is not None else B+'/renders/v2/hero/hero_v2.png'
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert('RGB').resize((KW, KH), Image.LANCZOS)
        pm = paint(im)
        L = lstar(pm)
        x0f, y0f, x1f, y1f = fb
        foc = L[int(y0f*KH):int(y1f*KH), int(x0f*KW):int(x1f*KW)]
        mL, fL = float(L.mean()), float(np.median(foc))
        lab_px = np.asarray(pm, float).reshape(-1, 3).mean(axis=0)
        stats[kid] = dict(act=act, mean_L=round(mL, 1), focal_L=round(fL, 1), mean_rgb=[round(v) for v in lab_px])
        r, c = divmod(i, cols)
        x, y = 48 + c*(KW+gap), head + r*cell_h
        out.paste(pm, (x, y))
        d.text((x, y+KH+8), f'{t}  {lab}', font=C.font(C.SANS, 20), fill=C.INK)
        # value strip: 0-100 bar, mean and focal L*
        by = y+KH+40
        for v in range(0, 101, 2):
            g = int(255*((v/100)**1.0))
            d.rectangle((x+v*KW/100, by, x+(v+2)*KW/100, by+16), fill=(g, g, g))
        d.rectangle((x, by+20, x+KW*mL/100, by+38), fill=(120, 112, 130))
        d.line((x+KW*fL/100, by-4, x+KW*fL/100, by+42), fill=(255, 255, 255), width=4)
        d.text((x, by+44), f'mean L* {mL:.0f}   focal L* {fL:.0f}   act {act}: {ACTN[act]}', font=C.font(C.SANS, 19), fill=C.MUTED)
        # the act's swatches: shade, mid and light of the painted key
        q = np.sort(np.asarray(pm, float).reshape(-1, 3), axis=0)
        Lr = lstar(pm).ravel(); order = np.argsort(Lr); P_ = np.asarray(pm, float).reshape(-1, 3)[order]
        for k, fr in enumerate((0.15, 0.5, 0.85)):
            sl = P_[int(fr*len(P_))-len(P_)//20: int(fr*len(P_))+len(P_)//20].mean(axis=0)
            d.rounded_rectangle((x+KW-3*58+k*58, by+70, x+KW-3*58+k*58+50, by+120), radius=8, fill=tuple(int(v) for v in sl))
    # act differences (Delta E 76 between act means in CIELAB)
    import colorsys

    def lab(rgb):
        a = np.array(rgb, float)/255
        a = np.where(a <= 0.04045, a/12.92, ((a+0.055)/1.055)**2.4)
        M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
        X, Y, Z = M @ a
        X /= 0.95047; Z /= 1.08883
        f = lambda t: np.cbrt(t) if t > 0.008856 else 7.787*t+16/116
        return np.array([116*f(Y)-16, 500*(f(X)-f(Y)), 200*(f(Y)-f(Z))])
    acts_rgb = {}
    for kid, s in stats.items():
        acts_rgb.setdefault(s['act'], []).append(s['mean_rgb'])
    am = {k: lab(np.mean(v, axis=0)) for k, v in acts_rgb.items()}
    yb = head + rows*cell_h + 20
    lines = []
    for k in sorted(am):
        lines.append(f'Act {k} ({ACTN[k]}): mean L* {np.mean([s["mean_L"] for s in stats.values() if s["act"] == k]):.0f}, mean colour Lab ({am[k][0]:.0f}, {am[k][1]:.0f}, {am[k][2]:.0f})')
    for a_, b_ in ((1, 2), (1, 3), (1, 4), (2, 4)):
        if a_ in am and b_ in am:
            lines.append(f'Delta E act {a_} -> act {b_}: {np.linalg.norm(am[a_]-am[b_]):.1f}  (act 4 minus act 1, b*: {am.get(4, am[a_])[2]-am[1][2]:+.1f} = warmer if positive)' if (a_, b_) == (1, 4) else f'Delta E act {a_} -> act {b_}: {np.linalg.norm(am[a_]-am[b_]):.1f}')
    for k, ln in enumerate(lines):
        d.text((48, yb+k*30), ln, font=C.font(C.SANS, 22), fill=C.INK)
    out.save(B+'/colour-script.jpg', quality=90)
    json.dump(dict(keys=stats, lines=lines), open(OUT+'/colour_script_stats.json', 'w'), indent=1)
    print('\n'.join(lines))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--render', action='store_true'); ap.add_argument('--compose', action='store_true')
    a = ap.parse_args()
    if a.render:
        render()
    if a.compose:
        compose()
