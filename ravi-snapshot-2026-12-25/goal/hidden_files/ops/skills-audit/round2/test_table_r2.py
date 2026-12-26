"""SKILLS-RIGHT-WAY-AUDIT-2 proof: table.py must refuse (exit 1) when any item lacks an explicit judgment,
and on the other vacuous-pass shapes. Runs table.py on a synthetic temp skill set; never touches live files.
Run: python3 round2/test_table_r2.py   (cwd = skills-audit/)"""
import os, sys, json, shutil, subprocess, tempfile, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(os.path.dirname(HERE), 'table.py')
norm = lambda s: ' '.join(s.split())
sha = lambda t: hashlib.sha1(norm(t).encode()).hexdigest()[:12]

PRE = """---
name: zz_test
---
# ZZ test skill

- Measure the real curve before explaining a motion fault; numbers come from the dump file.
- Render only frames that change and splice them into the unit film.
- Keep the background music as one continuous run inside the unit.
"""
LIVE_ADD = "- Planted line nobody judged: copy the value from notes."

def judg(text, cls, reason):
    return {'sha': sha(text), 'set': 'pre', 'line': 0, 'class': cls, 'reason': reason, 'fix': ''}

ITEMS = [l for l in PRE.split('\n') if l.startswith('- ')]
GOOD = [judg(ITEMS[0], 'right way', 'matches measure-dont-guess: values re-derived from the dump, per worker_build rule 1'),
        judg(ITEMS[1], 'outdated', 'predates the 15:29 draft policy: before lock a fix re-draws its chunk, not a splice'),
        judg(ITEMS[2], 'right way', 'Hadi music rule Dec 22: one continuous run per unit, only volume changes')]

def run(case, judgments, live_extra='', applied=None, fix_live=True):
    d = tempfile.mkdtemp(prefix='r2test-')
    try:
        os.makedirs(f'{d}/pre'); os.makedirs(f'{d}/sk/zz_test'); os.makedirs(f'{d}/r2/judgments')
        open(f'{d}/pre/zz_test.md', 'w').write(PRE)
        live = PRE
        if fix_live:
            live = live.replace(ITEMS[1], '- Before lock re-draw only the changed draft chunk; after lock the final queue splices changed frames.')
        open(f'{d}/sk/zz_test/SKILL.md', 'w').write(live + live_extra)
        if judgments is not None:
            with open(f'{d}/r2/judgments/zz_test.a.jsonl', 'w') as f:
                for j in judgments:
                    f.write(json.dumps(j) + '\n')
        if applied is None:
            applied = [{'skill': 'zz_test', 'sha': sha(ITEMS[1]), 'action': 'rewritten to draft policy',
                        'homes': [['zz_test', 're-draw only the changed draft chunk']]}]
        json.dump(applied, open(f'{d}/r2/applied.json', 'w'))
        env = dict(os.environ, SKILLS_AUDIT_R2=f'{d}/r2', SKILLS_AUDIT_SK=f'{d}/sk', SKILLS_AUDIT_PRE=f'{d}/pre', SKILLS_AUDIT_OUT=f'{d}/out.md')
        p = subprocess.run([sys.executable, TABLE], env=env, capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(d)

def main():
    fails = []
    def expect(name, rc_want, needle, *a, **k):
        rc, out = run(name, *a, **k)
        ok = rc == rc_want and (needle in out)
        print(('PASS ' if ok else 'FAIL ') + name, 'rc', rc)
        if not ok:
            fails.append(name); print(out[-800:])
    # the rewritten live line is itself a new item and needs its own judgment
    new_line = '- Before lock re-draw only the changed draft chunk; after lock the final queue splices changed frames.'
    G = GOOD + [dict(judg(new_line, 'right way', 'rewritten line states the 15:29 draft policy and keeps atomic meaning'), set='live-new')]
    expect('reference: every item judged -> writes', 0, 'wrote', G)
    expect('planted unjudged live item -> refuses', 1, 'NO EXPLICIT JUDGMENT', G, live_extra=LIVE_ADD + '\n')
    expect('one pre item unjudged -> refuses', 1, 'NO EXPLICIT JUDGMENT', G[:1] + G[2:])
    expect('no judgments at all -> refuses', 1, 'NO EXPLICIT JUDGMENT', None)
    bad = [dict(j) for j in G]; bad[0]['reason'] = "method rule consistent with the skill's cited professional practice"
    expect('round-1 default reason -> refuses', 1, 'keyword default', bad)
    rep = [dict(j) for j in G]
    for j in rep:
        j['class'] = 'right way'; j['reason'] = 'same generic reason pasted onto every single item here'
    expect('reason reused >2 items -> refuses', 1, 'reason reused', rep)
    expect('outdated with no applied action -> refuses', 1, 'no applied action', G, applied=[])
    expect('outdated left verbatim, no correcting home -> refuses', 1, 'still verbatim', G[:3],
           applied=[{'skill': 'zz_test', 'sha': sha(ITEMS[1]), 'action': 'none', 'homes': []}], fix_live=False)
    uns = [dict(j) for j in G]; uns[0]['class'] = 'unsure'
    expect('unsure class -> refuses', 1, 'no unsure', uns)
    print('ALL PASS' if not fails else f'FAILED {fails}')
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
