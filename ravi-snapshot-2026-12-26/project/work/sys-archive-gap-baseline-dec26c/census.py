"""SYS-ARCHIVE-GAP-BASELINE-DEC26C census. Run from OPS.

For each of the four gap keys: rows by merged canonical key (leading 'new'
novelty token stripped), disposition split, baseline bound at its census,
and the source-fix line present in the builder/reviewer skill. Prints every
count the README quotes; exits 1 naming each unbound piece."""
import collections, json, os, re, sys

OPS = os.getcwd()
def canon(k):
    t = re.sub(r'[^a-z0-9]+', ' ', k.lower()).split()
    if t and t[0] == 'new':
        t = t[1:]
    return ' '.join(t)

KEYS = {
 'audit judge nan measured value passes':
   ('~/workspace/custom-skills/worker_research/SKILL.md', 'NONFINITE'),
 'census near miss objects unnamed':
   ('~/workspace/custom-skills/worker_research/SKILL.md', 'count_outside'),
 'worker research census unseen spelling outside claimed set':
   ('~/workspace/custom-skills/worker_research/SKILL.md', 'unseen-spelling plant'),
 'worker review critical unseen spellings':
   ('~/workspace/custom-skills/worker_review/SKILL.md', 'never prefix'),
}
rows = [json.loads(l) for l in open('review-archive.jsonl') if l.strip()]
base = json.load(open('review-method/gap-baselines.json'))
jobs = {j['id']: j.get('status') for j in json.load(open('jobs.json'))['jobs']}
print('archive rows', len(rows))
problems = []
for key, (skill, marker) in KEYS.items():
    rs = [r for r in rows if isinstance(r.get('repeat_key'), str)
          and canon(r['repeat_key']) == key]
    disp = collections.Counter(r.get('disposition') for r in rs)
    spell = collections.Counter(r['repeat_key'] for r in rs)
    e = base.get(key)
    print(f"{key}: total {len(rs)} dispositions {dict(sorted(disp.items()))} "
          f"spellings {dict(spell)}")
    if e is None:
        problems.append(f'{key}: no baseline')
        continue
    census = sum(1 for r in rs if not isinstance(r.get('t'), str) or r['t'] <= e['t'])
    since = len(rs) - census
    print(f"  baseline t {e['t']} count_at_fix {e['count_at_fix']} census {census} "
          f"since {since} fix_job {e['fix_job']} status {jobs.get(e['fix_job'])}")
    if census != e['count_at_fix']:
        problems.append(f"{key}: count_at_fix {e['count_at_fix']} != census {census}")
    if e['fix_job'] not in jobs:
        problems.append(f"{key}: fix_job {e['fix_job']} not in register")
    if not (isinstance(e.get('evidence'), str) and e['evidence'].strip()):
        problems.append(f'{key}: evidence empty')
    text = open(os.path.expanduser(skill)).read()
    # source-fix marker must sit in the top checklist, not a buried lesson:
    # first occurrence line number printed for the record
    lines = [i + 1 for i, l in enumerate(text.splitlines()) if marker in l]
    print(f"  source marker {marker!r} in {skill} lines {lines[:3]}")
    if not lines or lines[0] > 40:
        problems.append(f'{key}: source marker {marker!r} not in top of {skill} {lines[:3]}')
judged = {i for i, r in enumerate(rows) if isinstance(r.get('repeat_key'), str)
          and canon(r['repeat_key']) in KEYS}
print('judged rows', len(judged), 'other rows', len(rows) - len(judged))
for k in base:
    if canon(k) != k:
        problems.append(f'baseline key {k!r} not canonical (variant not merged)')
print('baseline keys', len(base), sorted(base))
if problems:
    print('CENSUS FAIL')
    for p in problems:
        print(' -', p)
    sys.exit(1)
print('CENSUS PASS: 4 keys x {merged census, baseline bound, source line at skill top}')
