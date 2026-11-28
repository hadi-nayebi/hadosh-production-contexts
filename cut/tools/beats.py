#!/usr/bin/env python3
"""Beat sheet from the real voice track (video-agnostic).

Reads every voice clip (bus "voice" or "agents") from video.json -> units/*/unit.json,
and a script file giving each clip's spoken text, then measures from the audio:
  - speech span (first/last voiced frame) in clip-local seconds
  - phrase segments, split at pauses >= --pause seconds
  - syllable nuclei (intensity peaks with a >= 2 dB dip on both sides; De Jong & Wempe 2009)
  - word onsets, by assigning each word's syllable count to the measured nuclei in order
    (proportional fallback when the counts disagree; the mismatch is reported per phrase)

Usage:
    python3 tools/beats.py script.json out.json [--pause 0.12] [--take ID=path ...]

--take measures a new take for clip ID from the given WAV (whole file), instead of the clip's
current source in the unit JSON.

script.json: {"L01": "three point two quadrillion tokens ...", ...}  (spoken forms, not display text)
All times are clip-local seconds (0 = the clip's "from" point), so the plan can place clips freely.
"""
import json, re, sys, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
script = json.loads(Path(args[0]).read_text())
out_path = Path(args[1])
PAUSE = float(args[args.index('--pause') + 1]) if '--pause' in args else 0.12
TAKES = dict(args[i + 1].split('=', 1) for i, a in enumerate(args) if a == '--take')
HOP = 0.01

def read(path):
    w = wave.open(str(path)); sr = w.getframerate(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr

def syllables(word):
    w = re.sub(r'[^a-z]', '', word.lower())
    if not w: return 0
    groups = re.findall(r'[aeiouy]+', w)
    n = len(groups)
    if w.endswith('e') and not w.endswith(('le', 'ee', 'ye')) and n > 1: n -= 1
    if w.endswith(('ion', 'ia', 'io')) and len(w) > 4: n += 0
    return max(1, n)

def envelope(x, sr):
    h = int(HOP * sr); win = int(0.03 * sr)
    pad = np.pad(x, (win // 2, win // 2))
    e = np.array([np.sqrt(np.mean(pad[i:i + win] ** 2)) for i in range(0, len(x), h)])
    return 20 * np.log10(e + 1e-9)

def nuclei(db, gate):
    peaks = []
    for i in range(1, len(db) - 1):
        if db[i] < gate or db[i] < db[i - 1] or db[i] < db[i + 1]: continue
        peaks.append(i)
    keep = []
    for p in peaks:                       # require a >= 2 dB dip between consecutive kept peaks
        if keep and p - keep[-1] < 8:     # closer than 80 ms: keep the louder
            if db[p] > db[keep[-1]]: keep[-1] = p
            continue
        if keep and db[keep[-1]:p + 1].min() > min(db[keep[-1]], db[p]) - 2:
            if db[p] > db[keep[-1]]: keep[-1] = p
            continue
        keep.append(p)
    return keep

clips = []
video = json.loads((ROOT / 'video.json').read_text())
for ref in video['units']:
    unit_path = ROOT / ref['src']; u = json.loads(unit_path.read_text())
    for c in u['audio']:
        if c['bus'] in ('voice', 'agents'): clips.append((ref['id'], unit_path.parent, c))

result = {"_about": "Measured from the voice WAVs by tools/beats.py. Times are clip-local seconds (0 = the clip's 'from').",
          "pauseThreshold": PAUSE, "clips": {}}
for unit, base, c in clips:
    if c['id'] in TAKES: c = {**c, 'asset': str((ROOT / TAKES[c['id']]).relative_to(base, walk_up=True)) if False else None, 'from': None, 'to': None, '_path': ROOT / TAKES[c['id']]}
    x, sr = read(c.get('_path') or base / c['asset'])
    a = int((c.get('from') or 0) * sr); b = int(c['to'] * sr) if c.get('to') else len(x)
    x = x[a:b]; db = envelope(x, sr)
    gate = max(db.max() - 30, -45)
    voiced = db > gate
    idx = np.where(voiced)[0]
    if not len(idx): continue
    # phrases: voiced runs separated by gaps >= PAUSE
    runs, s, last = [], idx[0], idx[0]
    for i in idx[1:]:
        if (i - last) * HOP >= PAUSE: runs.append((s, last)); s = i
        last = i
    runs.append((s, last))
    words = script.get(c['id'], '').split()
    nuc = nuclei(db, gate + 6)
    # assign words to nuclei in order across the whole clip
    need = [syllables(w) for w in words]
    total = sum(need) or 1
    onsets = []
    if nuc:
        k = 0
        for w, n in zip(words, need):
            j = min(int(round(k * len(nuc) / total)), len(nuc) - 1)
            # word onset = start of the voiced run containing the nucleus, or the dip before it
            p = nuc[j]; q = p
            while q > 0 and db[q - 1] < db[q] and voiced[q - 1]: q -= 1
            onsets.append({"word": w, "t": round(q * HOP, 2), "syllables": n})
            k += n
    result["clips"][c['id']] = {
        "unit": unit, "asset": str(c['_path'].relative_to(ROOT)) if c.get('_path') else c['asset'], "from": c.get('from'), "to": c.get('to'),
        "speech": [round(idx[0] * HOP, 2), round((idx[-1] + 1) * HOP, 2)],
        "phrases": [[round(r0 * HOP, 2), round((r1 + 1) * HOP, 2)] for r0, r1 in runs],
        "syllablesMeasured": len(nuc), "syllablesInScript": total,
        "words": onsets}
out_path.write_text(json.dumps(result, indent=1))
for k, v in result["clips"].items():
    print(f"{k:4s} speech {v['speech'][0]:5.2f}-{v['speech'][1]:5.2f}  phrases {len(v['phrases'])}  syll {v['syllablesMeasured']}/{v['syllablesInScript']}")
