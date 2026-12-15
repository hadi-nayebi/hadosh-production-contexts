"""Preflight: run before any render meant for delivery.  python3 tools/qa/preflight.py   (exit 1 on any failure)

  1. assets/manifest.json matches every file's sha256, and every file under assets/ is either in it or a listed source.
  2. video.json and every unit parse; node ids are unique; every beat (where a film has beats) has a why; the film has its grammar and audio.
  3. No on-screen string says 'learn' (the narration may; on-screen claims about the model may not).
  4. Every '@' time in the units resolves against cues.json (the compiler throws on a bad one; checked here by name).
  5. The public repo holds no private link, account address or credential."""
import json, os, re, sys, hashlib, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(ROOT)
SOURCES = {'assets/manifest.json', 'assets/fonts/OFL.txt', 'assets/fonts/OFL-Lora.txt', 'assets/audio/score/pulse.flac', 'assets/voice/Quadrillion-v4-take01-words.json'}   # licences, the score stem this cut leaves out (kept as delivered), and the take's word timings (cues_v4.py builds cues.json from them)
bad = []
m = json.load(open('assets/manifest.json'))['files']
for p, e in m.items():
    if not os.path.exists(p): bad.append(f'missing asset {p}'); continue
    if hashlib.sha256(open(p, 'rb').read()).hexdigest() != e['sha256']: bad.append(f'hash changed {p} (rerun tools/assets/manifest.py if intended)')
for p in glob.glob('assets/**/*', recursive=True):
    if os.path.isfile(p) and p not in m and p not in SOURCES: bad.append(f'unused file in assets/: {p}')
v = json.load(open('video.json')); cues = json.load(open('cues.json'))
words = {L['id']: [re.sub(r'[^a-z0-9ñáéíóúüß]', '', w['w'].lower()) for w in L['words']] for L in cues['lines']}
for b in v.get('beats', []):
    if not b.get('why'): bad.append(f"beat {b['id']} has no why")
for k in ('grammar', 'audio'):
    if k not in v: bad.append(f'video.json has no {k}')
ids = {}
def walk(n, unit):
    if isinstance(n, dict):
        if 'id' in n and 'type' in n:
            if n['id'] in ids: bad.append(f"duplicate id {n['id']} ({unit}, {ids[n['id']]})")
            ids[n['id']] = unit
        for k in ('text', 'word'):
            if isinstance(n.get(k), str) and re.search(r'\blearn', n[k], re.I) and not n.get('texture'): bad.append(f"on-screen 'learn' in {n.get('id')}: {n[k]}")
        for k, x in n.items():
            if isinstance(x, str) and x.startswith('@'):
                mm = re.match(r'^@([A-Za-z][A-Za-z0-9]*)(?:\.([^:#+\-]+?)(?:#(\d+))?)?(?::(start|end))?(?:([+-])(\d*\.?\d+))?$', x)
                if mm and mm.group(1) != 'film':
                    if mm.group(1) not in words: bad.append(f'unknown line in {x}')
                    elif mm.group(2):
                        w = re.sub(r'[^a-z0-9ñáéíóúüß]', '', mm.group(2).lower()); nth = int(mm.group(3) or 1)
                        if words[mm.group(1)].count(w) < nth: bad.append(f'word not found: {x}')
            walk(x, unit)
    elif isinstance(n, list):
        for x in n: walk(x, unit)
walk(v, 'video.json')
for u in v['units']: walk(json.load(open(u['src'])), u['id'])
PRIV = re.compile(r'(drive|docs)\.google\.com/|@(?!anthropic\.com)[a-z0-9.-]+\.(com|life|net|org)\b|ghp_[A-Za-z0-9]{20}|sk-[A-Za-z0-9]{20}', re.I)
for p in glob.glob('**/*', recursive=True):
    if not os.path.isfile(p) or p.startswith(('qa/stills', 'renders')) or p.endswith(('.webp', '.png', '.wav', '.flac', '.ttf', '.mp4', '.jpg', '.pyc')): continue
    try: txt = open(p, encoding='utf-8').read()
    except Exception: continue
    for mm in PRIV.finditer(txt):
        if 'noreply@anthropic.com' in txt[max(0, mm.start()-10):mm.end()+5]: continue
        bad.append(f'private-looking string in {p}: {mm.group(0)}')
print('\n'.join(bad) if bad else 'preflight: pass'); sys.exit(1 if bad else 0)
