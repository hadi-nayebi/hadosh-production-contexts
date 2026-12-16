#!/usr/bin/env python3
"""No star loops gate (Hadi 2026-12-15 21:53; rule in ~/AGENTS.md "No star loops / feature creep").

A job must not loop forever: improve -> rerun -> improve -> rerun with no star.
For each open test job this reads git only (git show / git log on FETCH_HEAD of the
sz-jobs mirror; nothing fetched is executed) and refuses:

  (a) BUMPS   more than one type-version bump between two consecutive rounds;
  (b) EVIDENCE a version bump (made after the rule, 21:53 EST) with no `run_evidence:`
              line citing a job_instances/ path or an output diff AND an L×I score >= 9,
              in a file of the bumping commit or in an owner resp / writer spec naming v<N>;
  (c) PIN     a round whose run instance now names a type version or input SHA different
              from the one it carried when first committed (minted);
  (d) CREEP   >= 2 bumps since the job's last round with no new round started
              (the stop signal: the next round runs the same version and still earns its star).

Exit 0 clean, 1 if any (a)/(b)/(c), 2 if only (d). Rounds/attempts come from star_ledger.py.

Usage:
  python3 round_check.py                 # all open jobs, FETCH_HEAD of ~/workspace/section-zero/repo
  python3 round_check.py --job PDF-SEGMENT
  python3 round_check.py --selftest
"""
import os, re, subprocess, sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import star_ledger as SL  # noqa: E402

RULE_AT = datetime(2026, 12, 16, 2, 53, tzinfo=timezone.utc)  # Hadi 21:53 EST
RISK_BAR = 9  # same bar as review findings (owner-first, RISK_BAR=9)
SCORE_RE = re.compile(r'L\s*([1-5])\s*[×xX*]\s*I\s*([1-5])')


# ---------------------------------------------------------------- pure logic
def evidence_ok(line):
    """A run_evidence line counts only if it cites a run and scores >= RISK_BAR."""
    if 'run_evidence:' not in line:
        return False
    if not ('job_instances/' in line or re.search(r'\bdiff\b', line, re.I)):
        return False
    m = SCORE_RE.search(line)
    return bool(m) and int(m.group(1)) * int(m.group(2)) >= RISK_BAR


def round_spans(rounds):
    """Each round -> (start, end, version). Start = first mint/claim of the pair."""
    out = []
    for r in rounds:
        a, b = r['ravi'], r['noema']
        st = min(t for t in (SL.start_of(a), SL.start_of(b)) if t)
        try:
            v = max(int(a['version']), int(b['version']))
        except ValueError:
            v = None
        out.append({'start': st, 'end': r['end'], 'version': v, 'result': r['result'],
                    'runs': (a['instance'], b['instance'])})
    return sorted(out, key=lambda x: x['start'])


def bumps_between(vfirst, t0, t1):
    return sorted(v for v, t in vfirst.items() if t and t0 < t and (t1 is None or t <= t1))


def check_job(typ, attempts, vfirst, evidence, pins, now):
    """vfirst: version -> first time seen; evidence: version -> [lines];
    pins: instance -> {'minted': (version, input), 'now': (version, input)}."""
    out = []
    rounds = round_spans(SL.rounds_for(attempts))
    # (a) consecutive rounds
    for p, q in zip(rounds, rounds[1:]):
        b = bumps_between(vfirst, p['end'], q['start'])
        if len(b) > 1:
            out.append(('a', f"{len(b)} bumps v{b[0]}..v{b[-1]} between round ending "
                             f"{SL.est(p['end'])} and round starting {SL.est(q['start'])}"))
    # (d) current gap
    if rounds:
        last = max(r['end'] for r in rounds)
        b = bumps_between(vfirst, last, None)
        if len(b) >= 2:
            out.append(('d', f"{len(b)} bumps v{b[0]}..v{b[-1]} since last round {SL.est(last)}, "
                             f"no round started: stop bumping, run the current version"))
    # (b) evidence for post-rule bumps (any bump after the first round started)
    first = min((r['start'] for r in rounds), default=None)
    for v, t in sorted(vfirst.items()):
        if t and t >= RULE_AT and first and t > first:
            if not any(evidence_ok(l) for l in evidence.get(v, [])):
                out.append(('b', f"v{v} ({SL.est(t)}) has no run_evidence line with a run cite and L×I>={RISK_BAR}"))
    # (c) pinned version/input
    for r in rounds:
        for inst in r['runs']:
            p = pins.get(inst)
            if p and p['minted'] and p['now'] and p['minted'] != p['now']:
                what = 'version' if p['minted'][0] != p['now'][0] else 'input sha'
                out.append(('c', f"{inst} {what} changed after mint: {p['minted'][0]}->{p['now'][0]}"))
    return out, rounds


# ---------------------------------------------------------------- git io
def git(*args):
    return SL.git(SL.REPO, *args)


_LOG = {}


def path_log(ref, paths):
    """One git log for all paths: path -> [(time, commit)] oldest first (cached)."""
    key = (ref, tuple(paths))
    if key not in _LOG:
        m, h, t = {}, None, None
        for line in git('log', ref, '--format=@@%H %cI', '--name-only', '--', *paths).splitlines():
            if line.startswith('@@'):
                h, t = line[2:].split(' ', 1); t = SL.ts(t)
            elif line.strip():
                m.setdefault(line.strip(), []).append((t, h))
        for v in m.values():
            v.sort()
        _LOG[key] = m
    return _LOG[key]


def load_attempts(ref):
    by = {}
    types = {t for _, t, _ in SL.JOBS}
    for p in git('ls-tree', '--name-only', ref, f'{SL.PREFIX}job_instances/').split():
        if p.endswith('.md') and any(p.split('/')[-1].startswith(t + '-') for t in types):
            a = SL.parse_attempt(SL.front_matter(git('show', f'{ref}:{p}')))
            if a['type'] in types and a['side']:
                by.setdefault(a['type'], []).append(a)
    return by


def version_commits(typ, group, ref):
    path = f'{SL.PREFIX}job_types/{group}/{typ}.md'
    hist = []
    for t, h in path_log(ref, [f'{SL.PREFIX}job_types/{g}/{x}.md' for _, x, g in SL.JOBS]).get(path, []):
        try:
            m = re.search(r'^version:\s*(\d+)', git('show', f'{h}:{path}'), re.M)
        except subprocess.CalledProcessError:
            continue
        if m:
            hist.append((t, int(m.group(1)), h))
    hist.sort()
    first = {}
    for t, v, h in hist:
        first.setdefault(v, (t, h))
    return first


def evidence_lines(typ, vcommits, ref):
    ev = {}
    for v, (t, h) in vcommits.items():
        lines = []
        for f in git('show', '--name-only', '--format=', h).split():
            try:
                lines += [l for l in git('show', f'{h}:{f}').splitlines() if 'run_evidence:' in l]
            except subprocess.CalledProcessError:
                pass
        ev[v] = lines
    # owner resp files and writer specs at head that name the version
    low = typ.lower()
    for p in git('ls-tree', '-r', '--name-only', ref, f'{SL.PREFIX}job_types/_reviews/',
                 f'{SL.PREFIX}job_types/_writer/').split():
        n = p.split('/')[-1]
        if not ((n.startswith(typ + '-') and 'resp' in n) or (low in n.lower() and n.startswith('specs_'))):
            continue
        for l in git('show', f'{ref}:{p}').splitlines():
            if 'run_evidence:' in l:
                for v in map(int, re.findall(r'\bv(\d+)\b', l)):
                    ev.setdefault(v, []).append(l)
    return ev


def pin_of(text):
    a = SL.parse_attempt(SL.front_matter(text))
    return (a['version'], a['input'])


def pins_for(attempts, ref):
    pins = {}
    for a in attempts:
        path = f"{SL.PREFIX}job_instances/{a['instance']}.md"
        hs = path_log(ref, [f'{SL.PREFIX}job_instances/']).get(path, [])
        if not hs:
            continue
        try:
            pins[a['instance']] = {'minted': pin_of(git('show', f'{hs[0][1]}:{path}')),
                                   'now': pin_of(git('show', f'{ref}:{path}'))}
        except subprocess.CalledProcessError:
            pass
    return pins


def main(argv):
    if '--selftest' in argv:
        return selftest()
    ref = argv[argv.index('--ref') + 1] if '--ref' in argv else 'FETCH_HEAD'
    # Pin FETCH_HEAD to a sha once: a parallel fetch landing mid-run mixed
    # heads and crashed ls-tree exit 128 (r-910). SL.git also retries the
    # transient shallow.lock/FETCH_HEAD errors, never a genuine miss.
    ref = SL.pin_ref(SL.REPO, ref)
    only = argv[argv.index('--job') + 1] if '--job' in argv else None
    by = load_attempts(ref)
    worst, now = 0, datetime.now(timezone.utc)
    print(f"round_check @ {git('rev-parse', '--short', ref).strip()}")
    for num, typ, grp in SL.JOBS:
        if only and typ != only:
            continue
        vc = version_commits(typ, grp, ref)
        vfirst = {v: t for v, (t, _) in vc.items()}
        res, rounds = check_job(typ, by.get(typ, []), vfirst, evidence_lines(typ, vc, ref),
                                pins_for(by.get(typ, []), ref), now)
        cur = max(vfirst) if vfirst else '?'
        print(f"job {num} {typ}: v{cur}, {len(rounds)} round(s) "
              f"[{', '.join('v%s:%s' % (r['version'], r['result']) for r in rounds)}]")
        for k, msg in res:
            print(f"  ({k}) {'CREEP' if k == 'd' else 'REFUSE'} {msg}")
            worst = max(worst, 2 if k == 'd' else 3)
        if not res:
            print("  ok")
    return {0: 0, 2: 2, 3: 1}[worst]


# ---------------------------------------------------------------- selftest
def selftest():
    T = SL.ts
    def A(inst, ver, inp, done, rv):
        d = T(done)
        return {'instance': inst, 'side': SL.side_of(inst), 'type': 'T', 'version': ver, 'lifecycle': 'DONE',
                'input': (('in', inp),), 'own_minutes': 1.0, 'minted': d, 'claimed': d, 'done': d,
                'reviews': [{'by': rv, 'verdict': 'yes', 'at': d}]}
    r1 = [A('T-ravi', '1', 'x', '2026-12-16T03:00:00Z', 'noema'), A('T-noema', '1', 'x', '2026-12-16T03:01:00Z', 'ravi')]
    r2 = [A('T-ravi-r2', '2', 'x', '2026-12-16T03:30:00Z', 'noema'), A('T-noema-r2', '2', 'x', '2026-12-16T03:31:00Z', 'ravi')]
    r2b = [A('T-ravi-r2', '3', 'x', '2026-12-16T03:30:00Z', 'noema'), A('T-noema-r2', '3', 'x', '2026-12-16T03:31:00Z', 'ravi')]
    good = 'run_evidence: job_instances/T-ravi/out.json vs T-noema diverged on unit L4×I4=16 (v2)'
    cases, fails = [], 0
    def chk(name, got, want):
        nonlocal fails
        ok = got == want
        fails += not ok
        cases.append(f"{'PASS' if ok else 'FAIL'} {name}: got {got} want {want}")
    kinds = lambda res: sorted({k for k, _ in res[0]})
    now = T('2026-12-16T04:00:00Z')
    chk('one bump with evidence between rounds -> clean',
        kinds(check_job('T', r1 + r2, {1: T('2026-12-16T02:00:00Z'), 2: T('2026-12-16T03:10:00Z')}, {2: [good]}, {}, now)), [])
    chk('two bumps between rounds -> (a)',
        kinds(check_job('T', r1 + r2b, {1: T('2026-12-16T02:00:00Z'), 2: T('2026-12-16T03:10:00Z'), 3: T('2026-12-16T03:20:00Z')},
                        {2: [good], 3: [good.replace('v2', 'v3')]}, {}, now)), ['a'])
    chk('two bumps since last round, none started -> (d) only',
        kinds(check_job('T', r1, {1: T('2026-12-16T02:00:00Z'), 2: T('2026-12-16T03:10:00Z'), 3: T('2026-12-16T03:20:00Z')},
                        {2: [good], 3: [good]}, {}, now)), ['d'])
    chk('one bump since last round -> clean (no creep yet)',
        kinds(check_job('T', r1, {1: T('2026-12-16T02:00:00Z'), 2: T('2026-12-16T03:10:00Z')}, {2: [good]}, {}, now)), [])
    chk('post-rule bump with no evidence -> (b)',
        kinds(check_job('T', r1, {1: T('2026-12-16T02:00:00Z'), 2: T('2026-12-16T03:10:00Z')}, {}, {}, now)), ['b'])
    chk('pre-rule bump with no evidence -> grandfathered',
        kinds(check_job('T', [A('T-ravi', '1', 'x', '2026-12-16T01:00:00Z', 'noema'), A('T-noema', '1', 'x', '2026-12-16T01:01:00Z', 'ravi')],
                        {1: T('2026-12-16T00:00:00Z'), 2: T('2026-12-16T02:00:00Z')}, {}, {}, now)), [])
    chk('evidence without run cite refused', evidence_ok('run_evidence: looks nicer L4×I4=16'), False)
    chk('evidence below bar refused', evidence_ok('run_evidence: job_instances/T-ravi/x L2×I4=8'), False)
    chk('evidence with output diff + 3x3 counts', evidence_ok('run_evidence: output diff ravi vs noema segment 2 L3xI3=9'), True)
    chk('evidence without score refused', evidence_ok('run_evidence: job_instances/T-ravi/x'), False)
    pins = {'T-ravi': {'minted': ('1', (('in', 'x'),)), 'now': ('2', (('in', 'x'),))}}
    res = check_job('T', r1, {1: T('2026-12-16T02:00:00Z')}, {}, pins, now)
    chk('version changed after mint -> (c)', kinds(res), ['c'])
    pins = {'T-noema': {'minted': ('1', (('in', 'x'),)), 'now': ('1', (('in', 'y'),))}}
    res = check_job('T', r1, {1: T('2026-12-16T02:00:00Z')}, {}, pins, now)
    chk('input sha changed after mint -> (c) input', [m for _, m in res[0]][0].split()[1:3], ['input', 'sha'])
    chk('no rounds yet -> nothing to judge', kinds(check_job('T', [], {1: T('2026-12-16T02:00:00Z'), 2: T('2026-12-16T03:00:00Z')}, {}, {}, now)), [])
    # fetch-race wiring: pin_ref resolves through the retrying git()
    real_run = SL._run_git
    class R:
        returncode, stdout, stderr = 0, 'abc123\n', ''
    SL._run_git = lambda repo, args: R()
    chk('pin_ref resolves FETCH_HEAD to a sha', SL.pin_ref('.', 'FETCH_HEAD'), 'abc123')
    SL._run_git = real_run
    print('\n'.join(cases))
    print(f"selftest {len(cases) - fails}/{len(cases)}")
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
