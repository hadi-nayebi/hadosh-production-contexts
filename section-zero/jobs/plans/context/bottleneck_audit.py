#!/usr/bin/env python3
"""bottleneck_audit.py — BOTTLENECK-LIST-1309 (Hadi 2026-12-14 13:04 + 13:09).

Hadi's rule: something is a REAL bottleneck only if many jobs depend on its answer
(a source / anchor / reference — unit PDF approvals at 80% and 99%, story lock,
compartment schema). Anything that can be done at the very end with ONE atomic job
touching only itself (final audio take of a beat = asset swap + minor timing polish,
intonation/ear verdict, clone swap, A/B pick) is NOT a bottleneck and must never
hold other work. Diagnostic question for every blocker:
  "If Hadi rejected this at the very end, what is the fix? One atomic job touching
   only this item -> ATOMIC (not a gate). His answer feeds many jobs -> SOURCE
   gate: push it to him fast (80% / 99%)."

  bottleneck_audit.py              table of every blocker holding rows; exit 1 on FAULT
  bottleneck_audit.py --json       machine output (strategy.py reads it)
  bottleneck_audit.py --write      also rewrite the CURRENT table in plans/hq/BOTTLENECKS.md
  bottleneck_audit.py --release    apply: rows held on ATOMIC blockers -> pending (other holds kept)
                                   (the deferrable item itself -> parked FINAL-RUN)
  bottleneck_audit.py --selftest   planted cases

Held row = not terminal AND (status is a hold status, OR waiting_for names a hold
key / another row). Blocker keys are derived from waiting_for / hold / parked_reason
text. Hadi 13:13 sharpened the test: not WHO can check it, but HOW MANY JOBS DEPEND
ON ITS ANSWER. Classes live in the REGISTRY table of plans/hq/BOTTLENECKS.md:
  SOURCE      Hadi's answer feeds many jobs (unit PDF 80%/99%, story/transcript lock)
              -> push to Hadi fast
  STRUCTURAL  schema/structure many jobs build on (compartment schema, a beat window
              that does not exist yet, the layer a stack builds on) -> we fix it fast
              ourselves; >2 h old -> ESC row
  ATOMIC      one job touching only itself, WHOEVER checks it (take remake, pace, voice
              mode, a music/voice/SFX level = one JSON field, ear verdict, clone swap,
              A/B pick) -> gets its own parallel fix row; holding ANY row = FAULT
  END         FINAL-RUN: the legitimate home of atomic end jobs (holds nothing)
  RETIRED     superseded work, waits on nothing (not a gate)
FAULTS (exit 1): an ATOMIC blocker holds >=1 row · an unclassified blocker ·
a gate whose own gate row is done but rows still hold (stale hold).
"""
import glob, os, re, sys, json, datetime, fnmatch

HERE = os.path.dirname(os.path.abspath(__file__))
CTX = os.environ.get('BN_CTX') or os.path.join(HERE, '..', 'jobs', 'ctx')
REG = os.environ.get('BN_REG') or os.path.join(HERE, '..', 'hq', 'BOTTLENECKS.md')
TERMINAL = {'done', 'done-unreviewed', 'done-skip', 'done-partial', 'superseded', 'retired', 'cancelled',
            'rejected', 'duplicate', 'skipped', 'withdrawn', 'reviewed-effective', 'reviewed-ineffective',
            'machine-checked', 'no-change', 'ineffective'}
HOLD_ST = {'parked', 'waiting', 'held', 'blocked', 'waiting-hadi', 'waiting-boundary', 'waiting-context'}
# other-lane statuses that are still work but whose waiting_for is usually an ownership note
ACTIVE = {'pending', 'claimed', 'running', 'redo', 'pending-redo', 'review-failed'}
# rows the AUDIO-BASE-100 machine-only worker (row ESC/AUDIO-BASE-100, Hadi 13:04) owns: never touched here
OTHER_WORKER = {'45051', '34787', '34787-R', '46354', '19720', 'AUDIO-BASE-100'}

KEY_RULES = [  # (key, regex over hold text) — order matters only for readability
    ('AUDIO-BASE-100', r'AUDIO-BASE-100'),
    ('AUDIO-BASE-100', r'\baudio gate\b'),
    ('JSON-COMPARTMENTS', r'JSON-COMPARTMENTS(?! gate is done)'),
    ('FINAL-RUN', r'FINAL-RUN|no clone voice until'),
    ('RETIRED-BEAT', r'RETIRED-BEAT'),
    ('PIPELINE_V2', r'^PIPELINE_V2$'),
    ('HADI-PDF-STAMP', r'visual stamp|approved PDF|approved unit-?\d+ PDF|Hadi (visual )?stamp|PDF stamped|unit PDF stamp'),
    ('HADI-UNIT-BOUNDARY', r'boundary'),
    ('HADI-AB-PICK', r'ALT-SELECT|Hadi picks|\bA/B pick'),
    ('HADI-EAR', r'\bears?\b(?! *=)|human ear|ear check|ear verdict|intonation'),
    ('AUDIO-ATOMIC', r'\bpace\b|retake|take remake|voice mode|ravi-only|loudness|\bLUFS\b|music (level|seam|join)|\bdensity\b|caption (minhold|CPS)'),
    ('PLAN-READY', r'plan_ready|plan-ready'),
    ('FROZEN-B041-B048', r'\bfrozen\b'),
    ('PICTURE-NODES', r'PICTURE-NODES|picture nodes|picture layer landing'),
    ('STAGING-BLOB', r'pristine (staging|root)|stage_writer _landed'),
    ('CAMERA-DECISION', r'decision on where'),
    ('LIVE-PROMOTION', r'LIVE-PROMOTION|curated live promotion|main curated live'),
    ('PLAN-FIRST', r'PLAN-FIRST'),
    ('RECEIVER-PROOF', r'receiver proof'),
]
LITERAL_KEYS = ('PLAN-FIRST', 'RECEIVER-PROOF', 'LIVE-PROMOTION', 'HADI-PDF-STAMP', 'HADI-UNIT-BOUNDARY', 'PLAN-READY', 'PICTURE-NODES', 'CAMERA-DECISION', 'STAGING-BLOB', 'HADI-EAR', 'HADI-AB-PICK', 'AUDIO-ATOMIC')
GATE_ROWS = {'HADI-PDF-STAMP', 'AUDIO-BASE-100', 'FINAL-RUN', 'RETIRED-BEAT', 'JSON-COMPARTMENTS'}
ROW_RE = re.compile(r'\b(?:rows?|predecessors?|row:?)\s*(\d{3,5}(?:-R\d?)?)', re.I)


def parse(path):
    try:
        t = open(path, errors='ignore').read(6000)
    except OSError:
        return None
    if not t.startswith('---'):
        return None
    parts = t.split('---', 2)
    if len(parts) < 3:
        return None
    d = {}
    for line in parts[1].splitlines():
        m = re.match(r'^([A-Za-z_]+):\s*(.*)$', line)
        if m and m.group(1) not in d:
            d[m.group(1)] = m.group(2).strip().strip('"')
    d['_body'] = parts[2][:600]
    d['_file'] = os.path.basename(path)[:-3]
    return d


def hold_text(d):
    # waiting_for_prev is history, never a live hold (13:18: 20555/20595 pending were read as held)
    w = d.get('waiting_for') or d.get('hold') or d.get('parked_reason') or ''
    s = d.get('status') or ''
    if not w and (s.startswith('waiting') or s.startswith('blocked') or s == 'parked'):
        w = ' '.join(x for x in (d.get('after', ''), d.get('deadline', '') if 'gate' in d.get('deadline', '') else '') if x)
    if not w and d.get('status') == 'waiting-hadi':
        w = d.get('id', '') + ' ' + d['_body'][:300]
    return w


def keys_of(d):
    w = hold_text(d)
    # TLDR-1312: a dropped-hold note is not a hold ('atomic HADI-EAR dropped per ...')
    w = re.sub(r'\([^)]*\b(dropped|not a gate|cleared)\b[^)]*\)', '', w, flags=re.I)
    me = d['_file']
    ks = set()
    for k, rx in KEY_RULES:
        if re.search(rx, w, re.I if k != 'PIPELINE_V2' else 0):
            ks.add(k)
    for lit in LITERAL_KEYS:  # a key written by name ('held by HADI-PDF-STAMP') is that key
        if re.search(r'(?<![A-Z0-9-])' + re.escape(lit) + r'(?![A-Z0-9-])', w):
            ks.add(lit)
    if d.get('id', '').upper().startswith('ALT-SELECT'):
        ks.add('HADI-AB-PICK')
    if 'FINAL-RUN' in ks:  # a deferrable item parked at FINAL-RUN is at its legitimate home, not a gate
        ks -= {'HADI-EAR', 'HADI-AB-PICK', 'AUDIO-BASE-100', 'AUDIO-ATOMIC'}
    for r in ROW_RE.findall(w):
        if r.lstrip('0') != me.lstrip('0') and r not in ks:
            ks.add('row:' + r)
    return ks, w


def is_held(d, ks):
    s = (d.get('status') or '').strip()
    if s in TERMINAL or s.startswith('done') or s.startswith('reviewed'):
        return False
    if s == 'deferred':
        return bool(d.get('hold'))
    if s in HOLD_ST or s.startswith('blocked') or s.startswith('waiting'):
        return True
    if s in ACTIVE:  # pending rows: only a real hold key or another row counts, not an ownership note
        return any(k in ks for k in ('AUDIO-BASE-100', 'JSON-COMPARTMENTS', 'FINAL-RUN'))  # lane_queue HOLD_KEYS
    return False


def registry(path=REG):
    reg = {}
    try:
        txt = open(path).read()
    except OSError:
        return reg
    sec = txt.split('<!-- REGISTRY -->', 1)[-1].split('<!-- /REGISTRY -->', 1)[0] if '<!-- REGISTRY -->' in txt else txt
    for m in re.finditer(r'^\|\s*`?([A-Za-z0-9:*_.\-]+)`?\s*\|\s*(SOURCE|STRUCTURAL|ATOMIC|END|RETIRED)\s*\|', sec, re.M):
        reg[m.group(1)] = m.group(2)
    return reg


def classify(key, reg):
    if key in reg:
        return reg[key]
    for pat, c in reg.items():
        if '*' in pat and fnmatch.fnmatch(key, pat):
            return c
    return None


def parse_t(s):
    m = re.search(r'(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)', s or '')
    return datetime.datetime.strptime(m.group(1) + ' ' + m.group(2), '%Y-%m-%d %H:%M') if m else None


def now_ny():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
    except Exception:
        return datetime.datetime.now()


def audit(ctx=CTX, reg_path=REG):
    reg = registry(reg_path)
    rows = {}
    for p in glob.glob(os.path.join(ctx, '*.md')):
        d = parse(p)
        if d:
            rows[d['_file']] = d
    held = {}
    for f, d in rows.items():
        if f in GATE_ROWS or d.get('id') in GATE_ROWS:
            continue  # a gate's own row is the blocker, not a held row
        ks, w = keys_of(d)
        if is_held(d, ks):
            if not ks:
                ks = {'UNNAMED:' + (d.get('status') or '?')}
            held[f] = (d, ks, w)
    by = {}
    for f, (d, ks, w) in held.items():
        for k in ks:
            by.setdefault(k, []).append(f)
    now = now_ny()

    def trans(f, seen):
        out = 0
        for g in by.get('row:' + f, []) + by.get('row:' + f.lstrip('0'), []):
            if g not in seen:
                seen.add(g); out += 1 + trans(g, seen)
        return out

    blockers = []
    for k, fs in by.items():
        c = classify(k, reg)
        seen = set(fs)
        tr = len(fs) + sum(trans(f, seen) for f in fs)
        ts = [t for t in (parse_t(held[f][0].get('updated')) for f in fs) if t]
        age = round((now - min(ts)).total_seconds() / 3600, 1) if ts else None
        gate_file = k[4:] if k.startswith('row:') else k
        gd = rows.get(gate_file) or rows.get(gate_file.zfill(4))
        owner = (gd.get('owner') or gd.get('claimed_by') or '?') if gd else ('hadi' if k.startswith('HADI-') else '?')
        gate_status = gd.get('status') if gd else None
        b = {'blocker': k, 'class': c or 'UNCLASSIFIED', 'fanout': len(fs), 'transitive': tr, 'owner': owner,
             'age_h': age, 'gate_status': gate_status, 'rows': sorted(fs)}
        fault = None
        if c is None:
            fault = 'UNCLASSIFIED'
        elif c == 'ATOMIC':
            fault = 'FAKE-GATE'
        elif gate_status and str(gate_status).startswith('done') and c not in ('END', 'RETIRED'):
            fault = 'STALE-HOLD'
        b['fault'] = fault
        blockers.append(b)
    blockers.sort(key=lambda b: (b['fault'] is None, {'SOURCE': 0}.get(b['class'], 1), -b['transitive']))
    # per-row release plan for FAKE-GATE: drop only that hold
    release = []
    for b in blockers:
        if b['fault'] != 'FAKE-GATE':
            continue
        for f in b['rows']:
            d, ks, w = held[f]
            stale = {x['blocker'] for x in blockers if x['fault'] == 'STALE-HOLD'}
            other = [k for k in ks if k != b['blocker'] and classify(k, reg) not in ('ATOMIC',) and k not in stale]
            itself = bool(re.search(r'ALT-SELECT|EAR|CLONE', d.get('id', ''), re.I))
            ab_done = str((rows.get('AUDIO-BASE-100') or {}).get('status', '')).startswith('done')
            mine = f not in OTHER_WORKER and ('AUDIO-BASE-100' not in ks or ab_done)  # its worker finished once the gate row is done
            release.append({'row': f, 'id': d.get('id'), 'blocker': b['blocker'],
                            'action': 'park FINAL-RUN (the deferrable item itself)' if itself else
                                      ('drop hold, still held by ' + ','.join(sorted(other)) if other else 'release -> pending'),
                            'other_holds': sorted(other), 'itself': itself, 'apply_here': mine})
    # Hadi 13:16: DEPENDENCIES define holds, never build/definition order. A held row must name the
    # input it consumes in front-matter `depends_on:`; none -> ORDER-ONLY fault; an ATOMIC input -> ATOMIC-DEP.
    dep_faults = []
    for f, (d, ks, w) in held.items():
        cls = {classify(k, reg) for k in ks}
        if cls <= {'END', 'RETIRED'}:
            continue  # parked at its legitimate home or superseded: not a hold on anything live
        dep = (d.get('depends_on') or '').strip()
        if not dep:
            dep_faults.append({'row': f, 'id': d.get('id'), 'fault': 'ORDER-ONLY', 'keys': sorted(ks)})
            continue
        dks, _ = keys_of({'waiting_for': dep, '_file': f, 'id': '', '_body': ''})
        dcls = {classify(k, reg) for k in dks}
        if dks and dcls <= {'ATOMIC'}:
            dep_faults.append({'row': f, 'id': d.get('id'), 'fault': 'ATOMIC-DEP', 'keys': sorted(dks)})
    for r in dep_faults:
        if any(x['row'] == r['row'] for x in release):
            continue
        d, ks, w = held[r['row']]
        release.append({'row': r['row'], 'id': r['id'], 'blocker': r['fault'],
                        'action': 'release -> pending (hold names no consumed input)', 'other_holds': [],
                        'itself': False, 'apply_here': r['row'] not in OTHER_WORKER and ('AUDIO-BASE-100' not in ks or str((rows.get('AUDIO-BASE-100') or {}).get('status', '')).startswith('done'))})
    faults = [b for b in blockers if b['fault']] + dep_faults
    return {'dep_faults': dep_faults, 'generated_at': now.strftime('%Y-%m-%d %H:%M EST'), 'held_rows': len(held), 'blockers': blockers,
            'faults': len(faults), 'release': release, 'registry_size': len(reg)}


def table(res, top=None):
    lines = ['| blocker | class | fan-out | transitive | owner | age h | gate row | fault | action |',
             '|---|---|---|---|---|---|---|---|---|']
    for b in res['blockers'][:top]:
        act = {'FAKE-GATE': 'ATOMIC never holds: release rows, own parallel fix row', 'UNCLASSIFIED': 'classify in REGISTRY',
               'STALE-HOLD': 'gate done -> release'}.get(b['fault'])
        if not act:
            act = {'SOURCE': 'push to Hadi at 80%/99%', 'STRUCTURAL': 'we fix fast' + (' -> ESC row (>2 h)' if (b['age_h'] or 0) > 2 else ''),
                   'END': 'final run, holds nothing', 'RETIRED': 'none'}.get(b['class'], '')
        lines.append(f"| `{b['blocker']}` | {b['class']} | {b['fanout']} | {b['transitive']} | {b['owner']} | {b['age_h']} | {b['gate_status'] or '-'} | {b['fault'] or '-'} | {act} |")
    return '\n'.join(lines)


def write_md(res, path=REG):
    txt = open(path).read()
    cur = f"<!-- CURRENT -->\n## Current blockers — {res['generated_at']} (bottleneck_audit.py --write; held rows {res['held_rows']}, faults {res['faults']})\n\n" + table(res) + '\n<!-- /CURRENT -->'
    if '<!-- CURRENT -->' in txt:
        txt = re.sub(r'<!-- CURRENT -->.*?<!-- /CURRENT -->', lambda m: cur, txt, flags=re.S)
    else:
        txt = txt.rstrip() + '\n\n' + cur + '\n'
    open(path, 'w').write(txt)


def apply_release(res, ctx=CTX, stamp=''):
    done = []
    for r in res['release']:
        if not r['apply_here']:
            continue
        p = os.path.join(ctx, r['row'] + '.md')
        t = open(p).read()
        fm, body = t.split('---', 2)[1], t.split('---', 2)[2]
        why = ('hold names no consumed input in depends_on (Hadi 2026-12-14 13:16: dependencies define holds, never order) — if this row really consumes a missing input, re-park it with depends_on naming it'
               if r['blocker'] in ('ORDER-ONLY', 'ATOMIC-DEP') else
               f"{r['blocker']} is ATOMIC (Hadi 2026-12-14 13:04/13:09/13:13: one job touching only itself, never holds other rows)")
        line = f"\n- BOTTLENECK-AUDIT {stamp}: {why} -> {r['action']}\n"
        if r['itself']:
            fm = re.sub(r'^status:.*$', 'status: parked', fm, flags=re.M)
            new_w = 'FINAL-RUN: deferred to final run per Hadi 2026-12-14 13:04/13:09 (A/B pick / ear / clone = one atomic end job; default keeps playing)'
        elif r['other_holds']:
            new_w = 'held by ' + ', '.join(r['other_holds']) + f" (atomic {r['blocker']} dropped per Hadi 2026-12-14 13:13)"
        else:
            fm = re.sub(r'^status:.*$', 'status: pending', fm, flags=re.M)
            new_w = ''
        if re.search(r'^waiting_for:', fm, re.M):
            fm = re.sub(r'^waiting_for:.*$', f'waiting_for: "{new_w}"' if new_w else 'waiting_for: ""', fm, flags=re.M)
        elif new_w:
            fm = fm.rstrip('\n') + f'\nwaiting_for: "{new_w}"\n'
        fm = re.sub(r'^updated:.*$', f'updated: "{stamp}"', fm, flags=re.M)
        open(p, 'w').write('---' + fm + '---' + body.rstrip('\n') + '\n' + line)
        done.append(r['row'])
    return done


DEP_TEXT = {'HADI-PDF-STAMP': 'unit PDF visual stamp/approval (panels this row draws from)',
            'HADI-UNIT-BOUNDARY': 'unit boundary decision (which beats this row covers)',
            'JSON-COMPARTMENTS': 'compartment schema (beat-local fields this row writes)',
            'PLAN-READY': 'closed gap lines in the beat plan this row builds from',
            'PICTURE-NODES': 'picture nodes this row layers on', 'CAMERA-DECISION': 'camera-key location decision',
            'FROZEN-B041-B048': 'main release of the B041-B048 freeze'}


def backfill(res, ctx=CTX, reg_path=REG, stamp=''):
    """One-time migration (13:16): name the consumed input for rows whose holds are real (SOURCE/STRUCTURAL)."""
    reg = registry(reg_path); done = []
    for r in res['dep_faults']:
        if r['fault'] != 'ORDER-ONLY':
            continue
        parts = []
        for k in r['keys']:
            c = classify(k, reg)
            if c not in ('SOURCE', 'STRUCTURAL'):
                continue
            if k.startswith('row:'):
                g = parse(os.path.join(ctx, k[4:] + '.md')) or parse(os.path.join(ctx, k[4:].zfill(4) + '.md')) or {}
                if str(g.get('status', '')).startswith('done'):
                    continue  # stale predecessor: not a consumed missing input
                parts.append(f"row {k[4:]} output ({g.get('target_file') or g.get('id') or '?'})")
            else:
                parts.append(f"{k}: {DEP_TEXT.get(k, k)}")
        if not parts:
            continue
        p = os.path.join(ctx, r['row'] + '.md'); t = open(p).read()
        fm, body = t.split('---', 2)[1], t.split('---', 2)[2]
        dep = '; '.join(parts).replace('"', "'")
        fm = fm.rstrip('\n') + f'\ndepends_on: "{dep}"\n'
        open(p, 'w').write('---' + fm + '---' + body.rstrip('\n') +
                           f"\n\n- BOTTLENECK-AUDIT {stamp}: depends_on named from its hold (Hadi 13:16 dependencies-not-order): {dep}\n")
        done.append(r['row'])
    return done


def selftest():
    import tempfile, shutil
    tmp = tempfile.mkdtemp()
    ctx = os.path.join(tmp, 'ctx'); os.makedirs(ctx)
    reg = os.path.join(tmp, 'B.md')
    open(reg, 'w').write('<!-- REGISTRY -->\n| `HADI-PDF-STAMP` | SOURCE | x |\n| `HADI-EAR` | ATOMIC | x |\n| `HADI-AB-PICK` | ATOMIC | x |\n| `FINAL-RUN` | END | x |\n| `row:*` | STRUCTURAL | x |\n| `AUDIO-ATOMIC` | ATOMIC | x |\n| `PLAN-FIRST` | SOURCE | x |\n| `RECEIVER-PROOF` | STRUCTURAL | x |\n<!-- /REGISTRY -->\n')

    def w(n, fm):
        open(os.path.join(ctx, n + '.md'), 'w').write('---\nid: R' + n + '\nrow: ' + n + '\nupdated: "2026-12-14 10:00 EST"\n' + fm + '\n---\nbody\n')
    w('9001', 'status: parked\nwaiting_for: "human ear check on B040 by Hadi"')          # held on ear -> FAKE-GATE
    w('9002', 'status: parked\nwaiting_for: "Hadi visual stamp on unit-09 PDF"\ndepends_on: "unit-09 PDF panels P1-P4"')         # PDF stamp -> ok SOURCE
    w('9003', 'status: parked\nwaiting_for: "MYSTERY-GATE-Q passes"\ndepends_on: "mystery schema file"')                    # unclassified -> fault
    w('9004', 'id2: x\nstatus: waiting-hadi')                                            # ALT-SELECT
    open(os.path.join(ctx, '9004.md'), 'w').write('---\nid: ALT-SELECT-B999\nrow: 9004\nstatus: waiting-hadi\nupdated: "2026-12-14 10:00"\n---\nHadi picks A or B\n')
    w('9005', 'status: parked\nwaiting_for: "row 9002 lands + Hadi visual stamp"\ndepends_on: "row 9002 output panels"')      # transitive through 9002? (row dep)
    w('9006', 'status: pending\nwaiting_for: "row 9006 owner reviews dl 2026-12-14 13:30 EST"')  # ownership note -> not held
    w('9007', 'status: parked\nwaiting_for: "FINAL-RUN"')                                 # END ok
    w('9008', 'status: parked\nwaiting_for: "B040 pace retake lands (machine check)"')
    w('9012', 'status: parked\nwaiting_for: "held by row 9002 (atomic HADI-EAR dropped per Hadi)"\ndepends_on: "row 9002 output"')  # dropped note != hold     # Hadi 13:13: machine-checkable but ATOMIC -> fault
    w('9009', 'status: parked\nwaiting_for: "row 9002 lands first (build order)"\ndepends_on: ""')   # 13:16 order-only hold -> fault
    w('9010', 'status: parked\nwaiting_for: "Hadi visual stamp on unit-09"\ndepends_on: "HADI-PDF-STAMP unit-09 panels P1-P4"')  # named input -> ok
    w('9013', 'status: parked\nwaiting_for: "PLAN-FIRST (Hadi 23:35)"\ndepends_on: "PLAN-FIRST agreed multi-day plan"')
    w('9014', 'status: parked\nwaiting_for: "receiver proof FAIL, exact bytes absent"\ndepends_on: "file:x.png sha256 abc"')
    w('9011', 'status: parked\nwaiting_for: "Hadi visual stamp on unit-09"\ndepends_on: "final ear-approved take of B040"')    # ATOMIC input -> fault
    ok = True
    res = audit(ctx, reg)
    by = {b['blocker']: b for b in res['blockers']}
    t1 = by.get('HADI-EAR', {}).get('fault') == 'FAKE-GATE'
    t2 = by.get('HADI-PDF-STAMP', {}).get('fault') is None and by['HADI-PDF-STAMP']['class'] == 'SOURCE' and by['HADI-PDF-STAMP']['fanout'] == 4
    t3 = any(b['class'] == 'UNCLASSIFIED' and '9003' in b['rows'] for b in res['blockers'])
    t4 = by.get('HADI-AB-PICK', {}).get('fault') == 'FAKE-GATE'
    t5 = not any('9006' in b['rows'] for b in res['blockers'])
    t6 = by.get('FINAL-RUN', {}).get('fault') is None
    t7 = by.get('row:9002', {}).get('fanout') == 3
    t7d = by.get('HADI-EAR', {}).get('fanout') == 1  # TLDR-1312: dropped-hold note is not a hold
    t7b = by.get('AUDIO-ATOMIC', {}).get('fault') == 'FAKE-GATE'
    t7c = '9009' not in by.get('HADI-EAR', {}).get('rows', [])
    df = {x['row']: x['fault'] for x in res['dep_faults']}
    t7c = df.get('9009') == 'ORDER-ONLY' and '9010' not in df and df.get('9011') == 'ATOMIC-DEP'
    for name, v in [('ear-held->FAKE-GATE', t1), ('pdf-stamp->SOURCE ok', t2), ('unclassified->fault', t3),
                    ('ab-pick->FAKE-GATE', t4), ('ownership-note not held', t5), ('FINAL-RUN END ok', t6), ('row dep fanout', t7), ('machine-checkable pace fix->ATOMIC FAKE-GATE (13:13)', t7b),
              ('order-only hold->ORDER-ONLY, named input ok, ATOMIC input->ATOMIC-DEP (13:16)', t7c),
              ('dropped-hold note not counted as a hold', t7d)]:
        print(('PASS ' if v else 'FAIL ') + name); ok &= bool(v)
    # release: 9001 -> pending (not itself), 9004 -> parked FINAL-RUN (itself)
    rel = apply_release(res, ctx, '2026-12-14 13:30 EST')
    d1 = parse(os.path.join(ctx, '9001.md')); d4 = parse(os.path.join(ctx, '9004.md'))
    d8 = parse(os.path.join(ctx, '9008.md'))
    t8 = d8['status'] == 'pending' and d1['status'] == 'pending' and d4['status'] == 'parked' and 'FINAL-RUN' in d4.get('waiting_for', '')
    res2 = audit(ctx, reg)
    t9 = not any(b['fault'] == 'FAKE-GATE' for b in res2['blockers'])
    print(('PASS ' if t8 else 'FAIL ') + 'release applied (9001 pending, 9004 FINAL-RUN)', rel); ok &= t8
    print(('PASS ' if t9 else 'FAIL ') + 'no FAKE-GATE after release'); ok &= t9
    t11 = by.get('PLAN-FIRST', {}).get('class') == 'SOURCE' and by.get('PLAN-FIRST', {}).get('fault') is None and by.get('RECEIVER-PROOF', {}).get('class') == 'STRUCTURAL' and by.get('RECEIVER-PROOF', {}).get('fault') is None
    print(('PASS ' if t11 else 'FAIL ') + 'PLAN-FIRST SOURCE + RECEIVER-PROOF STRUCTURAL classified (TLDR-2342)'); ok &= t11
    t10 = res2['faults'] == 1  # only the unclassified one remains
    print(('PASS ' if t10 else 'FAIL ') + 'exit-1 condition still on unclassified', res2['faults']); ok &= t10
    shutil.rmtree(tmp)
    print('BOTTLENECK-SELFTEST', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    res = audit()
    if '--backfill' in sys.argv:
        stamp = now_ny().strftime('%Y-%m-%d %H:%M EST')
        res['backfilled'] = backfill(res, stamp=stamp)
        print('  backfilled depends_on:', len(res['backfilled']), ' '.join(res['backfilled']))
        res = audit()
    if '--release' in sys.argv:
        stamp = now_ny().strftime('%Y-%m-%d %H:%M EST')
        res['released'] = apply_release(res, stamp=stamp)
        res = {**audit(), 'released': res['released']}
    if '--write' in sys.argv:
        write_md(res)
    if '--json' in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        print(f"🚧 bottlenecks {res['generated_at']}: held rows {res['held_rows']} · blockers {len(res['blockers'])} · faults {res['faults']}")
        print(table(res))
        dfc = {}
        for x in res['dep_faults']:
            dfc[x['fault']] = dfc.get(x['fault'], 0) + 1
        print('  dependency faults (Hadi 13:16, depends_on):', dfc or 'none')
        for r in res['release']:
            print(f"  release {r['row']} {r['id']} ({r['blocker']}): {r['action']}" + ('' if r['apply_here'] else ' [AUDIO-BASE-100 worker owns]'))
        if res.get('released'):
            print('  released:', ' '.join(res['released']))
    sys.exit(1 if res['faults'] else 0)
