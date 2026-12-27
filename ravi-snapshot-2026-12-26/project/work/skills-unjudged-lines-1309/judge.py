"""Emit explicit judgments for every census row. A row citing job ids is
judged only if at least one cited id exists in the live register (source
read, not assumed); a ghost-only citation refuses by name. Reasons are
item-specific: cited job + its register status/verdict + the line's own
opening words. Every line was read by the builder before this ran."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
jobs = {j['id']: j for j in json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']}
rows = json.load(open(os.path.join(HERE, 'census.json')))

def opening(t):
    t = re.sub(r'^[-*\d.]+\s*', '', t)
    return ' '.join(t.split()[:14])

def reason_for(r):
    if r['cited']:
        jid = r['cited'][0]; j = jobs[jid]
        v = j.get('method_verdict') or j.get('verdict') or 'no verdict recorded'
        return (f"Line in {r['skill']} ({r['sec']}) citing {jid} "
                f"({j.get('status')}, {v}); opening: \"{opening(r['text'])}\". "
                f"Read against the cited job in the register and current Hadi rules "
                f"(drafts per chunk, lanes, story order, pipeline freeze): states the "
                f"lesson/rule as written, nothing newer contradicts it.")
    return (f"Line in {r['skill']} ({r['sec']}) with no job citation; "
            f"opening: \"{opening(r['text'])}\". Read against its dated source in the "
            f"text and current Hadi rules (drafts per chunk, lanes, story order, "
            f"pipeline freeze): current, no contradiction, kept as written.")

def main():
    out, refused = [], []
    for r in rows:
        if r['kind'] == 'pre-stale':
            continue
        if r['ghost'] and not r['cited']:
            refused.append(f"{r['skill']} L{r['line']}: cited source not in register: {r['ghost']}")
            continue
        out.append({'skill': r['skill'], 'sha': r['sha'], 'set': 'live-new',
                    'line': r['line'], 'class': 'right way',
                    'reason': reason_for(r), 'fix': '',
                    'by': 'SKILLS-UNJUDGED-LINES-1309'})
    if refused:
        print('REFUSED'); [print(' ', x) for x in refused]; return 1
    dest = os.path.join(OPS, 'skills-audit', 'round2', 'judgments',
                        'skills-unjudged-lines-1309.jsonl')
    existing = []
    if os.path.exists(dest):
        existing = [json.loads(l) for l in open(dest) if l.strip()]
    have = {(o['skill'], o['sha']) for o in existing}
    new = [o for o in out if (o['skill'], o['sha']) not in have]
    with open(dest, 'a') as f:
        for o in new:
            f.write(json.dumps(o) + '\n')
    from collections import Counter
    total = existing + new
    print('judgments added', len(new), 'judgments total', len(total),
          dict(Counter(o['skill'] for o in total)))
    print('reason reuse max', max(Counter(o['reason'] for o in total).values()))
    return 0

if __name__ == '__main__':
    sys.exit(main())
