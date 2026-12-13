"""Preflight: nothing is rendered for delivery unless every file of the film is in its final form.

Run from the branch root:  python3 tools/qa/preflight.py
Checks (any failure exits 1):
  1. No PLACEHOLDER marker anywhere under assets/.
  2. Every asset that a unit's direction.json names exists (every frame of a sequence too).
  3. video.json: units in time order, each unit's direction.json present, the audio file present.
  4. The audio mix is newer than its decisions (cues.json, narration.wav, the score stems).
  5. Every direction.json is newer than its author script and common.py (the JSON was rebuilt).
  6. The public repo holds no private link, account address or credential.
"""
import json, os, re, sys, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
fails, notes = [], []

# 1. placeholders
ph = [p for p in glob.glob('assets/**/*', recursive=True) if os.path.basename(p).upper().startswith('PLACEHOLDER')]
if ph: fails.append(f'placeholder markers: {ph}')

# 3. video.json
V = json.load(open('video.json'))
starts = [u['start'] for u in V['units']]
if starts != sorted(starts): fails.append('video.json units are not in time order')
if not os.path.exists(V['audio'] if not V['audio'].startswith('../') else V['audio'][3:]):
    fails.append(f"audio file missing: {V['audio']}")

# 2. assets named by each unit
n_files = 0
for u in V['units']:
    src = u['src']
    if not os.path.exists(src): fails.append(f'missing {src}'); continue
    D = json.load(open(src)); base = os.path.dirname(src)
    for name, a in D['assets'].items():
        p = os.path.normpath(os.path.join(base, a['src']))
        if a.get('kind') == 'sequence':
            pad = a.get('pad', 4)
            for i in range(a['count']):
                q = p.replace('{n}', str(i).zfill(pad)); n_files += 1
                if not os.path.exists(q): fails.append(f"{u['id']}: missing frame {q}"); break
        else:
            n_files += 1
            if not os.path.exists(p): fails.append(f"{u['id']}: missing asset {name} -> {p}")
    # 5. JSON rebuilt after its author script
    au = f"tools/author/{u['id']}.py"
    if os.path.exists(au):
        newest = max(os.path.getmtime(au), os.path.getmtime('tools/author/common.py'), os.path.getmtime('cues.json'))
        if os.path.getmtime(src) < newest - 1: fails.append(f"{src} is older than its author script; re-run {au}")
notes.append(f'{n_files} asset files checked')

# 4. mix newer than its inputs
mix = 'assets/audio/mix.wav'
ins = ['assets/audio/cues.json', 'assets/audio/narration.wav', 'tools/audio/mix.py'] + glob.glob('assets/audio/score/*')
if os.path.exists(mix):
    old = [p for p in ins if os.path.getmtime(p) > os.path.getmtime(mix) + 1]
    if old: fails.append(f'mix.wav is older than {old}; re-run tools/audio/mix.py')

# 6. nothing private in the public repo
pat = re.compile(r'(drive\.google\.com|docs\.google\.com|@[a-z0-9-]+\.[a-z]{2,}\b|api[_-]?key|secret|token=|ghp_[A-Za-z0-9]{20})', re.I)
allow = re.compile(r'noreply@anthropic\.com', re.I)
for p in glob.glob('**/*', recursive=True):
    if p == 'tools/qa/preflight.py': continue
    if os.path.isdir(p) or p.startswith(('assets/', 'renders/')) or not p.endswith(('.md', '.json', '.py', '.js', '.mjs', '.html', '.txt', '.sh')):
        continue
    for k, line in enumerate(open(p, errors='ignore'), 1):
        for m in pat.finditer(line):
            if allow.search(line[max(0, m.start()-20):m.end()+20]): continue
            fails.append(f'{p}:{k}: possible private item "{m.group(0)}"')

for n in notes: print('note:', n)
if fails:
    print('PREFLIGHT FAILED'); [print(' -', f) for f in fails]; sys.exit(1)
print('PREFLIGHT PASSED')
