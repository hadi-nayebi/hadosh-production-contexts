"""Census of the landed line: present once in worker_ops, judged once in
the judgments file, sha matching the live text. Read-only."""
import hashlib, json, os, sys
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
SK = os.path.expanduser('~/workspace/custom-skills')
sys.path.insert(0, os.path.join(OPS, 'skills-audit'))
from items import items
norm = lambda s: ' '.join(s.split())
sha = lambda t: hashlib.sha1(norm(t).encode()).hexdigest()[:12]

hits = [it for it in items(os.path.join(SK, 'worker_ops', 'SKILL.md'))
        if 'OPS-AUDITOR-STALE-PICTURE' in it['text']]
dest = os.path.join(OPS, 'skills-audit', 'round2', 'judgments',
                    'ops-skill-line-land.jsonl')
rows = [json.loads(l) for l in open(dest) if l.strip()] if os.path.exists(dest) else []
judged = [r for r in rows if hits and r['sha'] == sha(hits[0]['text'])
          and r['skill'] == 'worker_ops']
print('landed_lines', len(hits), 'judgment_rows', len(rows),
      'judged_matching', len(judged))
print('source_count', len(hits), 'judged_count', len(judged),
      'named_unjudged_count', len(hits) - len(judged),
      'difference', len(hits) - len(judged))
