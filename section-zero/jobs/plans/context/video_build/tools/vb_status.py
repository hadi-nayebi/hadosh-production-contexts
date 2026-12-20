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
G8 (2026-12-20, A-1628): a beat with a blocking object-continuity failure (continuity_check.py
over the staging tree, same check as vb_gate G8) does not count as passed even with a PASS
verdict; such beats are listed per unit as beats_g8_fail. Scan source: $VB_G8_SCAN_JSON
(continuity_scan.py --json output) if set, else a fresh scan of $VB_TREE (default staging);
on scan error the last good cache (g8_scan_cache.json, marked stale in STATUS) is used, and
with no cache the counter fails closed instead of counting unchecked beats.
A PASS whose frame citations are not counter-readable never counts; `vb_status.py check-verdict <file>...`
refuses it at write/land time (citegate defect 5; legacy sections in verdict_citation_baseline.txt).
Scene/unit refined flags are derived from the latest SCENE/UNIT verdicts under verdict_rules.py
(plans md + review-line SCENE-U<n>/UNIT-U<n>.json), never from job-record status.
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
TREE = os.environ.get('VB_TREE', os.path.expanduser(
    '~/workspace/section-zero/video_build/staging/section-zero/muse-polish'))


def _when(s):
    m = re.search(r'(\d{4}-\d{2}-\d{2})[ T]~?(\d{2}:\d{2})', s or '')
    return f"{m.group(1)} {m.group(2)}" if m else ''


# A verdict file may carry several verdict sections: the original
# "# Verdict <id> — PASS|FAIL" plus re-reviews appended later as
# "## Verdict <id> — PASS|FAIL (YYYY-MM-DD HH:MM EST, ...)" (e.g. U2-AB45-R1 in
# U2-B020.md / U2-B021.md, reconcile 2026-12-19 23:30). Each section is its own
# verdict: its time is its reviewed_at line (else the date in its heading) and
# its frames are the full-sha citations inside that section only. Before this,
# only the first heading and first reviewed_at were read, so an appended
# re-review never superseded the sha-stale original. Appended rounds also
# arrive as "## Re-review round N … — PASS|FAIL (date)" (U8-B079.6/B082.4,
# 2026-12-20) — same section rule.
SECTION_RE = re.compile(
    r'^#{1,2} (?:Verdict \S+|Re-review\b.*?) \u2014 (?P<verdict>PASS|FAIL)\b(?P<rest>.*)$', re.M)


# Counter-readable frame citation: `evidence/<path>.png` then its sha256 backticked within 40 chars.
FRAME_CITE_RE = re.compile(r'`(evidence/[^`]+\.png)`[^`\n]{0,40}?`([0-9a-f]{64})`')
CITATION_FORMAT = "- `evidence/<dir>/<frame>.png` sha256 `<64-hex>` (t=<seconds>s)   [frames under hidden_files/video_build/evidence/]"


def verdict_sections(t, evidence_root):
    heads = list(SECTION_RE.finditer(t))
    out = []
    for i, h in enumerate(heads):
        body = t[h.start():heads[i + 1].start() if i + 1 < len(heads) else len(t)]
        at = _when((re.search(r'reviewed_at: (.+)', body) or [None, ''])[1]) or _when(h.group('rest'))
        frames = FRAME_CITE_RE.findall(body)
        ok = bool(frames) and all(
            os.path.exists(evidence_root + fp)
            and hashlib.sha256(open(evidence_root + fp, 'rb').read()).hexdigest() == sh
            for fp, sh in frames)
        out.append((at, h.group('verdict'), ok))
    return out


def citation_errors(t, evidence_root=H):
    """PASS sections the counter cannot count for citation reasons (M-VERDICT-CITATION, 2026-12-20: U3 then U4
    PASSes did not count purely because frame citations were not counter-readable, e.g. 'after2/05460.png
    sha256:105e...' with no backticks and no evidence/ prefix). Returns [(heading, why)] for every PASS section
    with zero counter-readable citations, or a citation whose file/sha does not match. FAIL sections are not
    judged here (a FAIL counts as a FAIL with no frames)."""
    heads = list(SECTION_RE.finditer(t)); out = []
    for i, h in enumerate(heads):
        if h.group('verdict') != 'PASS':
            continue
        body = t[h.start():heads[i + 1].start() if i + 1 < len(heads) else len(t)]
        frames = FRAME_CITE_RE.findall(body)
        if not frames:
            near = [l.strip() for l in body.splitlines() if '.png' in l and re.search(r'[0-9a-f]{64}', l)]
            why = ('no counter-readable frame citation; found instead: ' + near[0][:160]) if near else \
                'no frame citation at all (entry frames required for a counted PASS)'
            out.append((h.group(0).strip(), why)); continue
        for fp, sh in frames:
            if not os.path.exists(evidence_root + fp):
                out.append((h.group(0).strip(), f'cited frame missing: {fp}'))
            elif hashlib.sha256(open(evidence_root + fp, 'rb').read()).hexdigest() != sh:
                out.append((h.group(0).strip(), f'cited frame sha mismatch (recaptured/swapped?): {fp}'))
    return out


BEAT_VERDICT_RE = re.compile(r'U\d+-B[\d.]+(?:-R\d+)?\.md$')
CITATION_BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verdict_citation_baseline.txt')


def citation_gate_errors(path, text=None, evidence_root=H, baseline=None):
    """Write/land-time gate for one beat verdict file: every PASS section must be counter-readable.
    Pre-gate legacy sections listed in the baseline do not refuse; any new bad section does."""
    if not BEAT_VERDICT_RE.search(os.path.basename(path)):
        return []
    t = open(path, errors='replace').read() if text is None else text
    if baseline is None:
        baseline = set(open(CITATION_BASELINE).read().splitlines()) if os.path.exists(CITATION_BASELINE) else set()
    base = os.path.basename(path)
    return [f'{base}: {head}: {why} -- cite frames exactly as: {CITATION_FORMAT}'
            for head, why in citation_errors(t, evidence_root)
            if base + '\t' + head not in baseline]


def _now_est():
    return subprocess.run(['bash', '-c', "TZ=America/New_York date '+%Y-%m-%d %H:%M'"],
                          capture_output=True, text=True).stdout.strip()


def g8_failing_beats(tree=None, scan_json=None, cache=None):
    """({beat: [blocking findings]}, meta) for beats failing G8 continuity.

    Fresh scan of the staging tree (same Visibility + check_sets as vb_gate G8 /
    continuity_scan.py), or a continuity_scan --json file when scan_json /
    $VB_G8_SCAN_JSON is set. On scan error: last good cache, marked stale;
    no cache -> raise (fail closed, never count unchecked beats as passed).
    """
    scan_json = scan_json or os.environ.get('VB_G8_SCAN_JSON')
    if scan_json:
        d = json.load(open(scan_json))
        fail = {r['beat']: [x for x in r.get('findings', []) if not x.startswith('WARN ')]
                for r in d.get('rows', []) if not r.get('pass')}
        return fail, {'source': scan_json, 'beats_scanned': d.get('beats'),
                      'fail': len(fail), 'stale': False}
    tree = tree or TREE
    cache = cache or os.path.join(H, 'g8_scan_cache.json')
    try:
        import copy
        sys.path.insert(0, os.path.join(tree, 'system', 'capture'))
        import scene_include, scene_sequence
        import continuity_check as cc
        spec = scene_include.load(os.path.join(tree, 'system', 'scenes',
                                               'section-zero-b001-035.final.json'))
        r = scene_sequence.resolve(copy.deepcopy(spec))
        vis = cc.Visibility(r)
        cfg = cc.load_cfg()
        sets = {b['id']: vis.beat_assets(b) for b in r['beats']}
        fail, prev = {}, None
        for b in r['beats']:
            ok, f = cc.check_sets(b['id'], sets[b['id']], prev and prev['id'],
                                  sets[prev['id']] if prev else set(), vis.assets, cfg)
            if not ok:
                fail[b['id']] = [x for x in f if not x.startswith('WARN ')]
            prev = b
        meta = {'source': tree, 'scanned_at_est': _now_est(),
                'beats_scanned': len(r['beats']), 'fail': len(fail), 'stale': False}
        try:
            json.dump({'meta': meta, 'fail': fail}, open(cache, 'w'), indent=1)
        except Exception:
            pass
        return fail, meta
    except Exception as e:
        if cache and os.path.exists(cache):
            d = json.load(open(cache))
            meta = dict(d.get('meta') or {}, stale=True, scan_error=repr(e)[:200])
            return d.get('fail') or {}, meta
        raise RuntimeError(f'G8 scan failed and no cache at {cache}: {e!r}') from e


def counted_pass_beats(units, vd=VD, rl=RL, evidence_root=H, g8_fail=None):
    """Return {(unit, beat)} passing under the rule in the module docstring."""
    return counted_pass_beats_detailed(units, vd, rl, evidence_root, g8_fail)[0]


def counted_pass_beats_detailed(units, vd=VD, rl=RL, evidence_root=H, g8_fail=None):
    """(counted {(unit,beat)}, g8_blocked {(unit,beat): findings}, g8_meta).

    g8_blocked = beats whose verdict would count but which fail G8 continuity;
    they are excluded from counted. g8_fail=None scans the staging tree.
    """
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
    would_count = {k for k, (_at, verdict, ok) in latest.items()
                   if verdict == 'PASS' and ok and k not in superseded and k not in uncited}
    if g8_fail is None:
        g8_fail, g8_meta = g8_failing_beats()
    else:
        g8_meta = {'source': 'caller-supplied', 'fail': len(g8_fail), 'stale': False}
    blocked = {k: g8_fail[k[1]] for k in would_count if k[1] in g8_fail}
    return would_count - set(blocked), blocked, g8_meta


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
        # SCENE/UNIT job-record status no longer refines anything: the flags are
        # derived from the latest SCENE/UNIT verdicts below (job JSON said U3-U7
        # refined while their scene/unit verdicts were FAIL, A-1628).
    counted, g8_blocked, g8_meta = counted_pass_beats_detailed(units)
    st['g8_scan'] = g8_meta
    import verdict_rules as _vr
    _ev = _vr.collect()
    for un, u in units.items():
        # One SCENE verdict covers every scene in the unit (SCENE-U1 = U1-S1..S4),
        # so a PASS refines scenes_total scenes, not 1.
        u['scene_verdict'] = _vr.judge(_ev.get((un, 'SCENE'), []))[0]
        u['unit_verdict'] = _vr.judge(_ev.get((un, 'UNIT'), []))[0]
        u['scenes_refined'] = (u.get('scenes_total') or 0) if u['scene_verdict'] == 'PASS' else 0
        u['unit_refined'] = u['unit_verdict'] == 'PASS'
        u['beats_g8_fail'] = sorted(b for x, b in g8_blocked if x == un)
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
    if sys.argv[1:2] == ['check-verdict']:
        bad = []
        for f in sys.argv[2:]:
            bad += citation_gate_errors(f)
        for b in bad:
            print('REFUSED verdict-citation: ' + b)
        print(f"{'REFUSED' if bad else 'PASS'} check-verdict: {len(sys.argv)-2} file(s), {len(bad)} citation defect(s)")
        sys.exit(2 if bad else 0)
    main()
