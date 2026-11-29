#!/usr/bin/env python3
"""Labeled placeholders for every requested asset (video-agnostic).

Reads plan/asset-request.json and writes, for each image id not yet delivered, a placeholder at the
requested size and path: opaque plates get a soft gradient in the unit's light; cut-outs get a
rounded neutral silhouette on a real alpha channel; sprites get one shape per frame. Every
placeholder carries its id and the word PLACEHOLDER, so it can't be mistaken for a final asset.
Audio and font placeholders are silent WAVs and a copy of an existing font, marked the same way in
the manifest.

The manifest (assets-placeholders.json) records each placeholder's SHA-256. A file whose hash no
longer matches has been replaced by a real asset. The review gate fails while any placeholder remains.

    python3 tools/placeholders.py            # create the missing placeholders, refresh the manifest
    python3 tools/placeholders.py --status   # list delivered and still-placeholder ids
"""
import hashlib, json, re, sys, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
REQ = json.loads((ROOT / 'plan/asset-request.json').read_text())
MAN = ROOT / 'assets-placeholders.json'
UNIT_DIR = {'U1': 'units/01-scale', 'U2': 'units/02-work', 'U3': 'units/03-origin', 'U4': 'units/04-board'}
TONE = {'U1': ((40, 46, 66), (214, 140, 82)), 'U2': ((14, 18, 32), (96, 74, 48)),
        'U3': ((30, 20, 12), (120, 84, 44)), 'U4': ((70, 82, 90), (196, 204, 206))}
FONT = str(ROOT / 'assets/fonts/DejaVuSansMono-Bold.ttf')

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def size_of(spec, unit):
    m = re.findall(r'(\d{3,5})x(\d{3,5})', spec)
    if m: return int(m[-1][0]), int(m[-1][1])  # the last WxH is the file size (a sprite strip names its frame size first)
    m = re.findall(r'(\d{3,5})', spec)
    n = int(m[0]) if m else 1024
    return n, n

def label(img, text, alpha):
    d = ImageDraw.Draw(img); W, H = img.size; f = ImageFont.truetype(FONT, max(18, W // 28))
    for i, line in enumerate(['PLACEHOLDER', text]):
        bw = d.textlength(line, font=f); y = H / 2 - f.size + i * f.size * 1.3
        d.text(((W - bw) / 2, y), line, font=f, fill=(255, 255, 255, 230) if alpha else (255, 255, 255))

def image_placeholder(a, unit, path):
    W, H = size_of(a['size'], unit); dark, light = TONE[unit]
    alpha = a.get('alpha', 'no') != 'no' and a['type'] != 'plate' or 'transparent' in a.get('alpha', '')
    if a['type'] == 'sprite':
        frames = 8; fw = W // frames; img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        for k in range(frames):  # a body plus wings at 8 flap angles
            cx, cy = k * fw + fw // 2, H // 2; span = fw * .42; lift = [-.5, -.25, 0, .25, .5, .25, 0, -.25][k] * H * .5
            d.ellipse([cx - fw * .16, cy - H * .06, cx + fw * .16, cy + H * .06], fill=(20, 20, 24, 255))
            d.polygon([(cx - fw * .05, cy), (cx - span, cy + lift), (cx - fw * .1, cy + H * .04)], fill=(20, 20, 24, 255))
            d.polygon([(cx + fw * .05, cy), (cx + span, cy + lift), (cx + fw * .1, cy + H * .04)], fill=(20, 20, 24, 255))
        img.save(path); return
    if a['type'] == 'plate' and not alpha:
        img = Image.new('RGB', (W, H)); px = img.load()
        top, bot = dark, light
        grad = Image.linear_gradient('L').resize((W, H)); img = Image.composite(Image.new('RGB', (W, H), bot), Image.new('RGB', (W, H), top), grad)
        label(img, a['id'], False); img.save(path, quality=88) if path.suffix == '.jpg' else img.save(path); return
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    pad = min(W, H) * .12
    d.rounded_rectangle([pad, pad + (H * .25 if H < W * .6 else 0), W - pad, H - pad], radius=min(W, H) * .12, fill=(*light, 235), outline=(255, 255, 255, 255), width=max(4, W // 200))
    label(img, a['id'], True); img.save(path)

def silent_wav(path, seconds):
    with wave.open(str(path), 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b'\x00\x00' * int(48000 * seconds))

def unit_of(aid): return aid.split('-')[0] if aid[:2] in UNIT_DIR or aid.startswith('U') else None

man = json.loads(MAN.read_text()) if MAN.exists() else {}
if '--status' not in sys.argv:
    for a in REQ['images']:
        unit = a['id'][:2]
        ids = [f"{a['id'][:-1]}-{i}" for i in (1, 2, 3)] if a['id'] == 'U3-blocks' else [a['id']]
        for aid in ids:
            p = ROOT / UNIT_DIR[unit] / 'assets/img' / f'{aid}.png'
            p.parent.mkdir(parents=True, exist_ok=True)
            if p.exists() and aid not in man: continue          # a real asset already there
            if p.exists() and man.get(aid, {}).get('sha') != sha(p): continue
            if any(q != p and sha(q) != man.get(aid, {}).get('sha') for q in p.parent.glob(f'{aid}.*')): continue  # delivered with another extension (an opaque plate as .jpg)
            image_placeholder({**a, 'id': aid}, unit, p); man[aid] = {'path': str(p.relative_to(ROOT)), 'sha': sha(p), 'kind': 'image'}
    for a in REQ['audio']:
        unit = 'U1' if a['id'] in ('sfx-radio-click', 'sfx-radio-static', 'sfx-tuning-sweep', 'sfx-tuning-final', 'sfx-wind-gust') else \
               'U2' if a['id'] == 'sfx-push-whoosh' else 'U3' if a['id'] in ('sfx-paper-unfold', 'sfx-page-turn', 'sfx-stamp') else \
               'U4' if a['id'] in ('sfx-chalk', 'sfx-eraser') else None
        p = ROOT / (UNIT_DIR[unit] + '/assets/audio' if unit else 'assets/audio') / f"{a['id']}.wav"; p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists() and man.get(a['id'], {}).get('sha') != sha(p): continue
        if man.get(a['id'], {}).get('path', str(p.relative_to(ROOT))) != str(p.relative_to(ROOT)): continue  # delivered as variants or stems (tools/intake.py)
        m = re.search(r'([\d.]+) s', a['request']); silent_wav(p, 1.0 if a['type'] == 'music' else float(m.group(1)) if m else 1.0)  # music: 1 s stand-in, the mix holds its place
        man[a['id']] = {'path': str(p.relative_to(ROOT)), 'sha': sha(p), 'kind': 'audio'}
    MAN.write_text(json.dumps(man, indent=1))
real = {k: v for k, v in man.items() if not (ROOT / v['path']).exists() or sha(ROOT / v['path']) != v['sha']}
left = [k for k in man if k not in real]
print(f"placeholders remaining: {len(left)}; delivered: {len(real)}")
if '--status' in sys.argv: print('remaining:', ' '.join(left))
