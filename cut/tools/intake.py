#!/usr/bin/env python3
"""Move delivered assets from a staging folder into the cut (asset transfer protocol, AGENTS.md).

Codex uploads assets only to the shared Google Drive folder. Claude downloads them with the Drive
connector into a staging folder, then runs:

    python3 tools/intake.py <staging-dir> [--dry]

For every file whose stem is a requested id (plan/asset-request.json), or a numbered variant of one
(`sfx-chalk-phrase-2` for `sfx-chalk`, `sfx-tuning-sweep-3` for `sfx-tuning-sweep`; music stems such as
`music-r3-keys` for `music-r3`), or a registered
half (`<id>-L.png` + `<id>-R.png`, rejoined side by side pixel for pixel):

- images go to `units/<unit>/assets/img/` with the delivered extension (opaque plates may be .jpg).
  If the extension differs from the placeholder's, the placeholder is removed;
- each image is checked against the request: pixel size, and a real alpha channel where one is asked for;
- audio goes to the unit's `assets/audio/` (music to `assets/audio/`); fonts and licence text to `assets/fonts/`;
- the placeholder manifest is updated so `tools/placeholders.py --status` counts the id as delivered.

It prints one line per file, and a list of check failures. It never overwrites a delivered (non-placeholder)
file with different content unless --replace is given, so a redo is a deliberate act.
"""
import hashlib, json, re, shutil, sys
from pathlib import Path
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REQ = json.loads((ROOT / 'plan/asset-request.json').read_text())
MAN_P = ROOT / 'assets-placeholders.json'
MAN = json.loads(MAN_P.read_text())
UNIT_DIR = {'U1': 'units/01-scale', 'U2': 'units/02-work', 'U3': 'units/03-origin', 'U4': 'units/04-board'}
args = [a for a in sys.argv[1:] if not a.startswith('--')]; DRY = '--dry' in sys.argv; REPLACE = '--replace' in sys.argv
STAGE = Path(args[0])
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
images = {a['id']: a for a in REQ['images']}
if 'U3-blocks' in images: images.update({f'U3-block-{i}': {**images['U3-blocks'], 'id': f'U3-block-{i}'} for i in (1, 2, 3)})
audio = {a['id']: a for a in REQ.get('audio', [])}
fails, log = [], []

def size_of(spec):
    m = re.findall(r'(\d{3,5})x(\d{3,5})', spec)
    if m: return int(m[-1][0]), int(m[-1][1])
    m = re.findall(r'(\d{3,5})', spec); n = int(m[0]) if m else None
    return (n, n) if n else None

def is_placeholder(p, aid): return p.exists() and MAN.get(aid, {}).get('sha') == sha(p)

def place(src, dst, aid, kind):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and not is_placeholder(dst, aid) and sha(dst) != sha(src) and not REPLACE:
        fails.append(f'{aid}: {dst.relative_to(ROOT)} already holds a delivered file; use --replace for a redo'); return False
    for old in dst.parent.glob(f'{aid}.*'):          # a placeholder with another extension
        if old != dst and is_placeholder(old, aid): log.append(f'  remove placeholder {old.relative_to(ROOT)}'); DRY or old.unlink()
    if not DRY:
        im = Image.open(src) if src.suffix.lower() == '.png' else None
        if im is not None and im.mode == 'P' and 'transparency' in im.info:   # palette + tRNS: store as RGBA so every tool sees the alpha
            im.convert('RGBA').save(dst, optimize=True); log.append(f'  {aid}: palette transparency normalised to RGBA')
        else: shutil.copyfile(src, dst)
    MAN[aid] = {**MAN.get(aid, {'sha': None}), 'path': str(dst.relative_to(ROOT)), 'kind': kind}
    log.append(f'{src.name:34s} -> {dst.relative_to(ROOT)}'); return True

NOISE_TYPES = ('static', 'wind', 'sweep', 'tuning', 'whoosh', 'eraser', 'chalk', 'paper', 'page')
def check_audio(aid, p):
    """A7: what the effect actually is. Spectral flatness (0 = a pure tone, 1 = white noise) and the dominant pitch over
    time are printed for every effect; a noise-type effect that measures as a tone is rejected."""
    import wave
    with wave.open(str(p)) as w:
        sr, sw, ch = w.getframerate(), w.getsampwidth(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), dtype={2: np.int16, 4: np.int32}[sw]).astype(float)
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    x /= {2: 32768, 4: 2147483648}[sw]; n = 2048; fl, pk = [], []
    for i in range(0, max(1, len(x) - n), n // 2):
        seg = x[i:i + n]
        if len(seg) < n or np.sqrt(np.mean(seg ** 2)) < 1e-4: continue
        P = np.abs(np.fft.rfft(seg * np.hanning(n))) ** 2 + 1e-14; fl.append(np.exp(np.mean(np.log(P))) / np.mean(P)); pk.append(int(np.argmax(P) * sr / n))
    f = float(np.mean(fl)) if fl else 0.0
    log.append(f'  {aid}: flatness {f:.3f}, dominant Hz {pk[:8]}')
    if any(k in aid for k in NOISE_TYPES) and f < 0.05 and 'music' not in aid:
        fails.append(f'{aid}: a noise-type effect that measures as a tone (flatness {f:.3f}); listen before use, likely a redo (A7)')

def check_image(aid, p):
    a = images[aid]; im = Image.open(p); want = size_of(a.get('size', ''))
    if want and tuple(im.size) != want: fails.append(f'{aid}: size {im.size[0]}x{im.size[1]}, requested {want[0]}x{want[1]}')
    al = str(a.get('alpha', 'no')).lower()
    if al != 'no' and not al.startswith('no'):
        if im.mode == 'P' and 'transparency' in im.info: pass   # palette alpha (tRNS); normalised to RGBA on placement
        elif im.mode not in ('RGBA', 'LA'): fails.append(f'{aid}: alpha requested ("{a.get("alpha")}"), file has none')
        else:
            A = np.asarray(im.convert('RGBA'))[:, :, 3]
            if (A < 10).mean() < 0.02: fails.append(f'{aid}: alpha channel present but almost nothing is transparent')

files = sorted(p for p in STAGE.iterdir() if p.is_file())
halves = {}
for p in files:
    m = re.match(r'(.+)-([LR])$', p.stem)
    if m and m.group(1) in images: halves.setdefault(m.group(1), {})[m.group(2)] = p
for aid, hv in halves.items():
    if set(hv) != {'L', 'R'}: fails.append(f'{aid}: only half {list(hv)} delivered'); continue
    L, R = Image.open(hv['L']), Image.open(hv['R'])
    if L.size[1] != R.size[1] or L.mode != R.mode: fails.append(f'{aid}: halves differ in height or mode'); continue
    J = Image.new(L.mode, (L.size[0] + R.size[0], L.size[1])); J.paste(L, (0, 0)); J.paste(R, (L.size[0], 0))
    out = STAGE / f'{aid}{hv["L"].suffix}'; J.save(out); files.append(out); log.append(f'joined {hv["L"].name} + {hv["R"].name}')
files = [p for p in files if not re.match(r'.+-[LR]$', p.stem) or p.stem[:-2] not in images]

for p in files:
    stem, ext = p.stem, p.suffix.lower()
    if stem in images:
        unit = stem[:2]; dst = ROOT / UNIT_DIR[unit] / 'assets/img' / f'{stem}{ext}'
        check_image(stem, p); place(p, dst, stem, 'image'); continue
    base = max((a for a in audio if stem.startswith(a + '-')), key=len, default=None)  # a variant or stem: sfx-chalk-tap-2, music-r3-keys
    if ext == '.wav' and (stem in audio or base in audio):
        aid = stem if stem in audio else base
        if not stem.startswith('music'): check_audio(stem, p)
        ph = MAN.get(aid, {}).get('path'); folder = (ROOT / ph).parent if ph else ROOT / 'assets/audio'
        dst = folder / f'{stem}.wav'
        if place(p, dst, stem, 'audio') and stem != aid and is_placeholder(folder / f'{aid}.wav', aid):   # a variant: the base placeholder is replaced by its variants
            base_p = folder / f'{aid}.wav'
            if is_placeholder(base_p, aid): log.append(f'  remove placeholder {base_p.relative_to(ROOT)} (delivered as variants)'); DRY or base_p.unlink()
            MAN[aid] = {**MAN.get(aid, {}), 'path': str(dst.relative_to(ROOT)), 'kind': 'audio'}
        continue
    if ext in ('.ttf', '.otf') or stem.upper().startswith('OFL'):
        place(p, ROOT / 'assets/fonts' / p.name, stem, 'font'); continue
    log.append(f'{p.name:34s} (not a requested id; left in staging)')

print('\n'.join(log))
if not DRY: MAN_P.write_text(json.dumps(MAN, indent=1))
print(('\nCHECK FAILURES:\n- ' + '\n- '.join(fails)) if fails else '\nall checks passed')
