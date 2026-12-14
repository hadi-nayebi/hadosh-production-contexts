#!/usr/bin/env python3
"""Measure audio assets (generic): exact duration and the audible speech span of each file.

  dur_s     file duration in seconds (decoded sample count / rate)
  speech_s  [first, last] audible second inside the file: 10 ms RMS windows above THRESH_DB (default -50 dBFS)

These are properties of the FILE (like its sha256), never film time. The scene sequence resolver uses
speech_s[0] as the sync point of a narration take (every voice mode shares one onset), and the validator
uses [onset, end] spans to prove narration never overlaps. Results are cached by sha256 in a sidecar.
usage: audio_meta.py <root.json> --write   (store dur_s/speech_s/sha256 on every clip asset)
       audio_meta.py <scene_dir> <asset_src> [...]  (prints JSON)   |  as module: measure(path) -> dict
"""
import subprocess, sys, json, hashlib, os
import numpy as np
THRESH_DB = -50.0; WIN = 0.010; SR = 48000
_cache_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.audio_meta_cache.json')
try: _cache = json.load(open(_cache_path))
except Exception: _cache = {}
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def measure(path):
    k = sha(path)
    if k in _cache: return _cache[k]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    n = int(SR * WIN); m = len(x) // n
    rms = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(axis=1) + 1e-20) if m else np.zeros(0)
    db = 20 * np.log10(rms)
    on = np.nonzero(db > THRESH_DB)[0]
    r = {'dur_s': round(len(x) / SR, 6),
         'speech_s': [round(on[0] * WIN, 3), round(min(len(x) / SR, (on[-1] + 1) * WIN), 3)] if len(on) else None,
         'sha256': k}
    _cache[k] = r
    return r
def save():
    json.dump(_cache, open(_cache_path, 'w'), indent=0)
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[2] == '--write':
    sys.exit(write_root(sys.argv[1]))
if __name__ == '__main__':
    d = sys.argv[1]; out = {}
    for s in sys.argv[2:]: out[s] = measure(os.path.join(d, s))
    save(); print(json.dumps(out, indent=1))

def write_root(root_p):
    """Measure every asset a clip uses and store dur_s/speech_s/sha256 in its defining fragment."""
    import glob
    SC = os.path.dirname(os.path.abspath(root_p))
    files = [root_p] + sorted(glob.glob(os.path.join(SC, 'section-zero/*.json')))
    docs = {}
    for p in files:
        txt = open(p).read()
        ind = (len(txt.split('\n')[1]) - len(txt.split('\n')[1].lstrip())) if '\n' in txt else 1
        docs[p] = [json.loads(txt), ind or 1, txt.endswith('\n')]
    used = set()
    for p, (d, _, _) in docs.items():
        for run in (d.get('audio_runs') or {}).values():
            for c in run:
                used.add(c['asset'])
                for v in (c.get('voices') or {}).values():
                    if v:
                        used.add(v if isinstance(v, str) else v['asset'])
    changed = 0
    for p, (d, ind, nl) in docs.items():
        dirty = False
        for aid, a in (d.get('assets') or {}).items():
            if aid in used and isinstance(a, dict) and 'src' in a:
                m = measure(os.path.join(SC, a['src']))
                if (a.get('dur_s'), a.get('speech_s'), a.get('sha256')) != (m['dur_s'], m['speech_s'], m['sha256']):
                    a['dur_s'], a['speech_s'], a['sha256'] = m['dur_s'], m['speech_s'], m['sha256']
                    dirty = True; changed += 1
        if dirty:
            open(p, 'w').write(json.dumps(d, indent=ind, ensure_ascii=False) + ('\n' if nl else ''))
    save()
    print(f'audio_meta: {changed} asset(s) updated, {len(used)} used')
    return 0
