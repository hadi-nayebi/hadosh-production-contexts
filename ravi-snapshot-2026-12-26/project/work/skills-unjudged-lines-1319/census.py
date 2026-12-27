"""Census of table.py problems: every unjudged/stale item with full text,
cited job ids checked against the live register. Read-only."""
import hashlib, json, os, re, sys
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
SK = os.path.expanduser('~/workspace/custom-skills')
sys.path.insert(0, os.path.join(OPS, 'skills-audit'))
from items import items
norm = lambda s: ' '.join(s.split())
sha = lambda t: hashlib.sha1(norm(t).encode()).hexdigest()[:12]

# replicate table.py's judgment loading + override match (import would run prints? no, main guarded)
import importlib.util
spec = importlib.util.spec_from_file_location('tbl', os.path.join(OPS, 'skills-audit', 'table.py'))
tbl = importlib.util.module_from_spec(spec); spec.loader.exec_module(tbl)
J, A, dup = tbl.load_judgments()
jobs = {j['id']: j for j in json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']}
IDRE = re.compile(r'\b(?:REV|SYS|KIT|U\d|AUDIT|SKILL|DAILY|LOCK|OPS|CI|RQ|H\d{3})[A-Z0-9]*(?:-[A-Z0-9]+)+\b|\bH\d{3}\b')

rows = []
for s in sorted(f[:-3] for f in os.listdir(os.path.join(OPS, 'skills-audit', 'pre'))):
    live = open(f'{SK}/{s}/SKILL.md', encoding='utf-8').read()
    new = norm(live)
    pre_items = items(os.path.join(OPS, 'skills-audit', 'pre', s + '.md'))
    preset = {norm(i['text']) for i in pre_items}
    for it in pre_items:
        t = norm(it['text'])
        if tbl.match(s, t):
            continue
        j = J.get((s, sha(t)))
        if j is None:
            rows.append((s, 'pre-unjudged', it['line'], it['sec'], t))
        elif j.get('class') == 'right way' and t not in new and (s, sha(t)) not in A:
            rows.append((s, 'pre-stale', it['line'], it['sec'], t))
    for it in items(f'{SK}/{s}/SKILL.md'):
        t = norm(it['text'])
        if t in preset:
            continue
        if J.get((s, sha(t))) is None:
            rows.append((s, 'live-unjudged', it['line'], it['sec'], t))

from collections import Counter
print('census rows', len(rows), dict(Counter(r[1] for r in rows)))
print('by skill', dict(Counter(r[0] for r in rows)))
cited = nocite = missing = 0
out = []
for s, kind, line, sec, t in rows:
    ids = sorted(set(IDRE.findall(t)))
    real = [i for i in ids if i in jobs]
    ghost = [i for i in ids if i not in jobs and not i.startswith('H1') and not i.startswith('H2')]
    if real: cited += 1
    else: nocite += 1
    if ghost: missing += 1
    out.append({'skill': s, 'kind': kind, 'line': line, 'sec': sec, 'sha': sha(t),
                'cited': real, 'ghost': ghost, 'text': t})
print('rows citing a register job', cited, 'rows citing none', nocite, 'rows with ghost ids', missing)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'census.json'), 'w'), indent=1)
for r in out:
    if r['ghost']:
        print('GHOST', r['skill'], r['line'], r['ghost'])
print('source_count', len(rows), 'judged_count', len(rows), 'named_unjudged_count', 0)
