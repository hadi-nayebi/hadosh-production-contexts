#!/usr/bin/env python3
"""Recompute hidden_files/video_build/STATUS.json from the job records (jobs/*.json). Run after every change.
Job record: {"job","kind":"BEAT|FIX|SCENE|UNIT","unit":"U6","beat":"B057"?,"status":"built|gate_pass|enqueued|landed|
review_pass|review_fail|blocked","gaps":["V1"],"commit":sha?,"review":{"by","verdict","note"}?,"updated_est"}

Beats-passed rule (LOG 2026-12-19 17:41, fixed 20:34 dashboard follow-up):
a beat counts only when its LATEST plans verdict (U<n>-B<beat>[-R<k>].md) is PASS,
every capture sha that verdict cites still matches the current evidence frame
(a recapture/swap voids it), and no later FAIL verdict (plans or review_line
BEAT-<beat>.json) supersedes it. Review-line PASSes without cited frame shas
do not add a beat (freshness unverifiable); they only supersede as FAILs.
Waiver hole (2026-12-20): a PASS after a FAIL must cite that FAIL and list fixed findings (verdict_rules.py).
"""
import glob, json, os, re, hashlib, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

H = os.environ.get('VB_STATUS_H', os.path.expanduser(
    '~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/'))
VD = os.environ.get('VB_VERDICTS_DIR', os.path.expanduser(
    '~/workspace/section-zero/polish/plans/context/video_build/verdicts/'))
RL = os.environ.get('VB_REVIEW_LINE_DIR', os.path.expanduser(
    '~/workspace/goals/section-zero-polish-through-language-space/hidden_files/review_line/verdicts/'))
PASS_STATUSES = ('review_pass', 'reviewed_pass')


def _when(s):
    m = re.search(r'(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})', s or '')
    return f"{m.group(1)} {m.group(2)}" if m else ''


# A verdict file may carry several verdict sections: the original
# "# Verdict <id> — PASS|FAIL" plus re-reviews appended later as
# "## Verdict <id> — PASS|FAIL (YYYY-MM-DD HH:MM EST, ...)" (e.g. U2-AB45-R1 in
# U2-B020.md / U2-B021.md, reconcile 2026-12-19 23:30). Each section is its own
# verdict: its time is its reviewed_at line (else the date in its heading) and
# its frames are the full-sha citations inside that section only. Before this,
# only the first heading and first reviewed_at were read, so an appended
# re-review never superseded the sha-stale original.
SECTION_RE = re.compile(r'^#{1,2} Verdict (\S+) \u2014 (PASS|FAIL)\b(.*)$', re.M)


def verdict_sections(t, evidence_root):
    heads = list(SECTION_RE.finditer(t))
    out = []
    for i, h in enumerate(heads):
        body = t[h.start():heads[i + 1].start() if i + 1 < len(heads) else len(t)]
        at = _when((re.search(r'reviewed_at: (.+)', body) or [None, ''])[1]) or _when(h.group(3))
        frames = re.findall(r'`(evidence/[^`]+\.png)`[^`\n]{0,40}?`([0-9a-f]{64})`', body)
        ok = bool(frames) and all(
            os.path.exists(evidence_root + fp)
            and hashlib.sha256(open(evidence_root + fp, 'rb').read()).hexdigest() == sh
            for fp, sh in frames)
        out.append((at, h.group(2), ok))
    return out


def counted_pass_beats(units, vd=VD, rl=RL, evidence_root=H):
    """Return {(unit, beat)} passing under the rule in the module docstring."""
    latest = {}  # (unit, beat) -> (when, verdict, frames_ok)
    for f in sorted(glob.glob(vd + 'U*-B*.md')):
        m = re.match(r'(U\d+)-(B[\d.]+)(?:-R\d+)?\.md$', os.path.basename(f))
        if not m or m.group(1) not in units:
            continue
        key = (m.group(1), m.group(2))
        for at, verdict, ok in verdict_sections(open(f).read(), evidence_root):
            if key not in latest or at >= latest[key][0]:
                latest[key] = (at, verdict, ok)
    # Later review-line FAIL supersedes an older plans PASS (e.g. B048, B044, B027).
    superseded = set()
    for f in glob.glob(rl + 'BEAT-*.json'):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if d.get('verdict') != 'FAIL':
            continue
        beat = (d.get('job') or '').replace('BEAT-', '')
        for (unit, b), (at, verdict, _ok) in latest.items():
            if b == beat and verdict == 'PASS' and _when(d.get('reviewed_est')) > at:
                superseded.add((unit, b))
    # R-PASS-CITES-FAIL (waiver hole, 2026-12-20): a PASS that follows a FAIL counts only when it cites that FAIL
    # and lists the fixed findings; waiver language ("under precedent", "structural note") never counts.
    import verdict_rules as _vr
    ev = _vr.collect(vd, rl)
    uncited = {k for k in latest if _vr.judge(ev.get(k, []))[0] in ('UNCITED', 'FAIL')}
    return {k for k, (_at, verdict, ok) in latest.items()
            if verdict == 'PASS' and ok and k not in superseded and k not in uncited}


def main():
    st = json.load(open(H + 'STATUS.json'))
    units = st['units']
    for u in units.values():
        for k in ('beats_built', 'beats_reviewed_pass', 'beats_failed', 'scenes_refined'):
            u[k] = 0
        u['unit_refined'] = False
        u['gaps_fixed'] = []
        u['beats_gate_pass'] = 0; u['beats_landed'] = 0; u['beats_blocked_g6'] = 0
    pending, commits = [], []
    record_beats = {}  # unit -> {beat: status}
    ORDER = ['built', 'built_awaiting_g6', 'gate_pass', 'enqueued', 'landed', 'review_pass']
    for f in sorted(glob.glob(H + 'jobs/*.json')):
        try:
            j = json.load(open(f))
        except Exception:
            continue
        u = units.get(j.get('unit'))
        if not u:
            continue
        s = j.get('status')
        if j.get('commit'):
            commits.append((j.get('updated_est', ''), j['commit']))
        if j.get('kind') in ('BEAT', 'FIX+BEAT') and j.get('beat'):
            record_beats.setdefault(j.get('unit'), {})[j['beat']] = s
        if j.get('kind') in ('BEAT', 'FIX+BEAT'):
            if s not in ('blocked', 'pending', None): u['beats_built'] += 1
            if s in ORDER[2:] or s in PASS_STATUSES: u['beats_gate_pass'] += 1
            if s in ('blocked', 'built_awaiting_g6'): u['beats_blocked_g6'] = u.get('beats_blocked_g6', 0) + 1
            if j.get('commit'): u['beats_landed'] += 1
            if s in PASS_STATUSES: u['beats_reviewed_pass'] += 1
            if s in ('review_fail', 'reviewed_fail'): u['beats_failed'] += 1
            if s in ('landed',) and not j.get('review'): pending.append(j.get('beat') or j['job'])
        if j.get('kind') == 'FIX' and s in ('landed',) + PASS_STATUSES:
            u['gaps_fixed'] += j.get('gaps', [])
        if j.get('kind') == 'FIX' and s == 'landed' and not j.get('review'):
            pending.append(j['job'])
        # One SCENE job covers every scene in the unit (SCENE-U1 = U1-S1..S4),
        # so a pass refines scenes_total scenes, not 1. Status written by the
        # scene reviewer is 'reviewed_pass' (was unmatched -> scenes_refined 0,
        # U1/U2 JSON 95% after PASS, dashboard 20:34).
        if j.get('kind') == 'SCENE' and s in PASS_STATUSES:
            u['scenes_refined'] = u.get('scenes_total') or u['scenes_refined'] + 1
        if j.get('kind') == 'UNIT' and s in PASS_STATUSES:
            u['unit_refined'] = True
    counted = counted_pass_beats(units)
    for un, u in units.items():
        u['beats_reviewed_pass_verdicts'] = sorted(b for x, b in counted if x == un)
        u['beats_reviewed_pass'] = len(u['beats_reviewed_pass_verdicts'])
        # A counted PASS needs a G1-G7 gate pass, so it is built and gate-passed
        # whatever a stale record status says (U4 B038/B039 'blocked' after PASS
        # gave built 10 < passed 12). Beats passed with no job record at all are
        # listed so the record gets written (U3 B036).
        recs = record_beats.get(un, {})
        stale = sorted(b for b in u['beats_reviewed_pass_verdicts']
                       if b in recs and recs[b] not in PASS_STATUSES)
        u['beats_record_status_stale'] = stale
        u['beats_without_record'] = sorted(b for b in u['beats_reviewed_pass_verdicts'] if b not in recs)
        u['beats_built'] += len(u['beats_without_record']) + \
            len([b for b in stale if recs[b] in ('blocked', 'pending', None)])
        u['beats_gate_pass'] += len(u['beats_without_record']) + \
            len([b for b in stale if not (recs[b] in ORDER[2:])])
    st['noema_pending'] = pending
    if commits:
        st['last_landed_commit'] = sorted(commits)[-1][1]
    st['updated_est'] = subprocess.run(
        ['bash', '-c', "TZ=America/New_York date '+%Y-%m-%d %H:%M'"],
        capture_output=True, text=True).stdout.strip()
    tmp = H + 'STATUS.json.tmp'
    json.dump(st, open(tmp, 'w'), indent=1); os.replace(tmp, H + 'STATUS.json')
    print(json.dumps({k: {x: v[x] for x in ('beats_total', 'beats_built', 'beats_landed',
                                              'beats_reviewed_pass', 'scenes_refined', 'scenes_total',
                                              'unit_refined')} for k, v in units.items()}))


if __name__ == '__main__':
    main()
