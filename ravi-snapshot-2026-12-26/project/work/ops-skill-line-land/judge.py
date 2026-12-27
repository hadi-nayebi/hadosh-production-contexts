"""Judge the one landed worker_ops line. Refuses by name if the cited job
is absent from the live register or not done right way, so the judgment
cannot be emitted without reading its source."""
import hashlib, json, os, sys
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
SK = os.path.expanduser('~/workspace/custom-skills')
sys.path.insert(0, os.path.join(OPS, 'skills-audit'))
from items import items
norm = lambda s: ' '.join(s.split())
sha = lambda t: hashlib.sha1(norm(t).encode()).hexdigest()[:12]

jobs = {j['id']: j for j in json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']}
src = jobs.get('OPS-AUDITOR-STALE-PICTURE')
if src is None or src.get('status') != 'done' or src.get('method_verdict') != 'right way':
    print('REFUSED: cited job OPS-AUDITOR-STALE-PICTURE not done right way in register')
    sys.exit(1)
rev = jobs.get('REV-OPS-AUDITOR-STALE-PICTURE')
if rev is None or rev.get('status') != 'done' or rev.get('method_verdict') != 'right way':
    print('REFUSED: REV-OPS-AUDITOR-STALE-PICTURE not done right way in register')
    sys.exit(1)

hits = [it for it in items(os.path.join(SK, 'worker_ops', 'SKILL.md'))
        if 'OPS-AUDITOR-STALE-PICTURE' in it['text']]
if len(hits) != 1:
    print('REFUSED: landed line count', len(hits), 'expected exactly one')
    sys.exit(1)
it = hits[0]
reason = ("Line in worker_ops (Lessons) citing OPS-AUDITOR-STALE-PICTURE "
          "(done, right way; review REV-OPS-AUDITOR-STALE-PICTURE done, right way, "
          "whose archive item owned landing this wording). Read against the cited "
          "job and current Hadi rules (lanes never traded, pipeline freeze, "
          "silence is blindness): states the landed drift_check behaviour (lane "
          "rules re-judged at report time, refill before delivery never reports, "
          "unreadable live register named) and scopes it against the older "
          "SYS-MIX-STALE line it extends; nothing newer contradicts it.")
row = {'skill': 'worker_ops', 'sha': sha(it['text']), 'set': 'live-new',
       'line': it['line'], 'class': 'right way', 'reason': reason,
       'fix': '', 'by': 'OPS-SKILL-LINE-LAND'}
dest = os.path.join(OPS, 'skills-audit', 'round2', 'judgments',
                    'ops-skill-line-land.jsonl')
existing = [json.loads(l) for l in open(dest) if l.strip()] if os.path.exists(dest) else []
new = [row] if (row['skill'], row['sha']) not in {(o['skill'], o['sha']) for o in existing} else []
with open(dest, 'a') as f:
    for o in new:
        f.write(json.dumps(o) + '\n')
print('judgments added', len(new), 'judgments total', len(existing) + len(new))
print('line', it['line'], 'sha', row['sha'], 'class right way')
