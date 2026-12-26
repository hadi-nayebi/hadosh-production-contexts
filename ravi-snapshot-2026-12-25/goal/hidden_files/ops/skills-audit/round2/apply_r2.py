"""Apply round-2 fixes from judgments to the live skills (SKILLS-RIGHT-WAY-AUDIT-2).
Re-reads each live file right before each write; every edit must hit exactly one item span.
Writes round2/applied.json (skill, sha, action, homes) and round2/judgments/ravi.fixes.jsonl entries for the new lines.
Usage: python3 apply_r2.py [--dry] [skill ...]"""
import os, re, sys, json, glob, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.expanduser('~/workspace/custom-skills')
norm = lambda s: ' '.join(s.split())
sha = lambda t: hashlib.sha1(norm(t).encode()).hexdigest()[:12]
BUL = re.compile(r'^\s*([-*]|\d+\.)\s')

# already rewritten by hand before the judges finished (the five named lines); value = phrase now in live
DONE_BY_HAND = {
    'blender_film_atomic_changes': 'before lock, re-draw only the changed draft chunk (every 3rd frame, 512x288, samples 1)',
    'worker_build': 'updated to the RENDER POLICY (Hadi 15:29/16:31) and Blender-never-waits-on-code-tests (Hadi 21:19)',
    'worker_ops': 'the render touches only what changed at the unit\'s stage (RENDER POLICY, Hadi 15:29/16:31)',
    'worker_review#52': 'A "provisional" delivery is a first draft to Hadi and is not allowed',
    'worker_review#30': 'this classify/normalize form is the current Dec 25, 2026 U1-ENC-TAGS rule',
}
# judge proposals overruled by Ravi (kept / changed), with reason
OVERRULE = {}
# merges: duplicate removed after appending a phrase to its home line (home line prefix, appended text)
MERGE = {
    ('worker_ops', '2431edc21150'): ('- Minimum three workers needs a ready queue behind them;', ' Size those jobs past one interval, with a refill behind each: two two-minute jobs meet the count and lose it in the same interval (Dec 23, 2026 dashboard; merged SKILLS-RIGHT-WAY-AUDIT-2).'),
    ('worker_ops', 'b8f3afd102de'): ('- Test renders of the dashboard go to a scratch output that writes no snapshot', ' Live runs write snapshots: six test snapshots once evicted six real dashboards from the last-10 PDF (Dec 24, 2026; merged SKILLS-RIGHT-WAY-AUDIT-2).'),
}

def spans(lines):
    out = []; cur = None; i = 0
    if lines and lines[0].strip() == '---':
        i = lines.index('---', 1) + 1
    for n in range(i, len(lines)):
        l = lines[n]
        if l.startswith('#') or not l.strip():
            cur = None; continue
        if BUL.match(l) and not l.startswith('  '):
            cur = [n, n]; out.append(cur)
        elif cur is not None and (l.startswith('  ') or not BUL.match(l)):
            cur[1] = n
        else:
            cur = [n, n]; out.append(cur)
    return [(a, b, norm(' '.join(x.strip() for x in lines[a:b + 1]))) for a, b in out]

def locate(lines, text):
    sp = spans(lines)
    hit = [s for s in sp if s[2] == text]
    if not hit:
        hit = [s for s in sp if s[2].startswith(text[:120])]
    return hit

def prefix_of(text):
    m = re.match(r'^(\s*(?:[-*]|\d+\.)\s)', text)
    return m.group(1) if m else ''

def main():
    dry = '--dry' in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    items = {}
    for f in glob.glob(os.path.join(HERE, 'items', '*.json')):
        s = os.path.basename(f)[:-5]
        for it in json.load(open(f)):
            items[(s, it['sha'])] = it
    ap = os.path.join(HERE, 'applied.json')
    applied = {(r['skill'], r['sha']): r for r in (json.load(open(ap)) if os.path.exists(ap) else [])}
    newj = []
    for f in sorted(glob.glob(os.path.join(HERE, 'judgments', '*.a.jsonl')) + sorted(glob.glob(os.path.join(HERE, 'judgments', '*.b.jsonl')))):
        s = os.path.basename(f).split('.')[0]
        if only and s not in only:
            continue
        for l in open(f):
            j = json.loads(l)
            if j['class'] == 'right way' or (s, j['sha']) in applied:
                continue
            it = items[(s, j['sha'])]; t = it['text']
            p = os.path.join(SK, s, 'SKILL.md')
            lines = open(p, encoding='utf-8').read().split('\n')
            hit = locate(lines, t)
            key = None
            forced = f'{s}#{j["line"]}' in DONE_BY_HAND
            if forced or not hit:
                for k, ph in DONE_BY_HAND.items():
                    if k.split('#')[0] == s and (('#' not in k) or k.endswith('#' + str(j['line']))) and norm(ph) in norm('\n'.join(lines)):
                        key = k
                if key:
                    applied[(s, j['sha'])] = dict(skill=s, sha=j['sha'], action='rewritten by hand (one of the five named lines) to the draft/chunk policy', homes=[[s, DONE_BY_HAND[key]]])
                    print('hand-done', s, j['line']); continue
                print('NOT FOUND', s, j['line'], t[:90]); continue
            if len(hit) != 1:
                print('AMBIGUOUS', s, j['line'], len(hit)); continue
            a, b, cur = hit[0]
            fix = j['fix'].strip()
            if fix.startswith('OWNER SKILL-CHECKS-IN-SKILLS-2:'):
                applied[(s, j['sha'])] = dict(skill=s, sha=j['sha'], action='handed to SKILL-CHECKS-IN-SKILLS-2 (owner of Checks by job type); proposed fix: ' + fix[31:].strip()[:200], homes=[], handed_to='SKILL-CHECKS-IN-SKILLS-2', proposed_fix=fix[31:].strip())
                print('handed', s, j['line']); continue
            if j['class'] == 'duplicate' or fix.lower().startswith('remove') or (s, j['sha']) in MERGE or fix.endswith('remove') or 'Then remove' in fix or "and remove this line" in fix:
                mg = MERGE.get((s, j['sha']))
                action = 'removed (duplicate); home: ' + fix[:160]
                homes = []
                if mg and mg[0]:
                    hh = [i for i, x in enumerate(lines) if x.startswith(mg[0])]
                    assert len(hh) == 1, mg[0]
                    if mg[1].strip() not in lines[hh[0]]:
                        lines[hh[0]] = lines[hh[0]].rstrip() + mg[1]
                    homes = [[s, mg[1].strip()[:60]]]
                    action = 'merged into its home line, then removed'
                del lines[a:b + 1]
                if 0 < a < len(lines) and lines[a - 1].strip() == '' and a < len(lines) and lines[a].strip() == '':
                    del lines[a]
                newtext = None
            else:
                pre = prefix_of(cur)
                body = fix
                if not prefix_of(body):
                    tag = re.match(r'^(?:[-*]|\d+\.)\s+(\([A-Z][^)]{2,80}\))', cur)
                    if tag and tag.group(1).split(',')[0].strip('(') not in body:
                        body = tag.group(1) + ' ' + body
                    body = pre + body
                lines[a:b + 1] = [body]
                newtext = norm(body)
                action = 'rewritten to the judge\'s fix (round 2)'
                homes = [[s, newtext[:80]]]
            applied[(s, j['sha'])] = dict(skill=s, sha=j['sha'], action=action, homes=homes)
            if newtext:
                newj.append(dict(skill=s, sha=sha(newtext), set='live-new', line=a + 1, **{'class': 'right way'},
                                 reason=f'round-2 rewrite of {s} L{j["line"]} ({j["class"]}); now states the current rule: ' + j['reason'][:150], fix=''))
            if not dry:
                open(p, 'w', encoding='utf-8').write('\n'.join(lines))
            print('applied', s, j['line'], j['class'], action[:60])
    if not dry:
        json.dump(list(applied.values()), open(ap, 'w'), indent=1)
        with open(os.path.join(HERE, 'judgments', 'ravi.fixes.jsonl'), 'a') as f:
            for x in newj:
                f.write(json.dumps(x) + '\n')
    print('applied total', len(applied), 'new judgments', len(newj))

if __name__ == '__main__':
    main()
