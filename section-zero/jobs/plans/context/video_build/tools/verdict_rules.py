#!/usr/bin/env python3
"""Verdict rules shared by the beat counter (vb_status.py) and the live publish gate (live_promote.py).

Waiver hole (root cause 2026-12-20, ~/workspace/scratch/u5-rootcause/ROOTCAUSE.md): independent review RV-B2c FAILED
U5 B051/B052/B052.1/B053; coordinator U56-COORD re-reviewed them PASS "under current precedent" (a structural note,
not a fix) and, because counters took the latest verdict, they went live. Same class: the 03:37 live publish went out
with U4-UNIT-SR2 FAIL still the unit state in STATUS.json.

RULE R-PASS-CITES-FAIL. For one subject (a beat, a unit's SCENE verdicts, or the UNIT verdict):
  1. the latest verdict must be PASS (a latest FAIL refuses);
  2. if any FAIL precedes that PASS, the PASS section must
     a. cite the FAIL it overturns: its verdict id (e.g. U4-UNIT-SR2), its reviewer/job id (e.g. RV-B2c), or the
        FAIL file stem, and
     b. say what was fixed: a line `fixed_findings:` / `fixes_fail:` / `fix reviewed:` / `blocker(s) cleared`, and
     c. not waive: "under (current) precedent", "waive(d)/waiver", "structural note", "not a beat-picture fail"
        refuse outright.
A PASS breaking (2) is UNCITED and counts as nothing; the FAIL stands.

Sources read: plans verdict files U<n>-<subject>[-R<k>|-SR<k>].md (sections '# Verdict <id> — PASS|FAIL'),
<SUBJECT>.RAVI-FAIL.md files (FAIL), review-line BEAT-<beat>.json and SCENE-U<n>.json / UNIT-U<n>.json
(verdict/reviewed_est/reviewer). A review-line time with no date sorts earliest, so a dated plans
verdict supersedes it and an undated PASS never overturns a dated FAIL.
usage: verdict_rules.py unit U4 [--vd DIR] [--rl DIR]   |   verdict_rules.py --selftest
"""
import glob, json, os, re, sys, tempfile

VD = os.environ.get('VB_VERDICTS_DIR', os.path.expanduser(
    '~/workspace/section-zero/polish/plans/context/video_build/verdicts/'))
RL = os.environ.get('VB_REVIEW_LINE_DIR', os.path.expanduser(
    '~/workspace/goals/section-zero-polish-through-language-space/hidden_files/review_line/verdicts/'))

# Sections: '# Verdict <id> — PASS|FAIL', '# BEAT-… — PASS|FAIL', and appended
# re-review rounds '## Re-review round N … — PASS|FAIL (date)' (U8-B079.6 /
# B082.4, 2026-12-20: round-4 PASS appended in that form was invisible here,
# so only the round-1 FAIL section existed). 'Waiver-hole' / 'no waiver' /
# 'not waived' name the rule or deny it; they are not waiver language.
SECTION_RE = re.compile(
    r'^#{1,2} (?:Verdict (?P<vid>\S+)|(?P<beat>BEAT-B[\d.]+|SCENE-U\d+|UNIT-U\d+)'
    r'|(?P<rr>Re-review\b.*?)) \u2014 (?P<verdict>PASS|FAIL)\b(?P<rest>.*)$', re.M)
FIXED_RE = re.compile(r'fixed[_ ]findings\s*:|fixes[_ ]fail\s*:|fix(es)? reviewed\s*:|blockers? (were |was |is )?cleared', re.I)
WAIVE_RE = re.compile(r'under (current )?precedent|(?<!no )(?<!not )(?<!non-)\bwaive[ds]?\b|(?<!no )(?<!not )(?<!non-)\bwaiver\b(?![-\s]hole)|structural note|not a beat-picture fail', re.I)
FILE_RE = re.compile(r'^(U\d+)-(B[\d.]+|SCENE|UNIT|scene|unit)(?:-S?R\d+)?\.md$')
RAVI_RE = re.compile(r'^(BEAT-(B[\d.]+)|SCENE-(U\d+)|UNIT-(U\d+))\.RAVI-FAIL\.md$')


def _when(s):
    m = re.search(r'(\d{4}-\d{2}-\d{2})[ T]~?(\d{2}:\d{2})', s or '')
    return f"{m.group(1)} {m.group(2)}" if m else ''


def sections(text):
    """[(at, verdict, vid, body, reviewer)] for every verdict section in a verdict file."""
    heads = list(SECTION_RE.finditer(text))
    out = []
    for i, h in enumerate(heads):
        body = text[h.start():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        at = _when((re.search(r'reviewed_at: (.+)', body) or [None, ''])[1]) or _when(h.group('rest'))
        vid = h.group('vid') or h.group('beat') or 're-review'
        rv = (re.search(r'reviewer: *(.+)', body) or [None, ''])[1]
        rv += ' ' + ' '.join(re.findall(r'\b(RV-[A-Za-z0-9]+|U\d+-COORD|session [0-9a-f]{8})', body[:400]))
        out.append((at, h.group('verdict'), vid, body, rv.strip()))
    return out


def collect(vd=VD, rl=RL):
    """{(unit, subject): [(at, verdict, vid, body, reviewer, src)]} subject = beat id | 'SCENE' | 'UNIT'."""
    ev, beat_unit = {}, {}
    for f in sorted(glob.glob(os.path.join(vd, '*.md'))):
        b = os.path.basename(f)
        m = FILE_RE.match(b)
        if not m:
            continue
        unit, subj = m.group(1), m.group(2).upper() if m.group(2).lower() in ('scene', 'unit') else m.group(2)
        if subj.startswith('B'):
            beat_unit[subj] = unit
        for s in sections(open(f, errors='replace').read()):
            ev.setdefault((unit, subj), []).append(s + (b,))
    for f in sorted(glob.glob(os.path.join(vd, '*.RAVI-FAIL.md'))):
        b = os.path.basename(f)
        m = RAVI_RE.match(b)
        if not m:
            continue
        t = open(f, errors='replace').read()
        at = _when(t[:300]) or ''
        if m.group(2):
            key = (beat_unit.get(m.group(2)), m.group(2))
        elif m.group(3):
            key = (m.group(3), 'SCENE')
        else:
            key = (m.group(4), 'UNIT')
        if key[0]:
            ev.setdefault(key, []).append((at, 'FAIL', b[:-3], t, (re.search(r'\((RV-[A-Za-z0-9]+)', t) or [None, ''])[1], b))
    for f in sorted(glob.glob(os.path.join(rl, 'BEAT-*.json'))):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        beat = (d.get('job') or os.path.basename(f)[:-5]).replace('BEAT-', '')
        unit = beat_unit.get(beat)
        if not unit or d.get('verdict') not in ('PASS', 'FAIL'):
            continue
        body = json.dumps(d)
        ev.setdefault((unit, beat), []).append((_when(d.get('reviewed_est')), d['verdict'], d.get('job') or beat, body,
                                                str(d.get('reviewer') or ''), os.path.basename(f)))
    # review-line scene/unit verdicts (SCENE-U8 container PASS / UNIT-U8 FAIL live only here;
    # without them vb_status scene/unit flags came from job JSON, A-1628 follow-up)
    for f in sorted(glob.glob(os.path.join(rl, 'SCENE-U*.json')) + glob.glob(os.path.join(rl, 'UNIT-U*.json'))):
        m = re.match(r'(SCENE|UNIT)-(U\d+)\.json$', os.path.basename(f))
        if not m:
            continue
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if d.get('verdict') not in ('PASS', 'FAIL'):
            continue
        subj, unit = m.group(1), m.group(2)
        ev.setdefault((unit, subj), []).append((_when(d.get('reviewed_est')), d['verdict'],
                                                d.get('job') or f'{subj}-{unit}', json.dumps(d),
                                                str(d.get('reviewer') or ''), os.path.basename(f)))
    for k in ev:
        ev[k].sort(key=lambda x: x[0])
    return ev


def judge(entries):
    """(state, reason) for one subject's time-ordered entries. state in PASS | FAIL | UNCITED | NONE."""
    if not entries:
        return 'NONE', 'no verdict'
    at, v, vid, body, rv, src = entries[-1]
    if v == 'FAIL':
        return 'FAIL', f'latest verdict {vid} ({at}) is FAIL [{src}]'
    fails = [e for e in entries[:-1] if e[1] == 'FAIL' and e[0] <= at]
    if WAIVE_RE.search(body):
        return 'UNCITED', f'PASS {vid} ({at}) waives instead of fixing ("{WAIVE_RE.search(body).group(0)}") [{src}]'
    if not fails:
        return 'PASS', f'{vid} ({at})'
    last = fails[-1]
    keys = {last[2], os.path.splitext(last[5])[0]} | set(re.findall(r'RV-[A-Za-z0-9]+|U\d+-COORD', last[4]))
    keys |= {e[2] for e in fails}
    cited = any(k and k in body for k in keys) or bool(re.search(r'supersedes [^\n]*FAIL', body))
    if not cited:
        return 'UNCITED', f'PASS {vid} ({at}) follows FAIL {last[2]} ({last[0]}) without citing it [{src}]'
    if not FIXED_RE.search(body):
        return 'UNCITED', (f'PASS {vid} ({at}) cites FAIL {last[2]} but lists no fixed findings '
                           f'(need fixed_findings:/fixes_fail:/fix reviewed:) [{src}]')
    return 'PASS', f'{vid} ({at}) overturns {last[2]} with fixed findings cited'


def unit_refusals(unit, vd=VD, rl=RL, need_unit=True):
    """Reasons a unit may not be published: any beat/SCENE/UNIT subject whose state is not PASS."""
    ev = collect(vd, rl)
    out = []
    subjects = sorted(s for (u, s) in ev if u == unit)
    for s in subjects:
        st, why = judge(ev[(unit, s)])
        if st != 'PASS':
            out.append(f'{unit} {s}: {st} - {why}')
    if need_unit:
        for s in ('SCENE', 'UNIT'):
            if (unit, s) not in ev:
                out.append(f'{unit} {s}: NONE - no {s.lower()} verdict on file')
    return out


def selftest():
    ok = True
    with tempfile.TemporaryDirectory() as td:
        vd, rl = td + '/v/', td + '/rl/'
        os.makedirs(vd); os.makedirs(rl)
        w = lambda n, t: open(vd + n, 'w').write(t)
        # planted U4-UNIT-SR2 case (03:37 publish): FAIL is the latest unit verdict -> refuse
        w('U9-UNIT-SR2.md', '# Verdict U9-UNIT-SR2 \u2014 FAIL (S3 / B043 colour only)\n- reviewer: independent non-maker\n'
          '- reviewed_at: 2026-12-19 22:25 EST\n')
        w('U9-SCENE-SR2.md', '# Verdict U9-SCENE-SR2 \u2014 PASS\n- reviewed_at: 2026-12-19 22:20 EST\n')
        w('U9-B043.md', '# Verdict U9-B043-R15 \u2014 PASS\n- reviewed_at: 2026-12-19 22:50 EST\n')
        r1 = unit_refusals('U9', vd, rl)
        c1 = any('UNIT: FAIL' in x and 'U9-UNIT-SR2' in x for x in r1)
        # a PASS that only says "under current precedent" after an independent FAIL (the U5 waiver) -> uncited
        w('U9-B051.md', '# Verdict RV-B2c-B051 \u2014 FAIL\n- reviewer: RV-B2c independent\n- reviewed_at: 2026-12-19 19:40 EST\n'
          '\n## Verdict U56-COORD-B051 \u2014 PASS (2026-12-19 21:33 EST)\n- structural note for asset line, not a beat-picture '
          'fail under current precedent\n')
        # a PASS that follows a FAIL, cites it, but lists no fix -> uncited
        w('U9-B052.md', '# Verdict U9-B052-R1 \u2014 FAIL\n- reviewed_at: 2026-12-19 19:40 EST\n'
          '\n## Verdict U9-B052-R2 \u2014 PASS (2026-12-19 21:00 EST)\n- supersedes U9-B052-R1 FAIL\n- looks fine now\n')
        # proper re-review: supersedes the FAIL and names the fix -> PASS (unit SR3 analogue)
        w('U9-UNIT-SR3.md', '# Verdict U9-UNIT-SR3 \u2014 PASS\n- verdict_id: U9-UNIT-SR3 (supersedes U9-UNIT-SR2 FAIL)\n'
          '- reviewed_at: 2026-12-19 23:00 EST\n- fix reviewed: FIX-B043-HOUSEBOAT commit 45f62b6\n')
        r2 = unit_refusals('U9', vd, rl)
        c2 = any('B051: UNCITED' in x and 'waives' in x for x in r2)
        c3 = any('B052: UNCITED' in x and 'no fixed findings' in x for x in r2)
        c4 = not any(' UNIT:' in x for x in r2) and not any('B043' in x for x in r2)
        # later review-line FAIL after a plans PASS -> FAIL
        json.dump({'job': 'BEAT-B043', 'verdict': 'FAIL', 'reviewed_est': '2026-12-20 01:00', 'reviewer': 'RV-X'},
                  open(rl + 'BEAT-B043.json', 'w'))
        r3 = unit_refusals('U9', vd, rl)
        c5 = any('B043: FAIL' in x for x in r3)
        # review-line scene/unit JSON verdicts are collected (U8 container case):
        # dated SCENE PASS counts, dated UNIT FAIL refuses, undated PASS never
        # overturns the dated plans UNIT FAIL above
        json.dump({'job': 'SCENE-U9', 'level': 'scene', 'verdict': 'PASS',
                   'reviewed_est': '2026-12-20 05:12', 'reviewer': 'lane-reviews'},
                  open(rl + 'SCENE-U9.json', 'w'))
        json.dump({'job': 'UNIT-U9', 'level': 'unit', 'verdict': 'PASS',
                   'reviewed_est': '16:28', 'reviewer': 'lane-reviews'},
                  open(rl + 'UNIT-U9.json', 'w'))
        ev9 = collect(vd, rl)
        c6 = judge(ev9[('U9', 'SCENE')])[0] == 'PASS'
        c7 = judge(ev9[('U9', 'UNIT')])[0] == 'PASS'  # SR3 cited-fix PASS is latest dated
        # appended re-review round (U8-B079.6 form): FAIL title, PASS appended
        # as '## Re-review … — PASS (date)'; 'Waiver-hole'/'no waiver' deny the
        # waiver, they do not waive; fixed_findings: phrase present -> PASS
        w('U9-B060.md', '# Verdict U9-B060 \u2014 FAIL\n- reviewer: independent non-maker\n'
          '- reviewed_at: 2026-12-20 04:43 EST\n## Verdict: FAIL\n'
          '\n## Re-review round 4 after fix round 3 \u2014 PASS (2026-12-20 ~06:55 EST)\n'
          '- reviewer: independent non-maker (round 4)\n### Verdict: PASS\n'
          'Waiver-hole citation \u2014 supersedes U9-B060 FAIL; no waiver, not waived.\n'
          '- fixed_findings: ghosting gone, continuous per-frame camera\n')
        ev9 = collect(vd, rl)
        c8 = judge(ev9[('U9', 'B060')])[0] == 'PASS'
        c9 = not WAIVE_RE.search('no waiver. Waiver-hole citation. not waived silently') \
            and bool(WAIVE_RE.search('pass under current precedent, waived'))
        for name, c in (('latest unit FAIL refuses (U4-UNIT-SR2 planted)', c1),
                        ('review-line SCENE-U9.json PASS collected', c6),
                        ('undated review-line UNIT PASS does not supersede dated verdicts', c7),
                        ('"under current precedent" PASS after independent FAIL is uncited (U5 waiver planted)', c2),
                        ('PASS citing the FAIL but listing no fix is uncited', c3),
                        ('re-review that supersedes the FAIL and names the fix passes', c4),
                        ('appended ## Re-review PASS section supersedes title FAIL (U8-B079.6 form)', c8),
                        ('"no waiver"/"Waiver-hole" are not waiver language', c9),
                        ('later review-line FAIL refuses', c5)):
            print(('PASS ' if c else 'FAIL ') + name)
            ok &= bool(c)
    print('SELFTEST', 'OK' if ok else 'FAILED')
    return ok


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--selftest']:
        sys.exit(0 if selftest() else 1)
    if len(a) >= 2 and a[0] == 'unit':
        vd = a[a.index('--vd') + 1] if '--vd' in a else VD
        rl = a[a.index('--rl') + 1] if '--rl' in a else RL
        r = unit_refusals(a[1], vd, rl)
        print('\n'.join(r) if r else f'{a[1]}: publishable (every beat/SCENE/UNIT latest verdict PASS, overturns cited)')
        sys.exit(2 if r else 0)
    print(__doc__); sys.exit(2)
