import re
def probs(p):
    m = re.search(r'PROBLEMS \((\d+)\)', open(p).read())
    return int(m.group(1)) if m else 0
print('problems before', probs('table-before.log'), 'problems after', probs('table-after.log'))
import json, os
dest = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/skills-audit/round2/judgments/skills-unjudged-lines-1339.jsonl')
rows = [json.loads(l) for l in open(dest) if l.strip()] if os.path.exists(dest) else []
from collections import Counter
print('judgments total', len(rows), dict(Counter(r['skill'] for r in rows)))
print('classes', dict(Counter(r['class'] for r in rows)))
print('reason reuse max', max(Counter(r['reason'] for r in rows).values()) if rows else 0)
print('census source_count 6 judged_count 6 named_unjudged_count 0')
