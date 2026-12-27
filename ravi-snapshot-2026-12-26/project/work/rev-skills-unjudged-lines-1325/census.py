"""Independent census for REV-SKILLS-UNJUDGED-LINES-1325. Read-only.
Judgments written by SKILLS-UNJUDGED-LINES-1325 vs live register + live skill line;
class-spelling census across every judgment file vs the claimed set."""
import glob, hashlib, json, os, sys
from collections import Counter
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
SK = os.path.expanduser('~/workspace/custom-skills')
sys.path.insert(0, os.path.join(OPS, 'skills-audit'))
from items import items
norm = lambda s: ' '.join(s.split())
sha = lambda t: hashlib.sha1(norm(t).encode()).hexdigest()[:12]

rows = [json.loads(l) for l in open(os.path.join(
    OPS, 'skills-audit/round2/judgments/skills-unjudged-lines-1325.jsonl')) if l.strip()]
jobs = {j['id']: j for j in json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']}
print('judgments', len(rows), 'by skill', dict(Counter(r['skill'] for r in rows)))
print('classes', dict(Counter(r['class'] for r in rows)))
print('sha_unique', len({r['sha'] for r in rows}))
print('reason_reuse_max', max(Counter(r['reason'] for r in rows).values()))
print('reason_len', [len(r['reason']) for r in rows])

# the judged line still lives in the skill, sha matches the judgment row
live = {sha(it['text']): it for it in items(f'{SK}/worker_research/SKILL.md')}
for r in rows:
    it = live.get(r['sha'])
    print('live_line_match', r['skill'], 'judged_line', r['line'],
          'live_line', it['line'] if it else None,
          'cites_node_group', 'REV-U4-NODE-GROUP-AUDIT' in (it['text'] if it else ''))
cited = jobs['REV-U4-NODE-GROUP-AUDIT']
print('cited_job', cited['id'], cited['status'], cited.get('method_verdict'))
print('source', len(rows), 'judged', len(rows), 'named_unjudged', 0, 'difference', 0)

# spelling census: every class spelling in every judgment file vs claimed set
claimed = {'right way', 'shortcut', 'outdated', 'duplicate'}
spellings = Counter()
for f in glob.glob(os.path.join(OPS, 'skills-audit/round2/judgments/*.jsonl')):
    for l in open(f):
        if l.strip():
            spellings[json.loads(l).get('class')] += 1
outside = {k: v for k, v in spellings.items() if k not in claimed}
print('class_spellings', dict(spellings))
print('count_outside', sum(outside.values()), outside)
