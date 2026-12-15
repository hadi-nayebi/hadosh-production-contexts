#!/usr/bin/env python3
"""lane_queue.py — LANES-1213 (Hadi 2026-12-13 16:11): side chats CONSUME laned rows; main chats mint+allocate.

  lane_queue.py <lane> [--n 10]   claimable rows for that lane, oldest tier first
  lane_queue.py --stats           per-lane pending/claimed/held/done-last-hour
  lane_queue.py --lane-of <row-file>   print derived lane (used by relabel)
  lane_queue.py overflow          spare-capacity picks: ESC deadline rows first, then context unit-PDF rows by approval order, then dispatcher rows
  lane_queue.py claim-review <who> [--n K] [--dry-run]
                                  claim oldest reviewable done-unreviewed rows; 0 claimed
                                  against a non-empty backlog exits 3 naming every skip
                                  (GATE-CLAIMREVIEW-EMPTY-0043)
  lane_queue.py settle-gap [--dry-run]  writer: flip auto-settled GAP rows to done + settled_by gate
  lane_queue.py reown-esc [--dry-run]   writer: past-dl unclaimed deadline rows (any id) auto-claimed/re-laned in fm; also run by the overflow wake itself (DASH-ESC-REOWN-0711 row 46147)
  lane_queue.py --test            planted test
  lane_queue.py check-review-targets <lane> <target+check text>
                                  mint-time gate (GATE-REVIEW-CLAIM-AT-MINT-1245):
                                  exit 30 if the text names review verdicts on a
                                  row live review-claimed (<30m) by another lane

Claimable = status pending, lane == <lane> (front-matter `lane:`; falls back to
FAMILY_LANE map when absent), not held (waiting_for names JSON-COMPARTMENTS or
FINAL-RUN, or status parked/waiting; AUDIO-BASE-100 is NOT a gate,
Hadi 2026-12-14 13:04), target_file present. That is the
only denominator --stats prints; NOEMA_NEXT's owner pending split and LANES.md
snapshots count different sets (owner vs lane, held included) and must not be
compared to claimable without naming the set (n-915).
Lanes: context, learning, reviews, noema, teamwork, dispatcher, main. Table: plans/hq/LANES.md.
Noema sublanes (n-911, adopted liaison 16:30): lane_queue.py noema-execute|noema-forward|
noema-reviews|noema-learning filters lane:noema rows by explicit `sublane:` or family
fallback, so her four chats do not race the head row. New lane:noema rows carry sublane:.
Compound lane (learning+reviews) = primary lane first token, never family fallback.
"""
import glob, os, re, sys, datetime, json
HERE = os.path.dirname(os.path.abspath(__file__))
CTX = os.environ.get('LANE_QUEUE_CTX') or os.path.join(HERE, '..', 'jobs', 'ctx')  # env override: planted consumer tests
BEATS = os.environ.get('LANE_QUEUE_BEATS') or HERE  # beat files plans/context/B###.md; env override for planted tests
LANES = ['context', 'learning', 'reviews', 'noema', 'teamwork', 'dispatcher', 'main']
SUBLANES = ['execute', 'forward', 'reviews', 'learning']
HOLD_KEYS = ('JSON-COMPARTMENTS', 'FINAL-RUN')  # AUDIO-BASE-100 removed: not a gate (Hadi 2026-12-14 13:04/13:13/13:16); holds come from depends_on, never build order
TIER_ORDER = {'T0': 0, 'T1': 1, 'T2': 2, 'T3': 3, 'T4': 4}

def family_lane(fam, rid):
    f = (fam or '').upper(); i = (rid or '').upper()
    k = f or i.split('-')[0]
    if k.startswith('UPDF') or k in ('REF', 'GAP', 'GAPCLOSE', 'C', 'CTX', 'CTXREV', 'W', 'DOC', 'UALT', 'RECIPE-STYLE', 'RECIPE', 'DATA') or i.startswith('UPDF'):
        return 'context'
    if k in ('REVIEW', 'VERIFY', 'REV') or i.startswith('REVIEW') or i.startswith('VERIFY') or k.endswith('-VERIFY'):
        return 'reviews'
    if k in ('OBSERVE', 'TOOLS', 'STD', 'LEARN', 'CODE', 'JSONC', 'REDTEAM') or i.startswith('JSONC') or i.startswith('REDTEAM'):
        return 'learning'
    if k in ('ASSET', 'AUD', 'AUD-STEM', 'AUDIO', 'TX', 'SKEL', 'EXEC', 'EXEC-ATOM', 'ATOM', 'LAYER', 'LAYER-BG', 'APPLY', 'JSON', 'ALT') or k.startswith('LAYER') or k.startswith('JSON-') or i.startswith('UPDF-APPLY'):
        return 'noema'
    if k in ('HQ', 'TEAMWORK', 'ALLOC'):
        return 'teamwork'
    if k in ('MANIFESTO', 'TLDR', 'CONVERGE', 'DASH'):
        return 'main'
    return 'dispatcher'   # FIX, CLK, and anything unrouted

def parse(path):
    try:
        t = open(path, errors='ignore').read(4000)
    except OSError:
        return None
    if not t.startswith('---'):
        return None
    fm = t.split('---', 2)[1]
    d = {}
    for line in fm.splitlines():
        m = re.match(r'^([A-Za-z_]+):\s*(.*)$', line)
        if m:
            k, v = m.group(1), m.group(2).strip().strip('"')
            if k in d:
                d.setdefault('_dup_keys', [])
                if k not in d['_dup_keys']: d['_dup_keys'].append(k)
                # GATE-DUP-FM-STRATEGY-0947 (48079): duplicate updated keeps
                # the FRESHEST stamp either order; stale-last manufactured
                # oldest14.2h/SURGE (rows 3303/3304/3119/3213/3262).
                if k == 'updated':
                    def _ts(x):
                        mm = re.search(r'(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)', x or '')
                        return mm.group(1) + ' ' + mm.group(2) if mm else ''
                    if _ts(v) <= _ts(d[k]): continue
                elif k != 'updated':
                    continue  # first wins for other dup keys (jobcommit refuses)
            d[k] = v
    d['_path'] = path
    return d

def sublane_of(d):
    # Only ever applied to lane:noema rows (claimable filters lane first), so a
    # Ravi-context UPDF row can never be stolen into noema-forward (n-915).
    s = (d.get('sublane') or '').strip().lower()
    if s in SUBLANES:
        return s
    fam = (d.get('family') or '').upper(); rid = (d.get('id') or '').upper()
    if rid.startswith('UPDF-APPLY') or fam.startswith('UPDF-APPLY'):
        return 'execute'
    # GAPCLOSE is producer close-out work (LANES.md: GAP/GAPCLOSE = context
    # producer), never the independent review: routing it to reviews would
    # destroy reviewer != producer (n-915 counter, adopted liaison 16:44).
    # Route to the producing sublane named in the id, else execute.
    if fam == 'GAPCLOSE' or rid.startswith('GAPCLOSE'):
        if '-FWD' in rid:
            return 'forward'
        if '-MAIN' in rid:
            return 'execute'  # Main is coordinator, not the Forward render holder (n-920, liaison 17:00)
        if '-LEARN' in rid:
            return 'learning'
        if '-REV' in rid:
            return 'reviews'
        return 'execute'
    # Review subtype in the id beats the UPDF family (UPDF-VERIFY is a
    # re-check, not a Forward build; family UPDF hides the subtype, n-915).
    if fam in ('REVIEW', 'VERIFY', 'REV') or 'VERIFY' in rid or rid.startswith(('REVIEW', 'REDTEAM')) or 'planted' in (d.get('target_file') or ''):
        return 'reviews'
    if fam.startswith('UPDF') or rid.startswith('UPDF'):
        return 'forward'
    if fam in ('OBSERVE', 'TOOLS', 'CODE', 'STD', 'LEARN', 'JSONC') or rid.startswith(('OBSERVE', 'TOOLS', 'JSONC')):
        return 'learning'
    return 'execute'  # ASSET/AUD/AUDIO/TX/SKEL/LAYER/ATOM/APPLY/CTX-ASSET/CTX-AUD and rest

def lane_of(d):
    l = (d.get('lane') or '').strip().lower()
    if l in LANES:
        return l
    if '+' in l and l.split('+')[0] in LANES:
        return l.split('+')[0]
    if l.startswith('noema-') and l[6:] in SUBLANES:
        return 'noema'
    # UPDF-APPLY is a build row (JSON) → noema; checked before generic UPDF
    if (d.get('id') or '').upper().startswith('UPDF-APPLY'):
        return 'noema'
    return family_lane(d.get('family'), d.get('id'))

# NS-FAMILY-LAYER (row 22910, NORTH_STAR 2026-12-13 17:09): every open family
# maps to exactly one North Star layer; process-only families are retire candidates.
LAYERS = ['conversation','context','transcript','pdf','json-audio','json-background',
          'json-elements','json-animation','render','engine','scrutiny','process']
FAMILY_LAYER = {
 'CONVERGE':'conversation',
 'GAP':'context','GAPCLOSE':'context','REF':'context','CTX':'context','CTXREV':'context',
 'DOC':'context','DATA':'context','W':'context','C':'context','P':'context','HAND':'context',
 'L':'context','H':'context','RES':'context','CPT':'context','STYLE':'context',
 'RECIPE-style':'context','RECIPE':'context',
 'TX':'transcript',
 'UPDF':'pdf','UPDF-VERIFY':'pdf','UPDF-MATCH':'pdf','UPDF-COMIC':'pdf','UPDF-FRAMES':'pdf',
 'UPDF-PANELS':'pdf','UPDF-DESC':'pdf','UALT':'pdf',
 'AUD':'json-audio','AUDIO':'json-audio','AUD-STEM':'json-audio','SKEL':'json-audio','CLK':'json-audio',
 'LAYER-BG':'json-background','LAYER-space':'json-background',
 'ASSET':'json-elements','LAYER-assets':'json-elements','LAYER':'json-elements','ATOM':'json-elements',
 'EXEC-ATOM':'json-elements','PLAN-ATOM-space':'json-elements','PLAN-ATOM-text':'json-elements',
 'BUILD':'json-elements','UPDF-APPLY':'json-elements','EXEC':'json-elements','(none)':'json-elements',
 'LAYER-camera':'json-animation','LAYER-pulses':'json-animation','LAYER-pace':'json-animation',
 'PLAN-ATOM-camera':'json-animation','PLAN-ATOM-pulse':'json-animation','ALT':'json-elements',
 'TOOLS':'engine','CODE':'engine','JSON':'engine','JSONC':'engine',
 'OBSERVE':'scrutiny','REVIEW':'scrutiny','VERIFY':'scrutiny','VERIFY-ATOM':'scrutiny','REDTEAM':'scrutiny',
 'FIX':'process','MANIFESTO':'process','TLDR':'process','DASH':'process','TEAMWORK':'process',
 'GATE':'process','HQ':'process','ALLOC':'process',
}
OPEN_STATUSES = ('pending','claimed','running','parked','waiting','waiting-context','done-unreviewed')
def layer_of(d):
    fam = (d.get('family') or '(none)').strip()
    if fam in FAMILY_LAYER: return FAMILY_LAYER[fam]
    f = fam.upper(); i = (d.get('id') or '').upper()
    if f.startswith('UPDF-APPLY'): return 'json-elements'
    if f.startswith('UPDF') or i.startswith('UPDF'): return 'pdf'
    if 'BG' in f: return 'json-background'
    if any(k in f for k in ('CAMERA','PULSE','PACE','ANIM')): return 'json-animation'
    if f.startswith('LAYER') or f.startswith('ATOM') or 'ASSET' in f: return 'json-elements'
    if any(k in f for k in ('AUD','SKEL','CLK')): return 'json-audio'
    if f.startswith('TX'): return 'transcript'
    if any(k in f for k in ('REVIEW','VERIFY','OBSERVE','REDTEAM')): return 'scrutiny'
    if any(k in f for k in ('TOOL','CODE','JSON')): return 'engine'
    if any(k in f for k in ('GAP','CTX','REF','DOC','DATA','STYLE','RECIPE')): return 'context'
    return 'process'
def layer_counts():
    from collections import Counter
    fam = Counter(); lay = Counter()
    for d in rows():
        if d.get('status') in OPEN_STATUSES:
            fam[(d.get('family') or '(none)').strip()] += 1
            lay[layer_of(d)] += 1
    return fam, lay

def _work_discriminator(rid):
    # NOEMA-QUEUE-CLEAN-1702: LAYER/ATOM rows are numbered slices of one
    # beat (1 background, 2 assets, 3 camera, 4 pulses, 5 declaration;
    # ATOM-<beat>-<n> likewise). Same target+beat with a different slice
    # number is sequential work, never a duplicate: 3439-3442
    # LAYER-B086d-1..4 all flagged STALE? by done LAYER-B086D-5-R, and
    # Noema's Execute lane idled nine wakes skipping flagged head rows.
    m = re.match(r'(LAYER|ATOM)-(B\d+(?:\.\d+)?[A-Z]?)-(\d+)R?(?:-X|-R)?$',
                 (rid or '').upper())
    return m.groups() if m else None

def _stale_work_differs(d, o):
    wd, wo = _work_discriminator(d.get('id')), _work_discriminator(o.get('id'))
    if wd and wo:
        return wd != wo
    if wd and wo:
        return wd != wo
    if bool(wd) != bool(wo):
        return True  # B072-PICTURE-NODES (picture nodes) vs done ATOM-B072-1 (skeleton slice)
    # Beat-named work vs a done row that never named the beat is different
    # work (NEEDS-STEM-B050-0615 vs done N-169-R paste on B050.md). Rows
    # neither naming the beat keep the old same-target+beat flag
    # (VERIFY-DUP-2 vs ANCHOR-U99-P6 on VERIFY.md still flags).
    beat = (d.get('beat') or '').upper()
    if beat and ((beat in (d.get('id') or '').upper()) != (beat in (o.get('id') or '').upper())):
        return True
    # A VERIFY/REVIEW row checks work; a done non-verify row on the same
    # shared target+beat is its prerequisite, not its duplicate
    # (UPDF-VERIFY-U98-2 vs done ANCHOR-U98-P2 on VERIFY.md).
    _v = lambda x: 'VERIFY' in (x.get('id') or '').upper() or 'REVIEW' in (x.get('id') or '').upper()
    if _v(d) and not _v(o):
        return True
    # Beat files are shared append targets (like VERIFY.md): dozens of
    # sequential rows target plans/context/B050.md, so same target+beat
    # there proves nothing (NEEDS-STEM-B050-0615 vs done CTX-ASSET-B050).
    if re.fullmatch(r'plans/context/B\d+(?:\.\d+)?[a-z]?\.md', d.get('target_file') or ''):
        return True
    # GATE-SHARED-TOOL-STALE-1843 (teamwork audit133): shared tool/mailbox
    # targets (plans/context/*.py, plans/hq/HQ.json) host sequential gate/fix
    # rows; same target+beat=ALL flagged TLDR starve rows 57890/57937 stale
    # vs unrelated done rows, so teamwork queue read 0 claimable while
    # --stats said 2. Different check text = different work; near-identical
    # check (>=80% token overlap) still flags as duplicate.
    if re.fullmatch(r'plans/context/[^/]+\.py|plans/hq/HQ\.json', d.get('target_file') or ''):
        _tok=lambda x:set(re.findall(r'[a-z0-9]+',(x or '').lower()))
        a,b=_tok(d.get('check')),_tok(o.get('check'))
        if a and b and len(a&b)/max(1,min(len(a),len(b))) < 0.8:
            return True
        if not a or not b:
            return (d.get('id') or '') != (o.get('id') or '')
    return False

def stale_flag(d, all_rows):
    # topic110 (n-926/n-930, adopted liaison 17:10): flag, never auto-close.
    # A pending row whose reviewed target already flipped, or whose target_file
    # is already the target of a done row, is probably a stale redo/duplicate
    # mint (6098, REVIEW-12820-1213). Worker verifies from files, then stamps
    # stale/duplicate-close with no duplicate credit; queue only surfaces it.
    # GATE-STALE-REDO-0643 (L-751): a pending redo of a done (eff-no)
    # original is owed work, never stale: redo_of fm naming a done row,
    # or -R id with a cause. Without this, U02 frame redos 45098/45145/
    # 45192/45239 all flagged STALE? and invited duplicate-close.
    _redo = (d.get('redo_of') or '').strip()
    if _redo and any(str(o.get('status','')).startswith('done') and _redo in (o.get('id',''), str(o.get('row',''))) for o in all_rows):
        return ''
    if (d.get('id') or '').endswith('-R') and (d.get('cause') or '').strip():
        return ''
    rr = (d.get('reviews_row') or '').strip()
    for o in all_rows:
        if o is d or not str(o.get('status', '')).startswith('done'):
            continue
        if rr and rr in (o.get('row', ''), o.get('_path', '').rsplit('/', 1)[-1][:-3]):
            return f"STALE? reviews_row {rr} already {o.get('status')}"
        if d.get('target_file') and d['target_file'] == o.get('target_file') and d.get('id') != o.get('id'):
            # Shared append targets (VERIFY.md, REF.md) host many sequential
            # rows: same file alone is not stale (CTXREV-1913: 14 UPDF-VERIFY
            # rows flagged though each verifies a different APPLY row).
            # Stale only when the work itself repeats: same verifies, or
            # neither verifies and same beat.
            dv, ov = (d.get('verifies') or '').strip(), (o.get('verifies') or '').strip()
            if dv or ov:
                if dv and dv == ov:
                    return f"STALE? verifies {dv} already done by {o.get('id')}"
                if not dv and ov and 'VERIFY' in (d.get('id') or '').upper() \
                        and 'VERIFY' in (o.get('id') or '').upper() \
                        and (d.get('beat') or '') == (o.get('beat') or ''):
                    return f"STALE? target already done by {o.get('id')}"
            elif (d.get('beat') or '') == (o.get('beat') or ''):
                # CTXREV-0413-1214: distinct approved-panel anchors on one beat
                # (ANCHOR-U04-P6/P7/P8) are sequential panels, not duplicates;
                # same-target+beat flagged all 10 U04 anchors STALE though
                # their panel blocks were absent. Panel suffix must match.
                import re as _re
                _pd = _re.search(r'-P(\d+)$', d.get('id') or '')
                _po = _re.search(r'-P(\d+)$', o.get('id') or '')
                if _pd and (not _po or _pd.group(1) != _po.group(1)):
                    continue
                if _stale_work_differs(d, o):
                    continue  # NOEMA-QUEUE-CLEAN-1702: different slice/family, sequential work
                # CTXREV-2143: a keyed row (key: anchor-B021) is new work on a
                # beat file an older unkeyed/different-key row already touched
                # (UPDF-APPLY-U03-1..8 flagged stale, unit_pdf grep=0). Stale
                # only when keys match (both absent counts as match).
                if (d.get('key') or '').strip() == (o.get('key') or '').strip():
                    return f"STALE? target already done by {o.get('id')}"
    return ''

def target_claimed_flag(d, all_rows):
    # CTXREV-1513-1214: component rows sharing one artifact (U6 v5
    # 53609/53649/53729 under claimed parent 53008 rendering all panels)
    # read as fresh claimable work; claiming one starts a duplicate render.
    # Flag pending rows whose target_file+beat is already claimed/running
    # by another row: verify/spec-check only, never a second producer.
    if d.get('status') != 'pending' or not d.get('target_file'):
        return ''
    for o in all_rows:
        if o is d or o.get('status') not in ('claimed', 'running'):
            continue
        if o.get('target_file') == d['target_file'] and (o.get('beat') or '') == (d.get('beat') or '') and o.get('id') != d.get('id'):
            return f"TARGET-CLAIMED by {o.get('id')} row {os.path.basename(o.get('_path',''))[:-3]}: verify only, no duplicate producer"
    return ''

def result_landed_flag(d):
    # CTXREV-2243-1214: ghost-flip released 62162 claimed->pending 22:33,
    # then the producer result landed 22:36 in the body while status stayed
    # pending, so the queue re-served finished work as its only claimable
    # row. A pending row whose body already carries a dated `result` line
    # is settle-first (flip done citing it), never fresh production.
    if d.get('status') != 'pending' or not d.get('_path'):
        return ''
    try:
        body = open(d['_path'], errors='ignore').read()
    except OSError:
        return ''
    m = re.search(r'^result (\d{4}-\d\d-\d\d \d\d:\d\d)', body, re.M)
    return f"RESULT-LANDED {m.group(1)}: settle done citing body result, do not re-produce" if m else ''

def held(d):
    w = (d.get('waiting_for') or '') + ' ' + (d.get('status') or '')
    return any(k in w for k in HOLD_KEYS) or d.get('status') in ('parked', 'waiting', 'waiting-context')

_ROWS_CACHE = {}
def rows():
    if CTX not in _ROWS_CACHE:
        _ROWS_CACHE[CTX] = [d for d in (parse(p) for p in glob.glob(os.path.join(CTX, '*.md'))) if d]
    return list(_ROWS_CACHE[CTX])

def verifies_unlanded(d, by_id):
    # CTXREV-2020: a VERIFY row is not claimable before the work it verifies
    # lands. 7187/7189/7191/7195/7197/7199 sat claimable at the queue head
    # while their APPLY rows were pending or parked FINAL-RUN; a worker
    # claiming one can only fake-pass or burn a slot. Unknown verifies
    # target (no such row) stays claimable: cannot prove it unlanded.
    v = (d.get('verifies') or '').strip()
    if not v:
        return False
    o = by_id.get(v)
    return o is not None and not str(o.get('status', '')).startswith('done')

def verify_anchor_unlanded(d, allr):
    # GATE-VERIFY-ANCHOR-DEP-0813 (row 46969, L-762, learn0847-1214): a
    # VERIFY row naming panels / a beat is held while any ANCHOR-<unit>-P<n>
    # for that beat (or named in its check) is pending/claimed. REV-0813:
    # UPDF-VERIFY-U05-3/4 sat claimable while ANCHOR P120/P121/P9 were
    # pending past dl, so Reviews burned lease on FAIL-with-owner. No
    # matching ANCHOR rows = claimable (absence is not proof of unlanded).
    rid=(d.get('id') or '').upper(); fam=(d.get('family') or '').upper()
    if 'VERIFY' not in rid and 'VERIFY' not in fam:
        return False
    mu=re.search(r'-U(\d{1,2})(?:-|$)', rid)
    if not mu:
        return False
    unit=mu.group(1).zfill(2); beat=(d.get('beat') or '').strip().upper()
    named=set(re.findall(r'\bP(\d+)\b', d.get('check') or ''))
    for o in allr:
        mo=re.fullmatch(r'ANCHOR-U(\d{1,2})-P(\d+)', (o.get('id') or '').upper())
        if not mo or mo.group(1).zfill(2)!=unit:
            continue
        if named and mo.group(2) not in named:
            continue
        if not named and beat and (o.get('beat') or '').strip().upper()!=beat:
            continue
        if not named and not beat:
            continue
        if not str(o.get('status','')).startswith('done'):
            return True
    return False

def waiting_other_unfinished(d, by_key):
    # REV-2113: a parent row whose waiting_for names OTHER rows that are not
    # done is held, however its own dl reads. 14893 STILL-REREVIEW-0924 sat
    # claimable in reviews while waiting_for 15753 (claimed) + 12701
    # (pending): claiming it can only fake-pass or burn the slot (same class
    # as verifies_unlanded). Self-refs (own row/id = own deadline) never hold;
    # unknown refs stay claimable (cannot prove unlanded).
    wf = d.get('waiting_for') or ''
    own = {str(d.get('row') or ''), str(d.get('id') or '')}
    for ref in re.findall(r'row ([A-Za-z0-9_-]+)', wf):
        if ref in own:
            continue
        o = by_key.get(ref)
        if o is not None and not str(o.get('status', '')).startswith('done'):
            return True
    return False

def gap_auto_settled(d, beat_text=None):
    """GATE-GAP-AUTOSETTLE-0413 (row 38851, L-732, learn0427-1214): a GAP row
    whose beat is already plan_ready with gaps_open 0 and no live OPEN line
    touching the row keyword is superseded-no-edit work: settled at queue
    time, never claimed, so it cannot burn a claim + verdict slot (6/6 of
    REV-0413: 5004/5006/5007/5009/5010/5015). A live OPEN keyword line, a
    missing/unreadable beat file, or gaps_open>0 keeps it claimable: absence
    of proof never settles. Queue-time exclusion only -- claimable() must not
    mutate row files in a read path (races); the explicit writer
    `lane_queue.py settle-gap` (settle_gap_rows) stamps done + settled_by gate."""
    fam=(d.get('family') or '').upper(); rid=(d.get('id') or '').upper()
    if fam!='GAP' and not rid.startswith(('GAP-','CTX-GAP-')):
        return False
    beat=(d.get('beat') or '').strip().upper()
    if not re.fullmatch(r'B\d{3}(\.\d+)?', beat):
        return False
    if beat_text is None:
        try:
            beat_text=open(os.path.join(BEATS, beat+'.md'), errors='ignore').read()
        except OSError:
            return False
    fm=beat_text.split('---',2)[1] if beat_text.startswith('---') and beat_text.count('---')>=2 else ''
    if not re.search(r'(?m)^plan_ready:\s*"?yes"?\s*$', fm):
        return False
    if not re.search(r'(?m)^gaps_open:\s*"?0"?\s*$', fm):
        return False
    kw=rid.rsplit('-',1)[-1].lower()
    for line in beat_text.splitlines():
        low=line.lower()
        if 'open' in low and 'closed' not in low and kw in low:
            return False
    return True


def settle_gap_rows(dry_run=False, now=None):
    """GATE-GAP-AUTOSETTLE-0413-R (row 40171): the named writer for
    gap_auto_settled rows. Explicit command only (`lane_queue.py settle-gap
    [--dry-run]`), never called from claimable()/any read path. Under flock,
    re-scans pending rows and flips each auto-settled GAP row to
    status: done + settled_by: "gate" (+ settled_at/updated, body note).
    Held and frozen-beat (B041-B048) rows are never flipped. Returns paths."""
    import fcntl
    now = now or _now_est()
    stamp = now.strftime('%Y-%m-%d %H:%M') + ' EST'
    os.makedirs(CTX, exist_ok=True)
    with open(os.path.join(CTX, '.settle-gap.lock'), 'w') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        _ROWS_CACHE.clear()
        settled = []
        for d in rows():
            if d.get('status') != 'pending' or held(d) or _frozen_beat(d) is not None:
                continue
            if not gap_auto_settled(d):
                continue
            settled.append(d['_path'])
            if not dry_run:
                _set_fm(d['_path'], {'status': 'done', 'settled_by': 'gate',
                                     'settled_at': stamp, 'updated': stamp})
                with open(d['_path'], 'a') as f:
                    f.write(f"\n- settled-by gate {stamp}: beat {d.get('beat')} plan_ready, gaps_open 0, no live OPEN keyword line (GATE-GAP-AUTOSETTLE-0413-R)\n")
        _ROWS_CACHE.clear()
        return settled

def esc_autoclaim_due(d, now=None):
    """GATE-ESC-AUTOCLAIM-0443 (row 40291, learn0507-1214): an ESC*/GATE-ESC*
    pending row within 15m of deadline (or past) with claimed_by empty is
    dispatcher-claimable regardless of its lane, so it cannot reach deadline
    unclaimed while the dispatcher listing hides it (M-04 leak: 35797 only
    refused re-dates, nothing claimed). Read-path surfacing only: the claim
    stamp (claimed_by: dispatcher-auto + lane dispatcher) is applied by the
    explicit claim writer, never by mutation here. Claimed rows and rows
    >15m out are untouched."""
    i=(d.get('id') or '').upper()
    if not (i.startswith('ESC-') or i.startswith('GATE-ESC')):
        return False
    ack=str(d.get('ack_owner') or '').strip()
    if ack and ack!='dispatcher':
        return False  # TLDR-2157: ack debt belongs to ack_owner; dispatcher-auto steal = bystander ack (L-864/L-873)
    if d.get('status')!='pending' or str(d.get('claimed_by') or '').strip():
        return False
    dl=deadline_of(d)
    if not dl:
        return False
    return (dl-(now or _now_est())).total_seconds() <= 15*60

def _dl_stamps(d):
    """All distinct deadline timestamps named in fm deadline: + waiting_for
    dl mentions, sorted. GATE-EAR-REDATE-CLAIM-1213 (row 49807) +
    GATE-EAR-REDATE-CLAIM-1213-R (row 50661, REV-1243 eff-no): live
    waiting_for carries SHORT stamps ('dl12:10 passed, re-owned dl13:10'),
    so parse dlHH:MM / dl HH:MM too, dated by the fm deadline date (else
    today EST) -- full-stamp-only parsing never fired on the live ear row."""
    out=set()
    for s in [d.get('deadline') or ''] + re.findall(r'dl (\d{4}-\d\d-\d\d \d\d:\d\d)', d.get('waiting_for') or ''):
        m=re.search(r'(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)', str(s))
        if m:
            try: out.add(datetime.datetime.strptime(m.group(1)+' '+m.group(2), '%Y-%m-%d %H:%M'))
            except ValueError: pass
    m=re.search(r'(\d{4}-\d\d-\d\d)', str(d.get('deadline') or ''))
    base=m.group(1) if m else _now_est().strftime('%Y-%m-%d')
    for hhmm in re.findall(r'\bdl\s?(\d\d:\d\d)\b', d.get('waiting_for') or ''):
        try: out.add(datetime.datetime.strptime(base+' '+hhmm, '%Y-%m-%d %H:%M'))
        except ValueError: pass
    return sorted(out)

def _redated_main_unclaimed(d, now):
    """GATE-EAR-REDATE-CLAIM-1213 (row 49807, teamwork audit120): ear 45051
    was re-dated dl12:10->12:40 before its dl passed, claimed_by empty, so
    the past-dl-only reown gate never fired -- re-dating defeated auto-claim.
    A pending lane-main non-ESC row whose named deadlines show >=2 distinct
    stamps with an earlier stamp already past (i.e. it was re-dated at least
    once past an original dl, latest still future) is stamped claimed_by
    main NOW, before the new dl. A future first deadline (single stamp) and
    non-main rows are untouched."""
    i=(d.get('id') or '').upper()
    if lane_of(d)!='main' or i.startswith('ESC-') or i.startswith('GATE-ESC'):
        return False
    if str(d.get('claimed_by') or '').strip():
        return False
    stamps=_dl_stamps(d)
    return len(stamps)>=2 and stamps[0]<=now<stamps[-1]

def reown_esc_rows(dry_run=False, now=None):
    """GATE-ESC-REOWN-0543 (row 41131) + DASH-ESC-REOWN-0711 (row 46147):
    the consuming wake actually claims/re-lanes past-dl rows, not only
    surfaces them. Two leaks made 41131 not consume: (1) no caller ever ran
    `reown-esc` (dispatcher step 0 runs `overflow` only), so this writer is
    now called by the overflow CLI itself, the wake that claims from it;
    (2) it only matched ESC-/GATE-ESC ids and skipped lane dispatcher, while
    strategy.py esc_unclaimed counts EVERY pending unclaimed deadline row
    (34787 AUDIO-* lane main dl07:10, ANCHOR-U05-* lane context dl08:00,
    AUDIO ear/music lane main dl08:10 all rotted past dl, reown dry-run 0).
    Under flock, each pending, non-held, non-frozen row with a target_file
    whose deadline_of() is past and claimed_by is empty is stamped in fm:
    non-main rows (and ESC-/GATE-ESC rows in any lane, dispatcher-consumable
    per esc_autoclaim_due) -> lane: dispatcher + claimed_by: dispatcher-auto;
    non-ESC lane-main rows (ear/live work is main-owned) -> claimed_by: main,
    lane stays main, deadline NOT re-dated, body note names the main slot.
    Status stays pending either way: the stamp is a named reservation the
    consuming wake must turn into a real claim+spawn (claimable() still lists
    pending rows), never a fake worker claim, and dispatch_busy (status
    claimed/running + claimed_by dispatcher) does not count it. A gate stamp
    still pending >60 min later is refreshed (reowned_at/updated + body
    note) so an auto-claim cannot itself rot silently. Claimed-by-a-worker,
    held, frozen, no-target and future-deadline rows are untouched.
    Returns claimed/re-owned paths."""
    import fcntl
    now = now or _now_est()
    stamp = now.strftime('%Y-%m-%d %H:%M') + ' EST'
    os.makedirs(CTX, exist_ok=True)
    with open(os.path.join(CTX, '.reown-esc.lock'), 'w') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        _ROWS_CACHE.clear()
        reowned = []
        for d in rows():
            if d.get('status') != 'pending' or held(d) or _frozen_beat(d) is not None:
                continue
            if not d.get('target_file'):
                continue  # unclaimable rows stay surfaced, never masked by a stamp
            dl = deadline_of(d)
            if not dl:
                continue
            redated = dl > now and _redated_main_unclaimed(d, now)
            if dl > now and not redated:
                continue  # future first-dl untouched; past-dl or re-dated-main only (row 49807)
            claimed = str(d.get('claimed_by') or '').strip()
            ack_pre = str(d.get('ack_owner') or '').strip()
            if claimed:
                # TLDR-2242: ack debt is not a worker claim (L-873): a pending
                # ack_owner row stamped claimed_by=ack_owner/dispatcher-auto by
                # this gate is shape-bad (comm_audit clears it, pusher expired-
                # handoff REFUSES past dl x13 22:42) -- repair immediately,
                # do not wait for the 60m stale-refresh.
                ack_shape_bad = bool(ack_pre) and claimed in (ack_pre, 'dispatcher-auto', 'main')
                # refresh only our own stale gate stamp; a worker claim is untouched
                if not ack_shape_bad and (d.get('reowned_by') != 'gate-esc-reown' or claimed not in ('dispatcher-auto', 'main')):
                    continue
                m = re.search(r'(\d{4}-\d\d-\d\d \d\d:\d\d)', d.get('reowned_at') or '')
                at = datetime.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M') if m else None
                if at and (now - at).total_seconds() <= 60 * 60 and not ack_shape_bad:
                    continue
            i = (d.get('id') or '').upper()
            lane = lane_of(d)
            ack = str(d.get('ack_owner') or '').strip()
            main_owned = (lane == 'main' and not (i.startswith('ESC-') or i.startswith('GATE-ESC'))) or bool(ack)
            ack_owner = ack if ack else 'main'
            reowned.append(d['_path'])
            if dry_run:
                continue
            if ack:
                # TLDR-2242 / L-873: ack row = debt, not a claim. lane=ack_owner,
                # claimed_by EMPTY, deadline extended now+30 and waiting_for dl
                # synced, so pusher expired-handoff and comm_audit shape agree.
                new_dl = (now + datetime.timedelta(minutes=30)).strftime('%Y-%m-%d %H:%M') + ' EST'
                wait = str(d.get('waiting_for') or '')
                wait = re.sub(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2} EST', new_dl, wait) if wait else \
                    f"row {os.path.basename(d['_path'])[:-3]} owner {ack_owner} dl {new_dl}: ack citing its exact id"
                wait = re.sub(r'owner \S+ dl', f'owner {ack_owner} dl', wait)
                _set_fm(d['_path'], {'lane': ack_owner, 'claimed_by': '', 'deadline': new_dl,
                                     'waiting_for': wait, 'reowned_by': 'gate-esc-reown',
                                     'reowned_at': stamp, 'updated': stamp})
                note = (f"\n- ack-debt repair gate {stamp}: past-dl ack row -> lane {ack_owner}, "
                        f"claimed_by cleared (L-873), dl extended {new_dl} (TLDR-2242)\n")
                # appended once by the shared writer below (65148: inner append duplicated it)
            elif main_owned:
                _set_fm(d['_path'], {'lane': ack_owner, 'claimed_by': ack_owner, 'reowned_by': 'gate-esc-reown',
                                     'reowned_at': stamp, 'updated': stamp})
                why = ("re-dated unclaimed lane main (earlier dl already past, latest future) -> "
                       "claimed_by main before new dl, re-date does not defeat auto-claim "
                       "(GATE-EAR-REDATE-CLAIM-1213 row 49807)" if redated else
                       "past-dl unclaimed lane main -> claimed_by main, ear/main-owned slot, "
                       "deadline not re-dated (DASH-ESC-REOWN-0711 row 46147)")
                note = f"\n- auto-claimed-for-main gate {stamp}: {why}\n"
            else:
                _set_fm(d['_path'], {'lane': 'dispatcher', 'claimed_by': 'dispatcher-auto',
                                     'reowned_by': 'gate-esc-reown',
                                     'reowned_at': stamp, 'updated': stamp})
                note = (f"\n- auto-claimed gate {stamp}: past-dl unclaimed lane {lane} -> "
                        f"dispatcher claimed_by dispatcher-auto, spawn on claim "
                        f"(DASH-ESC-REOWN-0711 row 46147)\n")
            with open(d['_path'], 'a') as f:
                f.write(note)
        _ROWS_CACHE.clear()
        return reowned

# GATE-REVIEW-CLAIM-AT-MINT-1245 (row 50614, L-803): 49927 was minted naming
# review targets 6472/6784, learning review-claimed both 12:43, and the queue
# still handed 49927 to teamwork, which flipped both under the live claim.
# A pending row whose check/target names review verdicts on named rows is
# held (not claimable, counted held) while any named row carries a live
# review_claimed_by (<30m) from another lane; minters run the same check via
# mint_review_target_block() / `check-review-targets` before minting.
# GATE-family rows are exempt: their work is the gate code, not a verdict
# flip, and their check legitimately names the planted example rows.
REVIEW_TARGET_CLAIM_TTL = 30
def _is_review_verdict_row(d):
    fam = (d.get('family') or '').upper(); rid = (d.get('id') or '').upper()
    if fam == 'GATE' or rid.startswith('GATE-'):
        return False
    if 'REVIEW' in fam or rid.startswith('REVIEW') or (d.get('reviews_row') or '').strip():
        return True
    text = ((d.get('target_file') or '') + ' ' + (d.get('check') or '')).lower()
    return bool(re.search(r'review[^.]{0,40}verdict|verdict[^.]{0,40}review'
                          r'|review(?:s|ing)?\b[^.]{0,40}\brows?\b', text))
def named_review_targets(d, by_key):
    """Rows named as review targets in reviews_row / target_file / check:
    ctx/<row>.md paths, 'row(s) N[/,M]', and N/M pairs (6472/6784) that
    exist. Unknown refs cannot prove a claim, so they never hold."""
    if not _is_review_verdict_row(d):
        return []
    text = (d.get('target_file') or '') + ' ' + (d.get('check') or '')
    refs = []
    def add(r):
        if r and r not in refs and r != str(d.get('row') or '') and r in by_key:
            refs.append(r)
    for r in re.findall(r'\d+', d.get('reviews_row') or ''):
        add(r)
    for r in re.findall(r'ctx/(\d+)\.md', text):
        add(r)
    for grp in re.findall(r'\brows?\s+(\d+(?:\s*[/,]\s*\d+)*)', text):
        for r in re.findall(r'\d+', grp):
            add(r)
    for a, b in re.findall(r'\b(\d{3,})/(\d{3,})\b', text):
        if a in by_key and b in by_key:
            add(a); add(b)
    return [by_key[r] for r in refs]
def review_target_claim_block(d, by_key, lane=None, now=None):
    """Refusal reason if a named review target is live-claimed by another
    lane (<30m; a holder stamp with no parseable time fails closed), else ''."""
    lane = (lane or lane_of(d)).lower()
    now = now or _now_est()
    for o in named_review_targets(d, by_key):
        holder = (o.get('review_claimed_by') or '').strip().split()
        if not holder:
            continue
        holder = holder[0].lower()
        if holder == lane or holder.startswith(lane + '-'):
            continue  # own lane's claim (incl. noema-<sublane> under noema)
        at = (o.get('review_claimed_at') or '').replace(' EST', '').strip()
        try:
            age_m = (now - datetime.datetime.strptime(at[:16], '%Y-%m-%d %H:%M')).total_seconds() / 60
        except ValueError:
            age_m = None
        if age_m is None or age_m < REVIEW_TARGET_CLAIM_TTL:
            return (f"named review target {o.get('row') or '?'} {o.get('id', '?')} "
                    f"review_claimed_by {holder} at {o.get('review_claimed_at', '?')} "
                    f"(<{REVIEW_TARGET_CLAIM_TTL}m, other lane) -- held, do not flip")
    return ''
def mint_review_target_block(lane, target_file='', check='', reviews_row='', now=None):
    """Mint-time form of the gate: a minter about to create a review row for
    <lane> passes its planned target/check; non-empty return = do not mint
    (or mint held) until the named target's claim expires."""
    by_key = {}
    for o in rows():
        by_key[str(o.get('id'))] = o
        if o.get('row'):
            by_key[str(o.get('row'))] = o
    d = {'family': 'REVIEW', 'lane': lane, 'target_file': target_file,
         'check': check, 'reviews_row': reviews_row}
    return review_target_claim_block(d, by_key, lane=lane, now=now)

def phantom_refs(d, by_key):
    """CONTROL-ADOPT phantom-row check (row 55103): explicit dependency refs
    (depends_on/waiting_for row:<n>|row <n>|ctx/<n>.md, reviews_row, verifies)
    naming a row/id with no file in the tree. Such a dependency can never
    land, so the row is not claimable (stale-head done rows exist in by_key
    and are NOT phantom). Self-refs excluded."""
    refs = set()
    for f in ('depends_on', 'waiting_for', 'reviews_row', 'verifies'):
        v = str(d.get(f) or '')
        refs |= set(re.findall(r'\brow[: ]+(\d{3,})\b', v))
        refs |= set(re.findall(r'ctx/(\d+)\.md', v))
        if f == 'reviews_row': refs |= set(re.findall(r'\d+', v))
        if f == 'verifies' and v.strip(): refs.add(v.strip())
    refs.discard(str(d.get('row'))); refs.discard(str(d.get('id')))
    return sorted(r for r in refs if r not in by_key)


def reserved_block(d, lane, now=None):
    """ESC-RESERVE-FOR-1848 (row 58097, n-1591/r-649): a row reserved_for a
    lane/worker until reserved_until is invisible to every other lane's
    claimable() (dispatcher overflow included) until expiry; the reserved
    lane itself still sees it. Expired/absent reservation never blocks."""
    rf=str(d.get('reserved_for') or '').strip()
    if not rf or rf==lane:
        return False
    m=re.search(r'(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)', str(d.get('reserved_until') or ''))
    if not m:
        return True
    try:
        until=datetime.datetime.strptime(m.group(1)+' '+m.group(2),'%Y-%m-%d %H:%M')
    except ValueError:
        return True
    return until > (now or _now_est())

def claimable(lane):
    sub = None
    if lane.startswith('noema-') and lane[6:] in SUBLANES:
        sub = lane[6:]; lane = 'noema'
    allr = rows(); by_id = {d.get('id'): d for d in allr}
    by_key = {}
    for d in allr:
        by_key[str(d.get('id'))] = d
        if d.get('row'): by_key[str(d.get('row'))] = d
    out = []
    done_rows = [o for o in allr if str(o.get('status', '')).startswith('done')]
    for d in allr:
        if d.get('status') != 'pending' or held(d) or not d.get('target_file'):
            continue
        if lane_of(d) != lane and not (lane == 'dispatcher' and esc_autoclaim_due(d)):
            continue  # GATE-ESC-AUTOCLAIM-0443: due ESC surfaces to dispatcher overflow any lane
        if reserved_block(d, lane):
            continue  # ESC-RESERVE-FOR-1848 row 58097: reserved rows are not stolen by other lanes
        if stale_flag(d, done_rows):
            continue  # NOEMA-QUEUE-CLEAN-1702: a truly stale duplicate (same slice/family, cited done row) is never claimable; flag-only surfacing idled Noema's Execute lane nine wakes. Retire/verify it, never claim it.
        if verifies_unlanded(d, by_id) or verify_anchor_unlanded(d, allr) or waiting_other_unfinished(d, by_key):
            continue
        if phantom_refs(d, by_key):
            continue  # CONTROL-ADOPT-1620 row55103: dependency row does not exist, never claimable
        if review_target_claim_block(d, by_key, lane=lane):
            continue  # GATE-REVIEW-CLAIM-AT-MINT-1245 L-803: named target live-claimed by another lane
        if gap_auto_settled(d):
            continue  # GATE-GAP-AUTOSETTLE-0413 L-732: superseded GAP, never claimed
        if _frozen_beat(d) is not None:
            continue  # CLAIMABLE-FROZEN CTXREV-0313-1214 + ESC-FROZEN-QUEUE-0430 (row 39891): non-release B041-B048 rows never claimable (no UPDF-family exemption); only the 53 APPLY_WAVE release rows pass _frozen_beat
        if sub and sublane_of(d) != sub:
            continue
        if lane == 'context' and main99_skip(d):
            continue
        out.append(d)
    out.sort(key=lambda d: priority_key(d, lane))
    return out

# PDF-PRIORITY-1803 (Hadi 2026-12-13 18:03, LANES.md § PDF APPROVAL PRIORITY): the PDF
# layer runs at the same priority as the JSON layer. Unit PDF rows sort by how near the
# unit is to Hadi's approval, ahead of GAP/REF rows; build before verify inside a unit.
# STORY-ORDER-1415 (Hadi 2026-12-14 14:15): units are approved IN STORY ORDER because the
# computer-scene visuals carry from one unit into the next (U7 consumes U6's carry_out).
UNIT_APPROVAL_ORDER = ['06', '07', '08', '09', '10', '11', '12', '13', '14']
def unit_of(d):
    i = (d.get('id') or '').upper(); t = d.get('target_file') or ''
    m = re.search(r'(?:^|[-_/])U(\d{1,2})(?=$|[-_/.A-Z])', i) or re.search(r'unit-(\d{1,2})', t)
    return m.group(1).zfill(2) if m else ''
def is_pdf_row(d):
    f = (d.get('family') or '').upper(); i = (d.get('id') or '').upper()
    return f.startswith('UPDF') or i.startswith('UPDF') or f == 'UALT'
def unit_rank(d):
    u = unit_of(d)
    return UNIT_APPROVAL_ORDER.index(u) if u in UNIT_APPROVAL_ORDER else len(UNIT_APPROVAL_ORDER)
def pdf_priority_key(d, lane):
    tier = TIER_ORDER.get(d.get('tier', 'T4'), 5); upd = d.get('updated', '')
    # ESC-FIRST (MAIN-BOTTLENECK-2212, Hadi 22:10): a liaison/main escalation converted to a row
    # (id ESC-*) carries a <=30 min deadline; it sorts ahead of every tier in every lane, else it
    # lands at queue position 76-81 and rots exactly like the message it replaced.
    if (d.get('id') or '').upper().startswith('ESC-'):
        return (-1, 0, 0, 0, upd)
    if lane in ('context', 'dispatcher', 'overflow') and is_pdf_row(d):
        i = (d.get('id') or '').upper()
        # CTXREV-2213-1213: UPDF-APPLY (anchoring an approved PDF) is PDF-line work,
        # after build/verify inside its unit but ahead of non-PDF rows; excluding it
        # put unit-less UALT-ABUNIT-1 (T2) ahead of T1 UPDF-APPLY-U03 rows at queue head.
        subtype = 3 if i.startswith('UALT') or (d.get('family') or '').upper()=='UALT' else 2 if i.startswith('UPDF-APPLY') else 1 if 'VERIFY' in i else 0  # GATE-APPLY-PRIORITY-1816: unit-less UALT A/B after APPLY anchoring
        return (0, unit_rank(d), subtype, tier, upd)
    return (2, 0, 0, tier, upd)

# PDF-PRIORITY-1815: units a main-chat worker is taking to 99% (ALLOCATION.md section
# "MAIN-CHAT 99% WORKERS", line "- U02, U03, U04: ...") are skipped by every context/overflow
# consumer, so lane crons never duplicate that worker. Remove a unit from the list when shown to Hadi.
ALLOC = os.environ.get('LANE_QUEUE_ALLOC') or os.path.join(HERE, '..', 'hq', 'ALLOCATION.md')
_M99 = {}
def main99_units():
    if ALLOC in _M99: return _M99[ALLOC]
    units = set()
    try:
        txt = open(ALLOC).read()
        i = txt.find('## MAIN-CHAT 99% WORKERS')
        if i >= 0:
            sec = txt[i:i+3] + txt[i+3:].split('\n## ', 1)[0]
            for line in sec.splitlines()[1:]:
                if line.startswith('- ') and ':' in line:
                    units |= {u.zfill(2) for u in re.findall(r'\bU(\d{1,2})\b', line.split(':', 1)[0])}
    except OSError:
        pass
    # U04-RELEASE-0344: an APPROVED unit is never a main-chat 99% unit; the stale U04 line hid its 44
    # release rows from Context. Approval file on disk wins over the prose list.
    units = {u for u in units if not glob.glob(os.path.join(CTX, '..', '..', 'context', 'units', f'unit-{u}-APPROVED-v*.pdf'))}
    _M99[ALLOC] = units
    return units
def main99_skip(d):
    u = unit_of(d)
    return bool(u) and u in main99_units() and (is_pdf_row(d) or 'units/unit-' in (d.get('target_file') or ''))

# PRIORITY-2222 (Hadi 2026-12-13 22:20: "pick up jobs based on their age and seniority and
# importance … reviews waiting the longest cleared first; use whatever is objectively best").
# Objective order for every lane's claimable rows:
#   1. importance = how many other open rows wait on this one (unblocks the most first);
#   2. PDF-approval order (Hadi 18:03) before T0 (foundational layer) before the rest by tier;
#   3. age = oldest first (created:, else updated:), so nothing starves.
# The review backlog (done-unreviewed) is listed oldest-first in EVERY lane's output; while it
# holds >40 rows each lane run spends >=1 of its lease on the oldest rows it did not produce.
_BLOCKS = {}
def blocks_count(d):
    if _BLOCKS.get('__ctx__') != (CTX, id(_ROWS_CACHE.get(CTX))):
        _BLOCKS.clear(); _BLOCKS['__ctx__'] = (CTX, id(_ROWS_CACHE.get(CTX)))
        for o in rows():
            if o.get('status') in ('done', 'done-unreviewed', 'retired', 'duplicate'):
                continue
            for ref in re.findall(r'[A-Za-z0-9][A-Za-z0-9_.-]+', o.get('waiting_for') or ''):
                _BLOCKS[ref] = _BLOCKS.get(ref, 0) + 1
    return max(_BLOCKS.get(str(d.get('id') or ''), 0), _BLOCKS.get(str(d.get('row') or ''), 0))
def age_key(d):
    return str(d.get('created') or d.get('updated') or '9999')
def priority_key(d, lane):
    tier = TIER_ORDER.get(d.get('tier', 'T4'), 5)
    pk = pdf_priority_key(d, lane)
    cls = 0 if pk[0] == 0 else (1 if tier == 0 else 2)  # PDF approval order stays ahead (PDF-PRIORITY-1803), then T0
    esc = 0 if (d.get('id') or '').upper().startswith('ESC-') else 1  # ESC-FIRST (<=30 min deadlines) stays on top
    # GATE-DL-QUEUE-HEAD-1744 (row 56526, teamwork audit131): overflow() led with
    # due deadline rows but claimable(<lane>) sorted only ESC-* first, so
    # 55444/55564 (dl17:45) and 41451..41571 (dl18:00) never led the dispatcher
    # queue head (T0 locks did) and rotted to auto-claim. Any pending row due
    # <=30m/past (deadline_of, any id) now leads its own lane queue, earliest dl first.
    dl = deadline_of(d)
    due = (0, dl.strftime('%Y-%m-%d %H:%M')) if dl and dl <= _now_est() + datetime.timedelta(minutes=30) else (1, '')
    # GATE-DL-QUEUE-HEAD-1813-R (row 57048): esc sat AFTER the dl string, so a
    # due ESC-* row (56606 dl18:18, claimed_by empty) was buried past head10
    # behind every past-dl non-ESC row. ESC-first is the standing rule
    # (pdf_priority_key): due ESC leads due non-ESC, earliest dl inside each.
    return (due[0], esc if due[0] == 0 else 1, due[1], -blocks_count(d), cls, pk[1], pk[2], tier, age_key(d))

def deadline_of(d):
    """ESC-CLAIM-BEFORE-DL-0235 (row 34392): a re-own written only in
    waiting_for never moved fm `deadline:`, so the machine deadline stayed
    stale-past (10398/10512/10618 claimed past fm dl, before re-owned dl).
    The deadline is the LATEST of fm deadline: and every waiting_for dl."""
    cand = []
    for s in [d.get('deadline') or ''] + re.findall(r'dl (\d{4}-\d\d-\d\d \d\d:\d\d)', d.get('waiting_for') or ''):
        m = re.search(r'(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)', str(s))
        if m:
            try: cand.append(datetime.datetime.strptime(m.group(1) + ' ' + m.group(2), '%Y-%m-%d %H:%M'))
            except ValueError: pass
    return max(cand) if cand else None

def overflow(now=None, window_min=30):
    """Spare-capacity picks (dispatcher overflow). ESC-CLAIM-BEFORE-DL-0235
    (row 34392): overflow used to lead only with ESC-* rows from
    claimable('dispatcher'), so non-ESC deadline rows (DASH-*/TX-*) and ESC
    rows laned main/noema (31722 lane:main claimed 8 min past dl01:40) never
    appeared in the listing the dispatcher claims from. Now EVERY pending
    deadline row due <=30 min/past (deadline_of, any id prefix, any lane)
    leads: dispatcher-claimable ones first (claimable dispatcher rows +
    overflow context PDF rows), then other-lane ones NAMED
    unclaimable-by-dispatcher with their lane -- never silently absent --
    then remaining ESC dispatcher rows, context PDF rows, dispatcher rows."""
    now = now or _now_est()
    pdf = [d for d in claimable('context') if is_pdf_row(d)]
    disp = claimable('dispatcher')
    claimable_paths = {d['_path'] for d in disp + pdf}
    due_claim, due_other = [], []
    for d in rows():
        if d.get('status') != 'pending':
            continue
        dl = deadline_of(d)
        if not dl or (dl - now).total_seconds() > window_min * 60:
            continue
        d['_dl'] = dl
        if d['_path'] in claimable_paths:
            auto = ' AUTO-CLAIMED dispatcher-auto spawn-now' if str(d.get('claimed_by') or '') == 'dispatcher-auto' else ''
            d['_overflow_note'] = f"DEADLINE dl{dl:%H:%M} claimable-by-dispatcher{auto}"
            due_claim.append(d)
        else:
            why = []
            if held(d): why.append('held')
            _rb = review_target_claim_block(d, {str(o.get('row')): o for o in rows() if o.get('row')}, lane='dispatcher')
            if _rb: why.append(_rb)
            if not d.get('target_file'): why.append('no target_file')
            if str(d.get('claimed_by') or '').strip(): why.append(f"claimed_by={d['claimed_by']}")
            try:
                if 8484 <= int(d.get('row') or 0) <= 8654: why.append('main-chat PDF range 8484-8654')
            except (TypeError, ValueError): pass
            d['_overflow_note'] = (f"DEADLINE dl{dl:%H:%M} UNCLAIMABLE-BY-DISPATCHER lane={lane_of(d)}"
                                   + (f" ({'; '.join(why)})" if why else ''))
            due_other.append(d)
    due_claim.sort(key=lambda d: (0 if (d.get('id') or '').upper().startswith('ESC-') else 1, d['_dl'], age_key(d)))  # GATE-DL-QUEUE-HEAD-1813-R row 57048: overflow head matches claimable head
    due_other.sort(key=lambda d: (d['_dl'], age_key(d)))
    seen = {d['_path'] for d in due_claim + due_other}
    # ESC-FIRST-2240: dispatcher ESC rows without a due/parseable deadline still lead the rest.
    esc = [d for d in disp if str(d.get('id', '')).startswith('ESC-') and d['_path'] not in seen]
    seen |= {d['_path'] for d in esc}
    rest = [d for d in pdf + disp if d['_path'] not in seen]
    return due_claim + due_other + esc + rest

def stale_claims(mins=90):
    """Claimed/running rows whose updated stamp is >mins old (CTXREV-2043: 12880 sat claimed 18:00->20:22 with renders done)."""
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).replace(tzinfo=None)
    out = []
    for d in rows():
        if d.get('status') not in ('claimed', 'running'): continue
        m = re.search(r'(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})', d.get('updated') or '')
        if not m: continue
        age = (now - datetime.datetime.fromisoformat(m.group(1) + ' ' + m.group(2))).total_seconds() / 60
        if age > mins: out.append((d, int(age)))
    return sorted(out, key=lambda x: -x[1])

def stats():
    now = datetime.datetime.now()
    S = {l: dict(pending=0, claimable=0, held=0, claimed=0, done_1h=0) for l in LANES}
    allr = rows(); by_id = {d.get('id'): d for d in allr}
    by_key = {}
    for d in allr:
        by_key[str(d.get('id'))] = d
        if d.get('row'): by_key[str(d.get('row'))] = d
    for d in allr:
        l = lane_of(d); st = d.get('status', '')
        if st == 'pending':
            S[l]['pending'] += 1
            if held(d) or verifies_unlanded(d, by_id) or waiting_other_unfinished(d, by_key) or review_target_claim_block(d, by_key, lane=l) or (_frozen_beat(d) is not None and not str(d.get('family','')).startswith('UPDF')): S[l]['held'] += 1
            elif d.get('target_file'): S[l]['claimable'] += 1
        elif st == 'parked' and any(k in (d.get('waiting_for') or '') for k in HOLD_KEYS):
            S[l]['held'] += 1
        elif st in ('claimed', 'running'):
            S[l]['claimed'] += 1
        elif st.startswith('done'):
            if now.timestamp() - os.path.getmtime(d['_path']) < 3600:
                S[l]['done_1h'] += 1
    return S

def test():
    import tempfile, shutil
    global CTX, BEATS
    tmp = tempfile.mkdtemp(); old = CTX; CTX = tmp
    # GATE-GAP-AUTOSETTLE-0413-R: isolate ALL planted rows from real beat
    # files (GAP-B042-FROZEN auto-settled against real settled B042.md);
    # empty beats dir -> missing beat never settles, deterministic --test.
    old_beats_all = BEATS; BEATS = os.path.join(tmp, 'beats'); os.makedirs(BEATS)
    def w(n, fm): open(os.path.join(tmp, n + '.md'), 'w').write('---\n' + fm + '\n---\nbody\n')
    w('1', 'id: UPDF-FIX-U99\nfamily: UPDF-FIX\nstatus: pending\ntarget_file: "x"\ntier: T2')
    w('2', 'id: LAYER-B999\nfamily: LAYER\nstatus: pending\ntarget_file: "x"\nwaiting_for: "JSON-COMPARTMENTS"')
    w('3', 'id: GAP-B001\nfamily: GAP\nstatus: pending')                      # no target → not claimable
    w('4', 'id: FIX-1\nfamily: FIX\nlane: context\nstatus: pending\ntarget_file: "y"')  # explicit lane wins
    w('5', 'id: UPDF-APPLY-U04-13\nrow: 36397\nfamily: UPDF-APPLY\nbeat: B048\nstatus: pending\ntarget_file: "z"')  # ESC-FROZEN-QUEUE-0430: exact APPLY_WAVE release pair
    w('6', 'id: UPDF-FIX-U13\nfamily: UPDF\nlane: noema\nstatus: pending\ntarget_file: "p"')
    w('7', 'id: ASSET-X\nfamily: ASSET\nlane: noema\nsublane: reviews\nstatus: pending\ntarget_file: "q"')
    w('8', 'id: JSON-COMPARTMENTS\nfamily: JSON\nlane: learning+reviews\nstatus: pending\ntarget_file: "r"')
    w('9', 'id: REDTEAM-30\nfamily: REDTEAM\nlane: noema\nstatus: pending\ntarget_file: "plans/context/planted/x.md"')
    w('10', 'id: GAPCLOSE-FWD9999-1213\nfamily: GAPCLOSE\nlane: noema\nstatus: pending\ntarget_file: "g"')
    w('11', 'id: UPDF-VERIFY-U99\nfamily: UPDF\nlane: noema\nstatus: pending\ntarget_file: "h"')
    w('12', 'id: GAPCLOSE-XYZ-1213\nfamily: GAPCLOSE\nlane: noema\nstatus: pending\ntarget_file: "i"')
    w('13', 'id: GAPCLOSE-MAIN9999-1213\nfamily: GAPCLOSE\nlane: noema\nstatus: pending\ntarget_file: "j"')
    w('14', 'id: DONE-1\nrow: 14\nfamily: UPDF\nstatus: done\ntarget_file: "k"')
    w('15', 'id: REVIEW-14\nfamily: REVIEW\nlane: noema\nstatus: pending\nreviews_row: 14\ntarget_file: "plans/jobs/ctx/14.md"')
    # PDF-PRIORITY-1803 planted rows: U06 (approval-nearest, U1-5 approved) UPDF outranks U11 UPDF and a GAP row; held U02 stays unclaimable
    w('16', 'id: UPDF-FIX-U11-FRESH\nfamily: UPDF\nlane: context\nstatus: pending\ntarget_file: "plans/context/units/unit-11/x.pdf"\ntier: T0\nupdated: "2026-01-01"')
    w('17', 'id: GAP-B050-X\nfamily: GAP\nlane: context\nstatus: pending\ntarget_file: "plans/context/B050.md"\ntier: T0\nupdated: "2026-01-01"')
    w('18', 'id: UPDF-MATCH-PRIO\nfamily: UPDF-MATCH\nlane: context\nstatus: pending\ntarget_file: "plans/context/units/unit-06/consolidation.json"\ntier: T3\nupdated: "2026-12-31"')
    w('19', 'id: UPDF-FIX-U02-HELD\nfamily: UPDF\nlane: context\nstatus: pending\nwaiting_for: JSON-COMPARTMENTS\ntarget_file: "q"')
    global ALLOC
    oldA = ALLOC; ALLOC = os.path.join(tmp, 'ALLOC.md'); _M99.clear()
    open(ALLOC, 'w').write('# x\n## MAIN-CHAT 99% WORKERS (test)\n- U03: main worker\n## NEXT\n- U02: not this section\n')
    w('20', 'id: UPDF-DESC-U03-OLD\nfamily: UPDF\nlane: context\nstatus: pending\ntarget_file: "plans/context/units/unit-03/desc_v1.json"\ntier: T0')
    w('60', 'id: DUPFM-STALE-LAST\nfamily: FIX\nstatus: done\ntarget_file: "dupfm-x"\nupdated: "2026-12-14 09:38 EST"\nupdated: "2026-12-13 19:30 EST"')
    w('61', 'id: DUPFM-STALE-FIRST\nfamily: FIX\nstatus: done\ntarget_file: "dupfm-x"\nupdated: "2026-12-13 19:30 EST"\nupdated: "2026-12-14 09:38 EST"')
    allr = list(rows())
    by_id = {d['id']: d for d in allr}
    _dup_ok = by_id['DUPFM-STALE-LAST']['updated'].startswith('2026-12-14 09:38') and by_id['DUPFM-STALE-FIRST']['updated'].startswith('2026-12-14 09:38') and by_id['DUPFM-STALE-LAST'].get('_dup_keys') == ['updated']
    print('DUP-FM-FRESHEST', 'PASS' if _dup_ok else 'FAIL', by_id['DUPFM-STALE-LAST'].get('updated'), by_id['DUPFM-STALE-FIRST'].get('updated'))
    cq = [d['id'] for d in claimable('context')]
    ok_m99 = (main99_units() == {'03'} and 'UPDF-DESC-U03-OLD' not in cq
              and 'UPDF-DESC-U03-OLD' not in [d['id'] for d in overflow()] and 'UPDF-MATCH-PRIO' in cq)
    print('MAIN99-SKIP', 'PASS' if ok_m99 else 'FAIL', sorted(main99_units()))
    ok_prio = (cq.index('UPDF-MATCH-PRIO') < cq.index('UPDF-FIX-U11-FRESH') < cq.index('GAP-B050-X')
               and 'UPDF-FIX-U02-HELD' not in cq and unit_of(by_id['UPDF-MATCH-PRIO']) == '06'
               and unit_of(by_id['UPDF-FIX-U11-FRESH']) == '11'
               and [d['id'] for d in overflow()][0] == 'UPDF-MATCH-PRIO')
    print('PDF-PRIORITY', 'PASS' if ok_prio else 'FAIL', cq)
    ALLOC = oldA; _M99.clear()
    w('21', 'id: VERIFY-DONE-1\nfamily: UPDF-VERIFY\nstatus: done\nbeat: B001\nverifies: APPLY-1\ntarget_file: "VERIFY.md"')
    w('22', 'id: VERIFY-NEXT-2\nfamily: UPDF-VERIFY\nstatus: pending\nbeat: B006\nverifies: APPLY-2\ntarget_file: "VERIFY.md"')
    w('23', 'id: VERIFY-DUP-1\nfamily: UPDF-VERIFY\nstatus: pending\nbeat: B001\nverifies: APPLY-1\ntarget_file: "VERIFY.md"')
    w('32', 'id: ANCHOR-KEYED-1\nfamily: UPDF-APPLY\nlane: context\nstatus: pending\nbeat: B001\nkey: anchor-B001-v2\ntarget_file: "VERIFY.md"')
    w('33', 'id: ANCHOR-DUP-1\nfamily: UPDF-APPLY\nlane: context\nstatus: pending\nbeat: B001\nkey: anchor-B001\ntarget_file: "VERIFY.md"')
    w('34', 'id: ANCHOR-DONE-1\nfamily: UPDF-APPLY\nstatus: done\nbeat: B001\nkey: anchor-B001\ntarget_file: "VERIFY.md"')
    w('37', 'id: ANCHOR-U99-P7\nfamily: UPDF-ANCHOR\nlane: context\nstatus: pending\nbeat: B001\ntarget_file: "VERIFY.md"')
    w('38', 'id: ANCHOR-U99-P6\nfamily: UPDF-ANCHOR\nstatus: done\nbeat: B001\ntarget_file: "VERIFY.md"')
    # CTXREV-2020 planted: VERIFY before its APPLY lands is held, after is claimable
    w('24', 'id: APPLY-PEND-1\nrow: 24\nfamily: UPDF-APPLY\nstatus: parked\nwaiting_for: FINAL-RUN\ntarget_file: "a"')
    w('25', 'id: VERIFY-EARLY-1\nfamily: UPDF-VERIFY\nlane: context\nstatus: pending\nbeat: B007\nverifies: APPLY-PEND-1\ntarget_file: "VERIFY.md"')
    w('26', 'id: VERIFY-READY-1\nfamily: UPDF-VERIFY\nlane: context\nstatus: pending\nbeat: B008\nverifies: DONE-1\ntarget_file: "VERIFY.md"')
    w('27', 'id: CLAIM-OLD-1\nfamily: UPDF\nlane: context\nstatus: claimed\nupdated: "2020-01-01 00:00 EST"\ntarget_file: "x"')
    w('28', 'id: CLAIM-NEW-1\nfamily: UPDF\nlane: context\nstatus: claimed\nupdated: "2999-01-01 00:00 EST"\ntarget_file: "x"')
    _ROWS_CACHE.clear(); allr = list(rows()); by_id = {d['id']: d for d in allr}
    cq2 = [d['id'] for d in claimable('context')]
    ok_verify_gate = ('VERIFY-EARLY-1' not in cq2 and 'VERIFY-READY-1' in cq2
                      and verifies_unlanded(by_id['VERIFY-EARLY-1'], by_id)
                      and not verifies_unlanded(by_id['VERIFY-READY-1'], by_id))
    print('VERIFY-GATE', 'PASS' if ok_verify_gate else 'FAIL', cq2)
    w('44', 'id: VERIFY-REDO-1-R\nfamily: UPDF-VERIFY\nstatus: pending\nbeat: B001\nredo_of: VERIFY-DONE-1\ncause: "eff-no not rendered"\ntarget_file: "VERIFY.md"')
    w('45', 'id: VERIFY-REDO-2-R\nfamily: UPDF-VERIFY\nstatus: pending\nbeat: B001\ncause: "eff-no"\ntarget_file: "VERIFY.md"')
    w('46', 'id: VERIFY-DUP-2\nfamily: UPDF-VERIFY\nstatus: pending\nbeat: B001\ntarget_file: "VERIFY.md"')
    w('47', 'id: COMP-PARENT-1\nfamily: UPDF\nlane: context\nstatus: claimed\nbeat: B057\ntarget_file: "unit-99.pdf"')
    w('48', 'id: COMP-CHILD-1\nfamily: UPDF\nlane: context\nstatus: pending\nbeat: B057\ntarget_file: "unit-99.pdf"')
    w('49', 'id: COMP-OTHER-1\nfamily: UPDF\nlane: context\nstatus: pending\nbeat: B058\ntarget_file: "unit-99.pdf"')
    _ROWS_CACHE.clear(); allr = list(rows()); by_id = {d['id']: d for d in allr}
    ok_tc = ('TARGET-CLAIMED by COMP-PARENT-1' in target_claimed_flag(by_id['COMP-CHILD-1'], allr)
             and target_claimed_flag(by_id['COMP-OTHER-1'], allr) == ''
             and target_claimed_flag(by_id['COMP-PARENT-1'], allr) == '')
    print('TARGET-CLAIMED', 'PASS' if ok_tc else 'FAIL')
    # CTXREV-2243 planted: pending row with dated body result = RESULT-LANDED
    open(os.path.join(tmp, '50.md'), 'w').write('---\nid: RESULT-LANDED-1\nfamily: UPDF\nlane: context\nstatus: pending\ntarget_file: "x"\n---\nresult 2026-12-14 22:36 EST done thing\n')
    open(os.path.join(tmp, '51.md'), 'w').write('---\nid: RESULT-NONE-1\nfamily: UPDF\nlane: context\nstatus: pending\ntarget_file: "x"\n---\nprogress only\n')
    _ROWS_CACHE.clear(); _by50 = {d['id']: d for d in rows()}
    ok_rl = ('RESULT-LANDED 2026-12-14 22:36' in result_landed_flag(_by50['RESULT-LANDED-1'])
             and result_landed_flag(_by50['RESULT-NONE-1']) == '')
    print('RESULT-LANDED', 'PASS' if ok_rl else 'FAIL')
    ok_redo_stale = (stale_flag(by_id['VERIFY-REDO-1-R'], allr) == '' and stale_flag(by_id['VERIFY-REDO-2-R'], allr) == '' and 'STALE?' in stale_flag(by_id['VERIFY-DUP-2'], allr))
    print('STALE-REDO-EXEMPT', 'PASS' if ok_redo_stale else 'FAIL')
    ok_stale = (ok_tc and ok_redo_stale and 'STALE?' in stale_flag(by_id['REVIEW-14'], allr) and stale_flag(by_id['UPDF-FIX-U99'], allr) == ''
                and stale_flag(by_id['VERIFY-NEXT-2'], allr) == '' and 'STALE?' in stale_flag(by_id['VERIFY-DUP-1'], allr)
                and 'STALE?' in stale_flag(by_id['ANCHOR-DUP-1'], allr) and stale_flag(by_id['ANCHOR-KEYED-1'], allr) == '' and stale_flag(by_id['ANCHOR-U99-P7'], allr) == '')
    c = [d['id'] for d in claimable('context')]
    c = [x for x in c if x in ('UPDF-FIX-U99', 'FIX-1')]
    ok = c == ['UPDF-FIX-U99', 'FIX-1'] or sorted(c) == ['FIX-1', 'UPDF-FIX-U99']
    ok &= ok_prio and ok_m99 and _dup_ok
    # NOEMA-QUEUE-CLEAN-1702 planted: same slice duplicate of a done row is
    # STALE and never claimable; next slice on same target+beat is claimable
    # and unflagged (3439-3442 vs done LAYER-B086D-5-R class).
    w('70', 'id: LAYER-B060-5\nfamily: LAYER\nlane: noema\nstatus: done\nbeat: B060\ntarget_file: "planted-stale.json"')
    w('71', 'id: LAYER-B060-5-X\nfamily: LAYER\nlane: noema\nstatus: pending\nbeat: B060\ntarget_file: "planted-stale.json"')
    w('72', 'id: LAYER-B060-2\nfamily: LAYER\nlane: noema\nstatus: pending\nbeat: B060\ntarget_file: "planted-stale.json"')
    _ROWS_CACHE.clear(); _all70 = list(rows()); _by70 = {d['id']: d for d in _all70}
    _nq70 = [d['id'] for d in claimable('noema')]
    ok_stale_claimable = ('STALE?' in stale_flag(_by70['LAYER-B060-5-X'], _all70)
                          and 'LAYER-B060-5-X' not in _nq70
                          and stale_flag(_by70['LAYER-B060-2'], _all70) == ''
                          and 'LAYER-B060-2' in _nq70)
    print('STALE-NOT-CLAIMABLE', 'PASS' if ok_stale_claimable else 'FAIL', _nq70)
    ok &= ok_stale_claimable
    for _n in ('70', '71', '72'): os.remove(os.path.join(tmp, _n + '.md'))
    _ROWS_CACHE.clear()
    ok &= sorted(d['id'] for d in claimable('noema')) == ['ASSET-X', 'GAPCLOSE-FWD9999-1213', 'GAPCLOSE-MAIN9999-1213', 'GAPCLOSE-XYZ-1213', 'REDTEAM-30', 'UPDF-APPLY-U04-13', 'UPDF-FIX-U13', 'UPDF-VERIFY-U99']  # REVIEW-14 stale (reviews_row done): excluded, NOEMA-QUEUE-CLEAN-1702
    ok &= sorted(d['id'] for d in claimable('noema-forward')) == ['GAPCLOSE-FWD9999-1213', 'UPDF-FIX-U13']  # lane:noema UPDF; context UPDF-FIX-U99 not stolen
    ok &= sorted(d['id'] for d in claimable('noema-reviews')) == ['ASSET-X', 'REDTEAM-30', 'UPDF-VERIFY-U99']  # explicit wins; VERIFY subtype beats UPDF family; REVIEW-14 stale-excluded
    ok &= sorted(d['id'] for d in claimable('noema-execute')) == ['GAPCLOSE-MAIN9999-1213', 'GAPCLOSE-XYZ-1213', 'UPDF-APPLY-U04-13']  # GAPCLOSE producer, never reviews
    ok &= 'JSON-COMPARTMENTS' in [d['id'] for d in claimable('learning')]  # compound lane, not noema fallback
    w('29', 'id: PARENT-EARLY-1\nfamily: REVIEW\nlane: reviews\nstatus: pending\ntarget_file: "x"\nwaiting_for: "row 24 owner noema dl 2026-12-14 12:00 EST: proof; then row 29 owner reviews dl 2026-12-14 12:00 EST: flip"')
    w('30', 'id: PARENT-READY-1\nfamily: REVIEW\nlane: reviews\nstatus: pending\ntarget_file: "x"\nwaiting_for: "row 14 owner noema dl 2026-12-14 12:00 EST: proof done"')
    w('31', 'id: SELF-WAIT-1\nrow: 31\nfamily: REVIEW\nlane: reviews\nstatus: pending\ntarget_file: "x"\nwaiting_for: "row 31 owner reviews dl 2026-12-14 12:00 EST: own deadline"')
    _ROWS_CACHE.clear(); rq = [d['id'] for d in claimable('reviews')]
    ok_parent = ('PARENT-EARLY-1' not in rq and 'PARENT-READY-1' in rq and 'SELF-WAIT-1' in rq)
    print('PARENT-WAIT-GATE', 'PASS' if ok_parent else 'FAIL', rq)
    # GATE-VERIFY-ANCHOR-DEP-0813 planted: VERIFY+pending ANCHOR held, VERIFY+all ANCHOR done listed
    w('47', 'id: ANCHOR-U98-P1\nfamily: UPDF-ANCHOR\nlane: context\nstatus: pending\nbeat: B060\ntarget_file: "VERIFY.md"')
    w('48', 'id: ANCHOR-U98-P2\nfamily: UPDF-ANCHOR\nlane: context\nstatus: done\nbeat: B061\ntarget_file: "VERIFY.md"')
    w('49', 'id: UPDF-VERIFY-U98-1\nfamily: UPDF-VERIFY\nlane: reviews\nstatus: pending\nbeat: B060\ncheck: "P1 block verbatim"\ntarget_file: "VERIFY.md"')
    w('50', 'id: UPDF-VERIFY-U98-2\nfamily: UPDF-VERIFY\nlane: reviews\nstatus: pending\nbeat: B061\ncheck: "P2 block verbatim"\ntarget_file: "VERIFY.md"')
    _ROWS_CACHE.clear(); rq2=[d['id'] for d in claimable('reviews')]
    ok_anchor_dep=('UPDF-VERIFY-U98-1' not in rq2 and 'UPDF-VERIFY-U98-2' in rq2)
    print('VERIFY-ANCHOR-DEP-GATE', 'PASS' if ok_anchor_dep else 'FAIL', rq2)
    ok &= ok_anchor_dep
    for _n in ('47','48','49','50'): os.remove(os.path.join(tmp,_n+'.md'))
    _ROWS_CACHE.clear()
    w('35', 'id: GAP-B042-FROZEN\nfamily: GAP\nlane: context\nstatus: pending\nbeat: B042\ntarget_file: "plans/context/B042.md"')
    w('36', 'id: GAP-B049-OK\nfamily: GAP\nlane: context\nstatus: pending\nbeat: B049\ntarget_file: "plans/context/B049.md"')
    # ESC-FROZEN-QUEUE-0430 planted: non-release B042 (FIX + UPDF family --
    # no family exemption) and 20308 excluded; exact release pair
    # 36157/UPDF-APPLY-U04-7 (B042) and B049 claimable; 53 release pairs.
    w('41', 'id: FIX-B042-NONRELEASE\nrow: 41\nfamily: FIX\nlane: context\nstatus: pending\nbeat: B042\ntarget_file: "plans/context/B042.md"')
    w('42', 'id: UPDF-FIX-U04-B042\nrow: 42\nfamily: UPDF\nlane: context\nstatus: pending\nbeat: B042\ntarget_file: "plans/context/B042.md"')
    w('20308', 'id: SKEL-U04-CAPTION-KEYS\nrow: 20308\nfamily: SKEL\nlane: context\nstatus: pending\nbeat: B037-B048\ntarget_file: "plans/context/units/unit-04/REF.md"')
    w('36157', 'id: UPDF-APPLY-U04-7\nrow: 36157\nfamily: UPDF-APPLY\nlane: context\nstatus: pending\nbeat: B042\ntarget_file: "plans/context/B042.md"')
    w('43', 'id: UPDF-APPLY-U04-7\nrow: 43\nfamily: UPDF-APPLY\nlane: context\nstatus: pending\nbeat: B042\ntarget_file: "plans/context/B042.md"')  # release id, wrong row: frozen
    ALLOC = os.path.join(tmp, 'ALLOC-empty.md'); _M99.clear()  # main99_skip must not hide the U04 release row in the planted ctx
    _ROWS_CACHE.clear(); cq3 = [d['id'] for d in claimable('context')]
    _cq3_rows = [str(d.get('row')) for d in claimable('context')]
    ok_frozen_q = ('GAP-B042-FROZEN' not in cq3 and 'FIX-B042-NONRELEASE' not in cq3
                   and 'UPDF-FIX-U04-B042' not in cq3 and 'SKEL-U04-CAPTION-KEYS' not in cq3
                   and '36157' in _cq3_rows and '43' not in _cq3_rows
                   and 'GAP-B049-OK' in cq3 and 'UPDF-APPLY-U04-13' in [d['id'] for d in claimable('noema')]
                   and len({x for x in _u04_release_rows() if x[1].startswith(('UPDF-APPLY-U04', 'ANCHOR-U04', 'UPDF-VERIFY-U04'))}) == 44  # U05-RELEASE-0605: 13+18+13 U04 UPDF pairs; all waves now read
                   and ('42211', 'ANCHOR-U05-P1') in _u04_release_rows() and ('42251', 'ANCHOR-U05-P100') in _u04_release_rows()  # U05 hinge P1/P100 on B048 pass the freeze
                   and ('20308', 'SKEL-U04-CAPTION-KEYS') not in _u04_release_rows())
    print('CLAIMABLE-FROZEN', 'PASS' if ok_frozen_q else 'FAIL', cq3)
    # GATE-GAP-AUTOSETTLE-0413 planted: settled GAP auto-settles, live OPEN keyword stays
    beats_tmp=BEATS
    open(os.path.join(beats_tmp,'B060.md'),'w').write('---\nplan_ready: yes\ngaps_open: 0\n---\ngap-space CLOSED\n')
    open(os.path.join(beats_tmp,'B061.md'),'w').write('---\nplan_ready: yes\ngaps_open: 0\n---\ngap-camera OPEN needs source\n')
    oldB=BEATS; BEATS=beats_tmp
    w('39', 'id: CTX-GAP-B060-space\nfamily: GAP\nlane: context\nstatus: pending\nbeat: B060\ntarget_file: "plans/context/B060.md"')
    w('40', 'id: CTX-GAP-B061-camera\nfamily: GAP\nlane: context\nstatus: pending\nbeat: B061\ntarget_file: "plans/context/B061.md"')
    _ROWS_CACHE.clear(); cq4=[d['id'] for d in claimable('context')]
    ok_autosettle=('CTX-GAP-B060-space' not in cq4 and 'CTX-GAP-B061-camera' in cq4
                   and gap_auto_settled({'family':'GAP','id':'CTX-GAP-B060-space','beat':'B060'})
                   and not gap_auto_settled({'family':'GAP','id':'CTX-GAP-B061-camera','beat':'B061'})
                   and not gap_auto_settled({'family':'GAP','id':'CTX-GAP-B099-space','beat':'B099'}))
    print('GAP-AUTOSETTLE', 'PASS' if ok_autosettle else 'FAIL', cq4)
    # writer: planted settled GAP ends done + settled_by gate, absent from
    # claimable; planted live-OPEN GAP stays pending + claimable; dry-run first
    _dry=settle_gap_rows(dry_run=True)
    _dry_ok=(len(_dry)==1 and _dry[0].endswith('39.md')
             and parse(os.path.join(tmp,'39.md')).get('status')=='pending')
    _settled=settle_gap_rows(); _ROWS_CACHE.clear()
    _r39=parse(os.path.join(tmp,'39.md')); _r40=parse(os.path.join(tmp,'40.md'))
    _cq5=[d['id'] for d in claimable('context')]
    ok_settle_writer=(_dry_ok and len(_settled)==1 and _settled[0].endswith('39.md')
                      and _r39.get('status')=='done' and _r39.get('settled_by')=='gate'
                      and 'CTX-GAP-B060-space' not in _cq5
                      and _r40.get('status')=='pending' and 'CTX-GAP-B061-camera' in _cq5)
    print('GAP-SETTLE-WRITER', 'PASS' if ok_settle_writer else 'FAIL', _settled, _r39.get('status'), _r39.get('settled_by'), _r40.get('status'))
    BEATS=oldB
    # CONTROL-ADOPT-1620 planted (row 55103): phantom dependency row held, real dep claimable
    w('62', 'id: PHANTOM-DEP-1\nrow: 62\nfamily: FIX\nlane: context\nstatus: pending\ntarget_file: "x"\ndepends_on: "row:999991"')
    w('63', 'id: REAL-DEP-1\nrow: 63\nfamily: FIX\nlane: context\nstatus: pending\ntarget_file: "x"\ndepends_on: "row:14"')
    _ROWS_CACHE.clear(); _pq=[d['id'] for d in claimable('context')]
    _byk={}
    for _d in rows():
        _byk[str(_d.get('id'))]=_d
        if _d.get('row'): _byk[str(_d['row'])]=_d
    ok_phantom=('PHANTOM-DEP-1' not in _pq and 'REAL-DEP-1' in _pq
                and phantom_refs({'row':62,'id':'PHANTOM-DEP-1','depends_on':'row:999991'}, _byk)==['999991']
                and phantom_refs({'row':63,'id':'REAL-DEP-1','depends_on':'row:14'}, _byk)==[])
    print('PHANTOM-ROW', 'PASS' if ok_phantom else 'FAIL', [x for x in _pq if 'DEP-1' in x]); ok &= ok_phantom
    # GATE-ESC-AUTOCLAIM-0443 planted: near-dl unclaimed ESC (main lane) dispatcher-claimable; claimed/far untouched
    _now=_now_est(); _ts=lambda m: (_now+datetime.timedelta(minutes=m)).strftime('%Y-%m-%d %H:%M')
    w('50', f'id: ESC-AUTO-DUE\nfamily: FIX\nlane: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{_ts(10)} EST"')
    w('51', f'id: ESC-AUTO-CLAIMED\nfamily: FIX\nlane: main\nstatus: pending\nclaimed_by: main\ntarget_file: "x"\ndeadline: "{_ts(10)} EST"')
    w('52', f'id: ESC-AUTO-FAR\nfamily: FIX\nlane: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{_ts(60)} EST"')
    _ROWS_CACHE.clear(); _dq=[d['id'] for d in claimable('dispatcher')]
    ok_auto=('ESC-AUTO-DUE' in _dq and 'ESC-AUTO-CLAIMED' not in _dq and 'ESC-AUTO-FAR' not in _dq)
    print('ESC-AUTOCLAIM', 'PASS' if ok_auto else 'FAIL', [x for x in _dq if x.startswith('ESC-AUTO')]); ok &= ok_auto
    _ROWS_CACHE.clear(); sc = [d['id'] for d, a in stale_claims()]
    CTX = old; BEATS = old_beats_all; shutil.rmtree(tmp)
    ok_claim = ('CLAIM-OLD-1' in sc and 'CLAIM-NEW-1' not in sc)
    print('STALE-CLAIM', 'PASS' if ok_claim else 'FAIL', sc)
    ok &= ok_stale and ok_verify_gate and ok_claim and ok_parent and ok_frozen_q and ok_autosettle and ok_settle_writer
    ok_apply = (pdf_priority_key({'id':'UPDF-APPLY-U03-3','family':'UPDF-APPLY','tier':'T1'},'context')
                < pdf_priority_key({'id':'UALT-ABUNIT-1','family':'UALT','tier':'T2'},'context')
                < pdf_priority_key({'id':'GAP-B050-X','family':'GAP','tier':'T0'},'context')
                and pdf_priority_key({'id':'UPDF-FIX-U03-X','family':'UPDF','tier':'T3'},'context')
                < pdf_priority_key({'id':'UPDF-APPLY-U03-3','family':'UPDF-APPLY','tier':'T1'},'context'))
    print('APPLY-PRIORITY', 'PASS' if ok_apply else 'FAIL'); ok &= ok_apply
    ok &= layer_of({'family':'UPDF-VERIFY','id':'x'})=='pdf'
    ok &= layer_of({'family':'LAYER-BG','id':'x'})=='json-background'
    ok &= layer_of({'family':'FIX','id':'x'})=='process'
    ok &= layer_of({'family':'NEWTHING-CAMERA','id':'x'})=='json-animation'
    ok &= test_overflow_deadline()
    ok &= test_esc_autoclaim()
    ok &= test_review_target_claim()  # GATE-REVIEW-CLAIM-AT-MINT-1245 row 50614 L-803
    ok &= test_esc_reown()  # GATE-ESC-REOWN-0543 row 41131  # GATE-ESC-AUTOCLAIM-0443-R row 40731: was dead code after strategy_header return, never ran
    _h0 = strategy_header('ELEVATED', '2026-12-14 05:00', 1, 0, 0, 'context')
    _h2 = strategy_header('ELEVATED', '2026-12-14 05:00', 1, 0, 2, 'context')
    ok_unfillable = ('UNFILLABLE' in _h0 and 'spends' not in _h0 and 'spends >=1 slots' in _h2)
    print('STRATEGY-UNFILLABLE', 'PASS' if ok_unfillable else 'FAIL', _h0)
    ok &= ok_unfillable
    print('TEST', 'PASS' if ok else 'FAIL', c); sys.exit(0 if ok else 1)


def test_review_target_claim():
    """GATE-REVIEW-CLAIM-AT-MINT-1245 planted (row 50614, L-803): 49927-style
    teamwork REVIEW row naming 6472+6784 (both review_claimed_by learning
    5m ago) is NOT claimable and mint check refuses; same row naming an
    unclaimed target, a 31m-expired claim, or own-lane claim passes;
    check-named 'rows 6472/6784' also held; GATE row naming the planted
    pair stays claimable. Consumer CLI check-review-targets exit 30/0."""
    import tempfile, shutil, subprocess
    global CTX
    old = CTX; tmp = tempfile.mkdtemp(); CTX = tmp; _ROWS_CACHE.clear()
    try:
        now = _now_est()
        def ts(mins): return (now + datetime.timedelta(minutes=mins)).strftime('%Y-%m-%d %H:%M')
        def w(n, fm): open(os.path.join(tmp, n + '.md'), 'w').write('---\n' + fm + '\n---\nbody\n')
        for n, holder, age in [('6472', 'learning', -5), ('6784', 'learning', -5),
                               ('6474', 'learning', -31), ('6475', 'teamwork', -5)]:
            w(n, f'id: ATOM-T-{n}\nrow: {n}\nlane: noema\nowner: ravi\nstatus: done-unreviewed\n'
                 f'target_file: "x/{n}.md"\nreview_claimed_by: "{holder}"\nreview_claimed_at: "{ts(age)} EST"')
        w('6473', 'id: ATOM-T-6473\nrow: 6473\nlane: noema\nowner: ravi\nstatus: done-unreviewed\ntarget_file: "x/6473.md"')
        chk = 'independent REVIEW verdicts (effective yes/no) written into both named rows'
        w('49927', f'id: STARVE-TEAM-REV-TEST\nrow: 49927\nfamily: REVIEW\nlane: teamwork\nstatus: pending\n'
                   f'target_file: "plans/jobs/ctx/6472.md + plans/jobs/ctx/6784.md (review verdicts)"\ncheck: "{chk}"')
        w('49928', f'id: REV-UNCLAIMED-TEST\nrow: 49928\nfamily: REVIEW\nlane: teamwork\nstatus: pending\n'
                   f'target_file: "plans/jobs/ctx/6473.md (review verdicts)"\ncheck: "{chk}"')
        w('49929', f'id: REV-EXPIRED-TEST\nrow: 49929\nfamily: REVIEW\nlane: teamwork\nstatus: pending\n'
                   f'target_file: "plans/jobs/ctx/6474.md (review verdicts)"\ncheck: "{chk}"')
        w('49930', f'id: REV-OWNLANE-TEST\nrow: 49930\nfamily: REVIEW\nlane: teamwork\nstatus: pending\n'
                   f'target_file: "plans/jobs/ctx/6475.md (review verdicts)"\ncheck: "{chk}"')
        w('49931', 'id: REV-CHECK-NAMED-TEST\nrow: 49931\nfamily: REVIEW\nlane: teamwork\nstatus: pending\n'
                   'target_file: "x"\ncheck: "REVIEW verdicts on rows 6472/6784, flip both"')
        w('50614', 'id: GATE-REVIEW-CLAIM-TEST\nrow: 50614\nfamily: GATE\nlane: teamwork\nstatus: pending\n'
                   'target_file: "plans/context/lane_queue.py"\ncheck: "review verdicts planted 6472/6784 refused"')
        _ROWS_CACHE.clear()
        q = [d['id'] for d in claimable('teamwork')]
        bad = mint_review_target_block('teamwork',
                'plans/jobs/ctx/6472.md + plans/jobs/ctx/6784.md (review verdicts)', chk, now=now)
        good = mint_review_target_block('teamwork', 'plans/jobs/ctx/6473.md (review verdicts)', chk, now=now)
        env = dict(os.environ, LANE_QUEUE_CTX=tmp)
        cli_bad = subprocess.run([sys.executable, os.path.abspath(__file__), 'check-review-targets',
                                  'teamwork', 'REVIEW verdicts plans/jobs/ctx/6472.md'],
                                 capture_output=True, text=True, env=env)
        cli_good = subprocess.run([sys.executable, os.path.abspath(__file__), 'check-review-targets',
                                   'teamwork', 'REVIEW verdicts plans/jobs/ctx/6473.md'],
                                  capture_output=True, text=True, env=env)
        ok = ('STARVE-TEAM-REV-TEST' not in q and 'REV-CHECK-NAMED-TEST' not in q
              and 'REV-UNCLAIMED-TEST' in q and 'REV-EXPIRED-TEST' in q
              and 'REV-OWNLANE-TEST' in q and 'GATE-REVIEW-CLAIM-TEST' in q
              and '6472' in bad and 'learning' in bad and good == ''
              and cli_bad.returncode == 30 and 'REFUSED' in cli_bad.stdout
              and cli_good.returncode == 0 and 'PASS' in cli_good.stdout)
        print('REVIEW-TARGET-CLAIM-GATE', 'PASS' if ok else 'FAIL', q, bad, cli_bad.returncode, cli_good.returncode)
        return ok
    finally:
        CTX = old; _ROWS_CACHE.clear(); shutil.rmtree(tmp)

def strategy_header(mode, tstamp, mn, share, claimable_by_lane, lane):
    """CTXREV-0513-1214: never order a review slot the lane cannot fill.
    claimable_by_lane==0 (all backlog producer-lane / review-claimed /
    frozen) -> header says UNFILLABLE + production allowed, not 'spends
    >=N slots' beside claimable 0 (L-738 counted it; order still lied)."""
    if claimable_by_lane == 0:
        return (f"# STRATEGY {mode} ({tstamp}, plans/hq/STRATEGY.md): review slot "
                f"UNFILLABLE by {lane} this run (claimable by {lane}: 0) — "
                f"claim-review to prove it, then production rows fill the lease; "
                f"backlog rows route to lanes that did not produce them")
    return (f"# STRATEGY {mode} ({tstamp}, plans/hq/STRATEGY.md): this run spends "
            + (f"{int(share*100)}% of its lease" if share else f">={mn} slots")
            + " on the REVIEW BACKLOG below, oldest first, rows you did not produce (independent verdict in the row)")


def test_esc_autoclaim():
    """GATE-ESC-AUTOCLAIM-0443 planted (row 40291, learn0507-1214): ESC dl+10m
    claimed_by empty lane main -> dispatcher-claimable; ESC claimed_by set ->
    untouched (not dispatcher-claimable); ESC dl+60m -> untouched."""
    import tempfile, shutil
    global CTX, ALLOC
    old, oldA = CTX, ALLOC; tmp = tempfile.mkdtemp(); CTX = tmp
    ALLOC = os.path.join(tmp, 'ALLOC.md'); _M99.clear()
    now = _now_est()
    def ts(mins): return (now + datetime.timedelta(minutes=mins)).strftime('%Y-%m-%d %H:%M')
    def w(n, fm): open(os.path.join(tmp, n + '.md'), 'w').write('---\n' + fm + '\n---\nbody\n')
    w('951', f'id: ESC-AUTO-DUE-1\nrow: 951\nfamily: FIX\nlane: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(10)} EST"')
    w('952', f'id: ESC-AUTO-CLAIMED-1\nrow: 952\nfamily: FIX\nlane: main\nstatus: pending\nclaimed_by: main\ntarget_file: "y"\ndeadline: "{ts(10)} EST"')
    w('953', f'id: GATE-ESC-FAR-1\nrow: 953\nfamily: GATE\nlane: learning\nstatus: pending\ntarget_file: "z"\ndeadline: "{ts(60)} EST"')
    _ROWS_CACHE.clear()
    disp = [d['id'] for d in claimable('dispatcher')]
    ok = ('ESC-AUTO-DUE-1' in disp and 'ESC-AUTO-CLAIMED-1' not in disp
          and 'GATE-ESC-FAR-1' not in disp)
    print('ESC-AUTOCLAIM', 'PASS' if ok else 'FAIL', disp)
    CTX, ALLOC = old, oldA; _ROWS_CACHE.clear(); _M99.clear(); shutil.rmtree(tmp)
    return ok

def test_esc_reown():
    """GATE-ESC-REOWN-0543 (row 41131) + DASH-ESC-REOWN-0711 (row 46147)
    planted: past-dl unclaimed rows of ANY id are auto-claimed/re-laned by
    the writer -- ESC reviews and non-ESC context and ESC dispatcher and
    ESC main -> lane dispatcher + claimed_by dispatcher-auto, still pending
    + dispatcher-claimable; non-ESC lane-main (ear) -> claimed_by main, lane
    main, deadline unchanged; worker-claimed, far, held and no-target rows
    untouched; dry-run writes nothing; a stale (>60m) gate stamp refreshes;
    and the consumer command itself (`lane_queue.py overflow`) auto-claims a
    fresh past-dl row and lists it AUTO-CLAIMED, not only surfaces it."""
    import tempfile, shutil, subprocess
    global CTX, ALLOC
    old, oldA = CTX, ALLOC; tmp = tempfile.mkdtemp(); CTX = tmp
    ALLOC = os.path.join(tmp, 'ALLOC.md'); _M99.clear()
    now = _now_est()
    def ts(mins): return (now + datetime.timedelta(minutes=mins)).strftime('%Y-%m-%d %H:%M')
    def w(n, fm): open(os.path.join(tmp, n + '.md'), 'w').write('---\n' + fm + '\n---\nbody\n')
    w('961', f'id: ESC-REOWN-PAST\nrow: 961\nfamily: FIX\nlane: reviews\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(-30)} EST"')
    w('962', f'id: ESC-REOWN-CLAIMED\nrow: 962\nfamily: FIX\nlane: reviews\nstatus: pending\nclaimed_by: reviews\ntarget_file: "y"\ndeadline: "{ts(-30)} EST"')
    w('963', f'id: GATE-ESC-REOWN-FAR\nrow: 963\nfamily: GATE\nlane: learning\nstatus: pending\ntarget_file: "z"\ndeadline: "{ts(120)} EST"')
    w('964', f'id: ANCHOR-PAST\nrow: 964\nfamily: UPDF-ANCHOR\nlane: context\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(-44)} EST"')
    w('965', f'id: AUDIO-EAR-PAST\nrow: 965\nfamily: AUDIO\nlane: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(-34)} EST"')
    w('966', f'id: ESC-DISP-PAST\nrow: 966\nfamily: FIX\nlane: dispatcher\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(-10)} EST"')
    w('967', f'id: FIX-NOTARGET-PAST\nrow: 967\nfamily: FIX\nlane: dispatcher\nstatus: pending\ndeadline: "{ts(-10)} EST"')
    w('968', f'id: ESC-HELD-PAST\nrow: 968\nfamily: FIX\nlane: reviews\nstatus: pending\ntarget_file: "x"\nwaiting_for: "JSON-COMPARTMENTS"\ndeadline: "{ts(-10)} EST"')
    # ESC-LANEQUEUE-TEST-1330 (row 52085): AUDIO-BASE-100 dropped from
    # HOLD_KEYS (Hadi 2026-12-14 13:04, not a gate) -- a past-dl row waiting
    # only on it is NOT held and must reown; the old planted 968 used it as
    # the held example, so --test FAILed on correct code.
    w('975', f'id: ESC-AB100-PAST\nrow: 975\nfamily: FIX\nlane: reviews\nstatus: pending\ntarget_file: "x"\nwaiting_for: "AUDIO-BASE-100"\ndeadline: "{ts(-10)} EST"')
    w('976', f'id: ESC-ALARM-ACKDEBT\nrow: 976\nfamily: ESC\nlane: dispatcher\nack_owner: main\nclaimed_by: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(-10)} EST"')  # 65148 planted shape: pending ack_owner claimed_by=ack_owner past dl
    w('969', f'id: ESC-MAIN-PAST\nrow: 969\nfamily: FIX\nlane: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(-10)} EST"')
    hm=lambda mins: (now + datetime.timedelta(minutes=mins)).strftime('%H:%M')
    w('971', f'id: AUDIO-EAR-REDATED\nrow: 971\nfamily: AUDIO\nlane: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(30)} EST"\nwaiting_for: "dl{hm(-60)} passed, re-owned dl{hm(30)}"')  # row 50661: live 45051 short-stamp format verbatim shape
    w('974', f'id: AUDIO-EAR-REDATED-FULL\nrow: 974\nfamily: AUDIO\nlane: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(30)} EST"\nwaiting_for: "ear verdict dl {ts(-60)} EST re-dated dl {ts(30)} EST owner main"')
    w('972', f'id: AUDIO-EAR-FIRSTDL\nrow: 972\nfamily: AUDIO\nlane: main\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(30)} EST"')
    w('973', f'id: FIX-REDATED-NONMAIN\nrow: 973\nfamily: FIX\nlane: reviews\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(30)} EST"\nwaiting_for: "dl {ts(-60)} EST re-dated dl {ts(30)} EST"')
    _ROWS_CACHE.clear()
    dry = reown_esc_rows(dry_run=True, now=now)
    ok_dry = (sorted(os.path.basename(p) for p in dry) == ['961.md', '964.md', '965.md', '966.md', '969.md', '971.md', '974.md', '975.md', '976.md']
              and parse(os.path.join(tmp, '961.md')).get('lane') == 'reviews'
              and 'claimed_by' not in parse(os.path.join(tmp, '965.md')))
    _ROWS_CACHE.clear()
    got = reown_esc_rows(now=now)
    r = {n: parse(os.path.join(tmp, n + '.md')) for n in
         ('961', '962', '963', '964', '965', '966', '967', '968', '969', '971', '972', '973', '974', '975', '976')}
    _ROWS_CACHE.clear()
    disp = [d['id'] for d in claimable('dispatcher')]
    ok = (ok_dry and len(got) == 9 and r['976'].get('lane') == 'main' and not str(r['976'].get('claimed_by') or '').strip() and r['976'].get('deadline','') > ts(0)
          and open(os.path.join(tmp, '976.md')).read().count('ack-debt repair gate') == 1
          and r['975'].get('lane') == 'dispatcher' and r['975'].get('claimed_by') == 'dispatcher-auto'
          and r['971'].get('lane') == 'main' and r['971'].get('claimed_by') == 'main'
          and r['971'].get('reowned_by') == 'gate-esc-reown' and r['971'].get('status') == 'pending'
          and r['974'].get('claimed_by') == 'main' and r['974'].get('status') == 'pending'
          and 'claimed_by' not in r['972'] and 'reowned_by' not in r['972']
          and 'claimed_by' not in r['973'] and 'reowned_by' not in r['973']
          and r['961'].get('lane') == 'dispatcher' and r['961'].get('claimed_by') == 'dispatcher-auto'
          and r['961'].get('reowned_by') == 'gate-esc-reown' and r['961'].get('status') == 'pending'
          and r['964'].get('lane') == 'dispatcher' and r['964'].get('claimed_by') == 'dispatcher-auto'
          and r['965'].get('lane') == 'main' and r['965'].get('claimed_by') == 'main'
          and r['965'].get('deadline') == ts(-34) + ' EST' and r['965'].get('status') == 'pending'
          and r['966'].get('claimed_by') == 'dispatcher-auto'
          and r['969'].get('lane') == 'dispatcher' and r['969'].get('claimed_by') == 'dispatcher-auto'
          and 'ESC-REOWN-PAST' in disp and 'ANCHOR-PAST' in disp and 'AUDIO-EAR-PAST' not in disp
          and r['962'].get('lane') == 'reviews' and 'reowned_by' not in r['962']
          and r['963'].get('lane') == 'learning' and 'reowned_by' not in r['963']
          and 'reowned_by' not in r['967'] and 'reowned_by' not in r['968'])
    # stale gate stamp refreshes; fresh stamps do not re-fire
    _set_fm(os.path.join(tmp, '961.md'), {'reowned_at': ts(-120) + ' EST'})
    _ROWS_CACHE.clear()
    again = reown_esc_rows(now=now)
    ok_stale = [os.path.basename(p) for p in again] == ['961.md']
    # consumer command: overflow wake auto-claims a fresh past-dl row itself
    w('970', f'id: ANCHOR-CLI-PAST\nrow: 970\nfamily: UPDF-ANCHOR\nlane: context\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(-5)} EST"')
    env = dict(os.environ, LANE_QUEUE_CTX=tmp, LANE_QUEUE_ALLOC=ALLOC)
    cli = subprocess.run([sys.executable, os.path.abspath(__file__), 'overflow', '--n', '20'],
                         capture_output=True, text=True, env=env)
    r970 = parse(os.path.join(tmp, '970.md'))
    ok_cli = (cli.returncode == 0 and '# esc-auto-claim: 1 ' in cli.stdout
              and r970.get('lane') == 'dispatcher' and r970.get('claimed_by') == 'dispatcher-auto'
              and 'ANCHOR-CLI-PAST' in cli.stdout and 'AUTO-CLAIMED' in cli.stdout)
    ok = ok and ok_stale and ok_cli
    print('ESC-REOWN', 'PASS' if ok else 'FAIL', got, disp, 'stale', again, 'cli', cli.stdout.strip().splitlines()[:2])
    CTX, ALLOC = old, oldA; _ROWS_CACHE.clear(); _M99.clear(); shutil.rmtree(tmp)
    return ok

def test_overflow_deadline():
    """ESC-CLAIM-BEFORE-DL-0235 planted (row 34392), through the consumer
    command (L-694): a pending non-ESC deadline row re-owned in waiting_for
    (fm deadline stale-past, waiting_for dl future <=30m) and a pending
    lane:main ESC-* row due <=30m both lead `lane_queue.py overflow` ahead
    of PDF/dispatcher rows, the main one dispatcher-claimable (GATE-ESC-AUTOCLAIM-0443);
    a row re-owned to >30m out does NOT lead."""
    import tempfile, shutil, subprocess
    global CTX, ALLOC
    old, oldA = CTX, ALLOC; tmp = tempfile.mkdtemp(); CTX = tmp
    ALLOC = os.path.join(tmp, 'ALLOC.md'); _M99.clear()
    now = _now_est()
    def ts(mins): return (now + datetime.timedelta(minutes=mins)).strftime('%Y-%m-%d %H:%M')
    def w(n, fm): open(os.path.join(tmp, n + '.md'), 'w').write('---\n' + fm + '\n---\nbody\n')
    # non-ESC, dispatcher lane, fm stale-past, re-owned dl +10m -> due, dl = +10m (max wins)
    w('901', f'id: DASH-DUE-1\nrow: 901\nfamily: DASH\nlane: dispatcher\nstatus: pending\ntarget_file: "x"\ndeadline: "{ts(-180)} EST"\nwaiting_for: "row 901 owner dispatcher dl {ts(10)} EST: re-owned"')
    # ESC laned main, due +15m -> GATE-ESC-AUTOCLAIM-0443: dispatcher-claimable, never absent
    w('902', f'id: ESC-MAIN-DUE-1\nrow: 902\nfamily: FIX\nlane: main\nstatus: pending\ntarget_file: "y"\nwaiting_for: "row 902 owner main dl {ts(15)} EST: owed"')
    # re-owned to +120m: fm past must not make it due
    w('903', f'id: TX-REOWNED-FAR\nrow: 903\nfamily: TX\nlane: dispatcher\nstatus: pending\ntarget_file: "z"\ndeadline: "{ts(-60)} EST"\nwaiting_for: "row 903 owner dispatcher dl {ts(120)} EST: re-owned far"')
    w('904', 'id: UPDF-FIX-U11-PLAIN\nrow: 904\nfamily: UPDF\nlane: context\nstatus: pending\ntarget_file: "plans/context/units/unit-11/x.pdf"')
    w('905', 'id: FIX-PLAIN-1\nrow: 905\nfamily: FIX\nlane: dispatcher\nstatus: pending\ntarget_file: "w"')
    # ESC-RESERVE-FOR-1848 planted: reserved for noema, dispatcher must not see it; expired reservation is claimable
    w('906', f'id: RESERVED-NOEMA-1\nrow: 906\nfamily: FIX\nlane: dispatcher\nstatus: pending\ntarget_file: "r"\nreserved_for: noema\nreserved_until: "{ts(20)} EST"')
    w('907', f'id: RESERVED-EXPIRED-1\nrow: 907\nfamily: FIX\nlane: dispatcher\nstatus: pending\ntarget_file: "r2"\nreserved_for: noema\nreserved_until: "{ts(-5)} EST"')
    # GATE-DL-QUEUE-HEAD-1813-R planted (row 57048): ESC-id dispatcher row due +10 leads due set
    w('908', f'id: ESC-DISP-DUE-1\nrow: 908\nfamily: ESC\nlane: dispatcher\nstatus: pending\ntarget_file: "e"\ndeadline: "{ts(10)} EST"')
    # ...even with past-dl non-ESC rows ahead by dl (the 56606 burial); far row never leads
    for n, mins in [('910', -60), ('911', -50), ('912', -40)]:
        w(n, f'id: PAST-DL-{n}\nrow: {n}\nfamily: FIX\nlane: dispatcher\nstatus: pending\ntarget_file: "p{n}"\ndeadline: "{ts(mins)} EST"')
    _ROWS_CACHE.clear()
    # GATE-DL-QUEUE-HEAD-1744 planted: due non-ESC row leads its OWN lane queue too
    dq = [d['id'] for d in claimable('dispatcher')]
    ok_dl_head = dq[:1] == ['ESC-DISP-DUE-1'] and dq.index('ESC-DISP-DUE-1') < dq.index('PAST-DL-910') and dq.index('DASH-DUE-1') < dq.index('FIX-PLAIN-1') and 'TX-REOWNED-FAR' not in dq[:1] and 'RESERVED-NOEMA-1' not in dq and 'RESERVED-EXPIRED-1' in dq
    print('RESERVED-FOR', 'PASS' if ('RESERVED-NOEMA-1' not in dq and 'RESERVED-EXPIRED-1' in dq) else 'FAIL', dq)
    print('DL-QUEUE-HEAD', 'PASS' if ok_dl_head else 'FAIL', dq)
    q = overflow(now=now); ids = [d['id'] for d in q]
    by_id = {d['id']: d for d in q}
    ok = (ids[:2] == ['ESC-DISP-DUE-1', 'ESC-MAIN-DUE-1'] and ids.index('ESC-DISP-DUE-1') < ids.index('PAST-DL-910') < ids.index('DASH-DUE-1') and 'RESERVED-NOEMA-1' not in ids
          and ids.index('ESC-MAIN-DUE-1') < ids.index('UPDF-FIX-U11-PLAIN') < ids.index('FIX-PLAIN-1')
          and 'claimable-by-dispatcher' in by_id['ESC-MAIN-DUE-1']['_overflow_note']  # GATE-ESC-AUTOCLAIM-0443 supersedes unclaimable note
          and 'claimable-by-dispatcher' in by_id['ESC-MAIN-DUE-1']['_overflow_note']  # GATE-ESC-AUTOCLAIM-0443
          and 'claimable-by-dispatcher' in by_id['DASH-DUE-1']['_overflow_note']
          and by_id['DASH-DUE-1']['_dl'].strftime('%H:%M') == ts(10)[11:]
          and 'TX-REOWNED-FAR' not in ids[:2] and ok_dl_head)
    # consumer command itself, pointed at the planted rows
    env = dict(os.environ, LANE_QUEUE_CTX=tmp, LANE_QUEUE_ALLOC=ALLOC)
    r = subprocess.run([sys.executable, os.path.abspath(__file__), 'overflow'],
                       capture_output=True, text=True, env=env)
    lines = r.stdout.splitlines()
    pos = {k: next((i for i, l in enumerate(lines) if k in l), -1)
           for k in ('DASH-DUE-1', 'ESC-MAIN-DUE-1', 'UPDF-FIX-U11-PLAIN', 'FIX-PLAIN-1')}
    ok_cli = (r.returncode == 0 and 0 <= pos['ESC-MAIN-DUE-1'] < pos['DASH-DUE-1']
              < pos['UPDF-FIX-U11-PLAIN'] < pos['FIX-PLAIN-1']
              and 'ESC-MAIN-DUE-1' in r.stdout and 'claimable-by-dispatcher' in r.stdout)
    print('OVERFLOW-DEADLINE', 'PASS' if ok else 'FAIL', ids)
    print('OVERFLOW-DEADLINE-CLI', 'PASS' if ok_cli else 'FAIL', pos, r.stdout.strip().splitlines()[:3])
    CTX, ALLOC = old, oldA; _ROWS_CACHE.clear(); _M99.clear(); shutil.rmtree(tmp)
    return ok and ok_cli

# REVIEW-BACKLOG-2212 (Ravi main 2026-12-13 22:12): 156 done-unreviewed rows (80 Noema-owned)
# were invisible to the reviews and learning queues, which only listed pending rows; only 1-2
# dispatcher slots reviewed them, so the pile grew 83 -> 156 in 2 h. reviews (and learning when
# its own queue is empty) now get the backlog oldest-first: claim = write an independent verdict
# (effective yes/no + evidence) into the row's review block; producer never reviews own row.
def review_backlog(include_claimed=False):
    out = [d for d in rows() if d.get('status') == 'done-unreviewed' and d.get('target_file')]
    if not include_claimed:
        out = [d for d in out if not review_claim_live(d)]
    out.sort(key=age_key)
    return out

# LANE-EFFECT-2319 (Ravi main 2026-12-13 23:19): Learning (22:43 'duplicate review same oldest
# pair'), the dispatcher's SURGE review slots and Reviews all read the same oldest-first backlog
# with no claim marker, so two reviewers took the same rows and a lane could not safely spawn
# parallel review workers. A reviewer now CLAIMS rows first: `lane_queue.py claim-review <who> --n K`
# writes review_claimed_by/review_claimed_at into each row's front matter (oldest unclaimed,
# never a row the claimer's lane produced) and prints the row paths; claimed rows leave every
# lane's REVIEW BACKLOG view for REVIEW_CLAIM_TTL minutes (then they return if still unreviewed).
REVIEW_CLAIM_TTL = 40
def _now_est():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
    except Exception:
        return datetime.datetime.now()
def review_claim_live(d, now=None):
    at = (d.get('review_claimed_at') or '').replace(' EST', '').strip()
    if not at:
        return False
    try:
        t = datetime.datetime.strptime(at[:16], '%Y-%m-%d %H:%M')
    except ValueError:
        return False
    return ((now or _now_est()) - t).total_seconds() < REVIEW_CLAIM_TTL * 60
def assert_review_claim(path, who, now=None):
    """GATE-REVIEW-CLAIM-ENFORCE-0843 (row 47437, 2026-12-14): the flip-side
    check claim-review alone cannot give. 43211 was handed out while live-
    claimed by 'noema-execute exec0841-1214' and 43531 was flipped outside
    jobcommit under a live reviews claim; liaison-0910 added stale-head
    aborts from preparing flip bytes before stamping the claim. Any lane
    about to prepare/flip a review verdict runs this FIRST (CLI:
    `lane_queue.py assert-claim <who> <row.md>`): '' = stamp present and
    held by who (token suffix allowed, e.g. 'learning learn0913-1214');
    else the refusal reason -- no stamp (prepare-before-claim), live other
    holder, or expired stamp (re-claim before flipping)."""
    d = parse(path) or {}
    holder = (d.get('review_claimed_by') or '').strip()
    if not holder:
        return 'no review_claimed_by stamp: claim-review BEFORE preparing flip bytes'
    if holder.split()[0] != who:
        if review_claim_live(d, now):
            return (f"review claim live: {holder} at {d.get('review_claimed_at', '?')} "
                    f"(ttl {REVIEW_CLAIM_TTL}m) -- flip by {who} refused")
        return f"stale review claim by {holder}: re-claim as {who} before flipping"
    if not review_claim_live(d, now):
        return f"own review claim expired ({d.get('review_claimed_at', '?')}): re-claim before flipping"
    return ''
def _producer_lane(d):
    o = (d.get('owner') or '').lower(); c = (d.get('claimed_by') or '').lower()
    return {lane_of(d), o.replace('ravi-ctxrev', 'context').replace('ravi-reviews', 'reviews'), c}
def _set_fm(path, fields):
    t = open(path, errors='ignore').read()
    head, fm, body = t.split('---', 2)
    # FIND(a) recurrence dash1212-1214: direct fm writers bypass jobcommit's
    # future-updated gate (rows 3358/3433/3593/3605/3611/49553/6268 stamped
    # 12:16/12:20 at 12:13 collect). Any _set_fm write restamps a future
    # updated: to now. GATE-FUTURE-ROUNDUP-1248 (row 50755): the >120s
    # tolerance legalised rounding up +1/+2m to the next 5m (snapshot827
    # future_updated6); ANY future minute restamps, incl. caller-set updated.
    _src = str(fields['updated']) if 'updated' in fields else fm
    m = re.search(r'(?:^updated:\s*)?["\']?(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})', _src, re.M)
    if m:
        try:
            upd = datetime.datetime.strptime(m.group(1) + ' ' + m.group(2), '%Y-%m-%d %H:%M')
            now = _now_est()
            if upd > now.replace(second=0, microsecond=0):
                fields = dict(fields, updated=now.strftime('%Y-%m-%d %H:%M') + ' EST')
        except ValueError:
            pass
    lines = [l for l in fm.split('\n') if not any(l.startswith(k + ':') for k in fields)]
    while lines and lines[-1] == '':
        lines.pop()
    lines += [f'{k}: "{v}"' for k, v in fields.items()]
    open(path, 'w').write('---' + '\n'.join(lines) + '\n---' + body)
# B041-B048 freeze (2026-12-12, held while Unit 4 was being consolidated).
# ESC-FROZEN-QUEUE-0430 (row 39891, r-485): Hadi's Unit 4 approval
# (2026-12-14 03:44 EST) lifted the freeze ONLY for the 53 release rows
# minted U04-RELEASE-0344 and listed in units/unit-04/APPLY_WAVE.md
# (rows 35917-37997, step 40) -- NOT wholesale. The previous
# approval switch emptied FROZEN_BEATS for every B041-B048 row,
# admitting non-release rows (e.g. 20308 SKEL-U04-CAPTION-KEYS, listed
# held/frozen in APPLY_WAVE 'Found, not minted'). Discriminator = exact
# (row, id) pair parsed from the APPLY_WAVE.md rows table, so a row
# merely numbered inside 35917-37997, or reusing a release id under a
# different row, stays frozen. Fail closed: unreadable APPLY_WAVE.md
# admits no release rows.
FROZEN_BEATS = range(41, 49)
U04_APPLY_WAVE = os.environ.get('LANE_QUEUE_U04_APPLY_WAVE') or os.path.join(HERE, 'units', 'unit-04', 'APPLY_WAVE.md')
_U04_RELEASE_CACHE = {}
def _u04_release_rows():
    if U04_APPLY_WAVE not in _U04_RELEASE_CACHE:
        rel = set()
        # U05-RELEASE-0605: release rows of EVERY approved unit's APPLY_WAVE
        # pass the freeze (Unit 5 ANCHOR P1/P100 sit on hinge beat B048 and
        # were held as frozen). Env override (tests) reads that one file only.
        waves = [U04_APPLY_WAVE] if os.environ.get('LANE_QUEUE_U04_APPLY_WAVE') else \
            sorted(glob.glob(os.path.join(HERE, 'units', 'unit-*', 'APPLY_WAVE.md')))
        for wf in waves:
            try:
                for line in open(wf, errors='ignore'):
                    m = re.match(r'\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|', line)
                    if m:
                        rel.add((m.group(1), m.group(2).strip()))
            except OSError:
                pass
        _U04_RELEASE_CACHE[U04_APPLY_WAVE] = rel
    return _U04_RELEASE_CACHE[U04_APPLY_WAVE]
def _is_u04_release(d):
    row = str(d.get('row') or '').strip()
    if not row.isdigit():
        stem = os.path.basename(d.get('_path') or '')[:-3]
        row = stem if stem.isdigit() else ''
    return (row, (d.get('id') or '').strip()) in _u04_release_rows()
def _frozen_beat(d):
    """Beat number in the frozen range named by beat:/id:, or None.
    Ranges count: beat B037-B048 touches frozen beats, so it is skipped whole.
    learn0237-1214: claim-review had NO frozen check, so the oldest-first
    backlog (STRATEGY02:13 oldest-10 = 8 frozen B042-B048 rows) would hand a
    frozen row to the first reviewer who ran it; every lane was skipping by
    hand in prose instead (learn0207/0217/0227, rev0218, main0235).
    ESC-FROZEN-QUEUE-0430: the 53 APPLY_WAVE release rows are not frozen;
    ESC-* meta rows about the freeze are not beat work and stay visible
    (else the escalation that repairs the queue hides from the queue)."""
    if _is_u04_release(d) or (d.get('id') or '').upper().startswith('ESC-'):
        return None
    # GATE-FROZEN-META-1843 (teamwork audit133, learning-1846): GATE-family /
    # plans/context/*.py meta rows repair the system, not the frozen beat's
    # film; beat:B047 hid 57702 GATE-PROSE-GEOMETRY from learning queue.
    if (d.get('family') or '').upper() == 'GATE' or re.fullmatch(r'plans/context/[^/]+\.py', d.get('target_file') or ''):
        return None
    for field in (d.get('beat') or '', d.get('id') or ''):
        nums = [int(x) for x in re.findall(r'B0*(\d{1,3})(?:\.\d+)?', field.upper())]
        if len(nums) >= 2 and '-' in field:
            lo, hi = min(nums), max(nums)
            hit = [n for n in FROZEN_BEATS if lo <= n <= hi]
            if hit:
                return hit[0]
        for n in nums:
            if n in FROZEN_BEATS:
                return n
    return None
STAGE_QUEUE_FILE = os.environ.get('LANE_QUEUE_STAGE_QUEUE') or os.path.expanduser(
    '~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage/STAGE_QUEUE.jsonl')
_STAGEQ_CACHE = {}
def _stage_queued_job_ids():
    """job_ids whose stage_writer spool is still queued (not landed).
    GATE-REVIEW-STAGEQUEUED-1813 (row 56954, learning-1813): row 41691 was
    handed to review while its spool sat in STAGE_QUEUE (rem still base
    blob), so a verdict could flip done before landing was proven."""
    try:
        mt = os.path.getmtime(STAGE_QUEUE_FILE)
    except OSError:
        return set()
    if _STAGEQ_CACHE.get('mt') != mt:
        ids = set()
        try:
            for line in open(STAGE_QUEUE_FILE):
                try:
                    jid = json.loads(line).get('job_id')
                except Exception:
                    continue
                if jid:
                    ids.add(jid)
        except OSError:
            pass
        _STAGEQ_CACHE.clear(); _STAGEQ_CACHE.update(mt=mt, ids=ids)
    return _STAGEQ_CACHE['ids']
def reviewing_stamp_live(d, who, now=None):
    """GATE-REVIEWING-STAMP-2013 (row 60418): context reviewers stamp
    `reviewing: "CTXREV-2013 20:20"` instead of review_claimed_by, and
    claim-review ignored it -- 57535/60124 were handed to learning at
    20:15 while CTXREV-2013 was already reviewing both (duplicate review,
    redo 60324 minted twice-checked). A fresh reviewing stamp by another
    holder skips like a live review claim; stale (>TTL) or own passes."""
    raw = (d.get('reviewing') or '').strip().strip('"')
    if not raw:
        return ''
    holder = raw.split()[0]
    if holder.lower().startswith(who.lower()):
        return ''
    m = re.search(r'(\d{1,2}):(\d{2})\s*$', raw)
    if not m:
        return ''
    now = now or _now_est()
    t = now.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)
    age_m = (now - t).total_seconds() / 60
    if -10 <= age_m < REVIEW_CLAIM_TTL:
        return f"reviewing stamp live: {raw} (ttl {REVIEW_CLAIM_TTL}m)"
    return ''
def _review_skip_reason(d, who, now):
    """Why claim-review cannot hand row d to who, or '' if it can.
    GATE-CLAIMREVIEW-EMPTY-0043 (2026-12-14): dispatcher LOG 00:35-00:39
    claim-review returned 0 against backlog 36 (every unclaimed row was
    dispatcher-produced, so the producer rule skipped them all) and exited 0,
    so SURGE review slots silently became overflow production. An empty claim
    against a non-empty backlog must name every skip, never read as idle."""
    if not d.get('target_file'):
        return 'no target_file (not reviewable from artifacts)'
    if review_claim_live(d, now):
        return (f"review claim live: {d.get('review_claimed_by', '?')} at "
                f"{d.get('review_claimed_at', '?')} (ttl {REVIEW_CLAIM_TTL}m)")
    _rv = reviewing_stamp_live(d, who, now)
    if _rv:
        return _rv
    if who.lower() in _producer_lane(d):
        return (f"producer-lane {who.lower()} (lane={lane_of(d)} owner={d.get('owner', '?')} "
                f"claimed_by={d.get('claimed_by', '-')})")
    if who.lower() in ('learning', 'noema-learning') and 'learn' in (d.get('id') or '').lower():
        return 'learning own-id row'
    if (d.get('id') or '') in _stage_queued_job_ids():
        return 'stage spool still queued, not landed (review after landing readback)'
    frozen = _frozen_beat(d)
    if frozen is not None:
        return f'frozen beat B{frozen:03d} (Hadi B041-B048 freeze, never flip/review)'
    return ''
def claim_review_detailed(who, n=1, now=None, dry_run=False):
    """(got_paths, skipped[(label, reason)], backlog_total). skipped covers
    every done-unreviewed row not handed out when fewer than n were claimed,
    so a short/empty claim always explains itself row by row.
    learn0343-1214: scan+stamp had no lock, so two lanes claiming in the same
    minute both got row 0063 (learning claim printed it, fm ended teamwork).
    Hold an flock across scan+stamp and clear the row cache inside it."""
    if dry_run:
        return _claim_review_locked(who, n, now, dry_run)
    import fcntl
    os.makedirs(CTX, exist_ok=True)
    with open(os.path.join(CTX, '.claim-review.lock'), 'w') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        _ROWS_CACHE.clear()
        return _claim_review_locked(who, n, now, dry_run)
def _claim_review_locked(who, n=1, now=None, dry_run=False):
    now = now or _now_est()
    stamp = now.strftime('%Y-%m-%d %H:%M') + ' EST'
    backlog = sorted((d for d in rows() if d.get('status') == 'done-unreviewed'), key=age_key)
    got, skipped = [], []
    for d in backlog:
        if len(got) >= n:
            break
        reason = _review_skip_reason(d, who, now)
        if reason:
            skipped.append((f"{d.get('row') or os.path.basename(d['_path'])[:-3]} {d.get('id', '?')}", reason))
            continue  # producer never reviews own lane's row
        if not dry_run:
            _set_fm(d['_path'], {'review_claimed_by': who, 'review_claimed_at': stamp})
            d['review_claimed_by'] = who; d['review_claimed_at'] = stamp
        got.append(d['_path'])
    return got, (skipped if len(got) < n else []), len(backlog)
def claim_review(who, n=1, now=None):
    return claim_review_detailed(who, n, now)[0]
def test_review_claim():
    import tempfile, shutil
    global CTX
    old = CTX; tmp = tempfile.mkdtemp(); CTX = tmp; _ROWS_CACHE.clear()
    try:
        for i, (own, lane) in enumerate([('noema', 'noema'), ('ravi', 'learning'), ('ravi', 'context'), ('noema', 'noema')]):
            open(os.path.join(tmp, f'{900+i}.md'), 'w').write(f'---\nid: T-{i}\nrow: {900+i}\nlane: {lane}\nowner: {own}\nstatus: done-unreviewed\ncreated: "2026-12-13 1{i}:00 EST"\ntarget_file: "x/{i}.md"\n---\nbody {i}\n')
        a = claim_review('learning', 2); _ROWS_CACHE.clear()
        b = claim_review('dispatcher', 2); _ROWS_CACHE.clear()
        rest = [os.path.basename(d['_path']) for d in review_backlog()]
        ok = (len(a) == 2 and len(b) == 2 and not set(a) & set(b)       # no double claim
              and not any(p.endswith('901.md') for p in a)               # learning skips own lane row
              and rest == []                                             # claimed rows leave the view
              and open(os.path.join(tmp, '900.md')).read().endswith('body 0\n'))  # body intact
        later = _now_est() + datetime.timedelta(minutes=REVIEW_CLAIM_TTL + 1); _ROWS_CACHE.clear()
        ok = ok and all(not review_claim_live(d, later) for d in rows())   # TTL expires
        # GATE-CLAIMREVIEW-EMPTY-0043 planted: backlog>0 but every unclaimed row
        # dispatcher-produced -> got 0 AND a named skip reason per row (the CLI
        # turns this into a nonzero exit); good case returns the OLDEST eligible.
        tmp2 = tempfile.mkdtemp(); CTX = tmp2; _ROWS_CACHE.clear()
        try:
            for i in range(3):
                open(os.path.join(tmp2, f'{910+i}.md'), 'w').write(
                    f'---\nid: D-{i}\nrow: {910+i}\nlane: dispatcher\nowner: ravi\nclaimed_by: dispatcher\n'
                    f'status: done-unreviewed\ncreated: "2026-12-13 1{i}:00 EST"\ntarget_file: "x/{i}.md"\n---\nbody\n')
            got, skipped, total = claim_review_detailed('dispatcher', 3)
            ok_empty = (got == [] and total == 3 and len(skipped) == 3
                        and all('producer-lane dispatcher' in r for _, r in skipped))
            print('CLAIMREVIEW-EMPTY', 'PASS' if ok_empty else 'FAIL', got, skipped, total)
            open(os.path.join(tmp2, '920.md'), 'w').write(
                '---\nid: OLD-ELIGIBLE\nrow: 920\nlane: teamwork\nowner: teamwork\nclaimed_by: teamwork\n'
                'status: done-unreviewed\ncreated: "2026-12-13 09:00 EST"\ntarget_file: "x/old.md"\n---\nbody\n')
            open(os.path.join(tmp2, '921.md'), 'w').write(
                '---\nid: NEW-ELIGIBLE\nrow: 921\nlane: teamwork\nowner: teamwork\nclaimed_by: teamwork\n'
                'status: done-unreviewed\ncreated: "2026-12-13 12:00 EST"\ntarget_file: "x/new.md"\n---\nbody\n')
            _ROWS_CACHE.clear()
            got2, skipped2, total2 = claim_review_detailed('dispatcher', 1, dry_run=True)
            ok_oldest = (len(got2) == 1 and got2[0].endswith('920.md') and total2 == 5
                         and 'review_claimed_by' not in open(os.path.join(tmp2, '920.md')).read())  # dry-run stamps nothing
            print('CLAIMREVIEW-OLDEST', 'PASS' if ok_oldest else 'FAIL', got2, total2)
            # GATE-REVIEWING-STAMP-2013 planted: fresh reviewing stamp by
            # another holder skips; stale stamp and own stamp pass.
            _now = _now_est()
            _fresh = _now.strftime('%H:%M')
            _stale = (_now - datetime.timedelta(minutes=REVIEW_CLAIM_TTL + 5)).strftime('%H:%M')
            ok_rv = (bool(reviewing_stamp_live({'reviewing': f'CTXREV-2013 {_fresh}'}, 'learning', _now))
                     and not reviewing_stamp_live({'reviewing': f'CTXREV-2013 {_stale}'}, 'learning', _now)
                     and not reviewing_stamp_live({'reviewing': f'learning {_fresh}'}, 'learning', _now)
                     and not reviewing_stamp_live({}, 'learning', _now))
            print('REVIEWING-STAMP', 'PASS' if ok_rv else 'FAIL')
            ok = ok and ok_rv
            # dash1212-1214 planted: _set_fm restamps future updated: to now
            fut = (_now_est() + datetime.timedelta(minutes=30)).strftime('%Y-%m-%d %H:%M')
            open(os.path.join(tmp2, '922.md'), 'w').write(
                f'---\nid: FUT-UPD\nrow: 922\nstatus: done\nupdated: "{fut} EST"\n---\nbody\n')
            _set_fm(os.path.join(tmp2, '922.md'), {'review_claimed_by': 'dashboard'})
            _t922 = open(os.path.join(tmp2, '922.md')).read()
            ok_fut = fut not in _t922 and 'review_claimed_by: "dashboard"' in _t922
            for _dm in (4, 1):  # row50755 planted round-up +4m/+1m restamped
                _f = (_now_est() + datetime.timedelta(minutes=_dm)).strftime('%Y-%m-%d %H:%M')
                open(os.path.join(tmp2, '923.md'), 'w').write(
                    f'---\nid: FUT-RND\nrow: 923\nstatus: done\nupdated: "{_f} EST"\n---\nbody\n')
                _set_fm(os.path.join(tmp2, '923.md'), {'review_claimed_by': 'dashboard'})
                ok_fut = ok_fut and _f not in open(os.path.join(tmp2, '923.md')).read()
                _set_fm(os.path.join(tmp2, '923.md'), {'updated': _f + ' EST'})
                ok_fut = ok_fut and _f not in open(os.path.join(tmp2, '923.md')).read()
            print('SETFM-FUTURE-UPDATED+ROUNDUP4/1(row50755)', 'PASS' if ok_fut else 'FAIL', _t922.splitlines()[4] if ok_fut else _t922)
            ok = ok and ok_fut
            import subprocess
            bad = subprocess.run([sys.executable, os.path.abspath(__file__), 'claim-review', '--help'], capture_output=True, text=True)
            ok_bad = bad.returncode != 0 and 'unknown reviewer' in bad.stderr
            print('CLAIMREVIEW-BADWHO', 'PASS' if ok_bad else 'FAIL', bad.returncode)
            ok = ok and ok_bad
            ok = ok and ok_empty and ok_oldest
            # learn0237-1214 planted: frozen B042 oldest + learning own-id must
            # both skip for noema-learning; oldest eligible non-frozen wins.
            tmp3 = tempfile.mkdtemp(); CTX = tmp3; _ROWS_CACHE.clear()
            try:
                for name, fm in [
                    ('930.md', 'id: ATOM-B042-2-X\nrow: 930\nlane: dispatcher\nowner: ravi\nclaimed_by: dispatcher\nbeat: B042\nstatus: done-unreviewed\ncreated: "2026-12-13 08:00 EST"\ntarget_file: "x/f.md"\n'),
                    ('931.md', 'id: LEARN-GATE-1\nrow: 931\nlane: learning\nowner: ravi\nclaimed_by: ravi\nbeat: ALL\nstatus: done-unreviewed\ncreated: "2026-12-13 08:30 EST"\ntarget_file: "x/l.md"\n'),
                    ('932.md', 'id: OK-ROW\nrow: 932\nlane: teamwork\nowner: teamwork\nclaimed_by: teamwork\nbeat: B049\nstatus: done-unreviewed\ncreated: "2026-12-13 09:00 EST"\ntarget_file: "x/ok.md"\n'),
                    ('933.md', 'id: RANGE-ROW\nrow: 933\nlane: noema\nowner: noema\nclaimed_by: noema-forward\nbeat: B037-B048\nstatus: done-unreviewed\ncreated: "2026-12-13 07:00 EST"\ntarget_file: "x/r.md"\n')]:
                    open(os.path.join(tmp3, name), 'w').write('---\n' + fm + '---\nbody\n')
                got3, skipped3, total3 = claim_review_detailed('noema-learning', 4, dry_run=True)
                reasons3 = ' | '.join(r for _, r in skipped3)
                ok_frozen = (len(got3) == 1 and got3[0].endswith('932.md')
                             and 'frozen beat B042' in reasons3 and 'frozen beat B041' in reasons3
                             and 'learning own-id' in reasons3)
                print('CLAIMREVIEW-FROZEN', 'PASS' if ok_frozen else 'FAIL', got3, skipped3)
                ok = ok and ok_frozen
                # GATE-REVIEW-STAGEQUEUED-1813 planted (row 56954): OK-ROW's
                # spool still queued -> skipped with named reason, got empty;
                # queue drained -> handed out again.
                global STAGE_QUEUE_FILE
                _old_sq = STAGE_QUEUE_FILE
                try:
                    _sq = os.path.join(tmp3, 'STAGE_QUEUE.jsonl')
                    open(_sq, 'w').write(json.dumps({'job_id': 'OK-ROW'}) + '\n')
                    STAGE_QUEUE_FILE = _sq; _STAGEQ_CACHE.clear(); _ROWS_CACHE.clear()
                    got4, skipped4, _ = claim_review_detailed('noema-learning', 4, dry_run=True)
                    ok_sq = (got4 == [] and any('stage spool still queued' in r for _, r in skipped4))
                    open(_sq, 'w').write(''); _STAGEQ_CACHE.clear(); _ROWS_CACHE.clear()
                    got5, _, _ = claim_review_detailed('noema-learning', 4, dry_run=True)
                    ok_sq = ok_sq and len(got5) == 1 and got5[0].endswith('932.md')
                    print('CLAIMREVIEW-STAGEQUEUED', 'PASS' if ok_sq else 'FAIL', got4, skipped4, got5)
                    ok = ok and ok_sq
                finally:
                    STAGE_QUEUE_FILE = _old_sq; _STAGEQ_CACHE.clear()
            finally:
                shutil.rmtree(tmp3)
        finally:
            shutil.rmtree(tmp2)
        # GATE-REVIEW-CLAIM-ENFORCE-0843 planted (row 47437): 43211 case --
        # oldest row live-claimed by another lane (token-suffix holder) must
        # be skipped with named reason, next eligible handed out; 43531 case
        # -- assert_review_claim refuses a flip under live other claim and
        # prepare-before-stamp, passes for the holder.
        tmp4 = tempfile.mkdtemp(); CTX = tmp4; _ROWS_CACHE.clear()
        try:
            now4 = _now_est(); stamp4 = now4.strftime('%Y-%m-%d %H:%M') + ' EST'
            open(os.path.join(tmp4, '940.md'), 'w').write(
                '---\nid: LIVE-OTHER\nrow: 940\nlane: context\nowner: ravi\nclaimed_by: dispatcher\n'
                'status: done-unreviewed\ncreated: "2026-12-14 07:00 EST"\ntarget_file: "x/a.md"\n'
                f'review_claimed_by: "noema-execute exec0841-1214"\nreview_claimed_at: "{stamp4}"\n---\nbody\n')
            open(os.path.join(tmp4, '941.md'), 'w').write(
                '---\nid: ELIGIBLE\nrow: 941\nlane: teamwork\nowner: teamwork\nclaimed_by: teamwork\n'
                'status: done-unreviewed\ncreated: "2026-12-14 08:00 EST"\ntarget_file: "x/b.md"\n---\nbody\n')
            got4, skipped4, _t4 = claim_review_detailed('learning', 2, now=now4, dry_run=True)
            ok_live = (len(got4) == 1 and got4[0].endswith('941.md')
                       and any('review claim live: noema-execute' in r for _l, r in skipped4))
            p940 = os.path.join(tmp4, '940.md'); p941 = os.path.join(tmp4, '941.md')
            ok_assert = (assert_review_claim(p940, 'noema-execute', now4) == ''
                         and 'flip by dashboard refused' in assert_review_claim(p940, 'dashboard', now4)
                         and 'BEFORE preparing' in assert_review_claim(p941, 'learning', now4))
            print('CLAIM-ENFORCE-0843', 'PASS' if ok_live and ok_assert else 'FAIL', got4, skipped4)
            ok = ok and ok_live and ok_assert
        finally:
            shutil.rmtree(tmp4)
        print('REVIEW-CLAIM TEST', 'PASS' if ok else 'FAIL', a, b, rest); return ok
    finally:
        CTX = old; _ROWS_CACHE.clear(); shutil.rmtree(tmp)

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(2)
    if a[0] == '--test-review-claim': sys.exit(0 if test_review_claim() else 1)
    if a[0] == 'check-review-targets':
        if len(a) < 3: print('usage: lane_queue.py check-review-targets <lane> <target+check text>', file=sys.stderr); sys.exit(2)
        text = ' '.join(a[2:])
        why = mint_review_target_block(a[1], target_file=text, check=text)
        print(f'CHECK-REVIEW-TARGETS {"REFUSED: " + why if why else "PASS"} for {a[1]}')
        sys.exit(30 if why else 0)
    if a[0] == 'assert-claim':
        if len(a) < 3: print('usage: lane_queue.py assert-claim <who> <row.md>', file=sys.stderr); sys.exit(2)
        why = assert_review_claim(a[2], a[1])
        print(f'ASSERT-CLAIM {"REFUSED: " + why if why else "PASS"} {a[2]} for {a[1]}')
        sys.exit(30 if why else 0)
    if a[0] == 'claim-review':
        if len(a) < 2: print('usage: lane_queue.py claim-review <who> [--n K] [--dry-run]', file=sys.stderr); sys.exit(2)
        who = a[1]; k = int(a[a.index('--n') + 1]) if '--n' in a else 1
        # GATE-REVIEW-CLAIM-2343: any string used to claim ('--help' claimed
        # row 9005 23:43, row 3639 01:14). Refuse unknown reviewers, claim 0.
        if who not in LANES + ['dashboard'] and not (who.startswith('noema-') and who[6:] in SUBLANES):
            print(f'claim-review: unknown reviewer {who!r}; valid: {LANES + ["dashboard"]} + noema-<sublane>', file=sys.stderr); sys.exit(2)
        dry = '--dry-run' in a
        got, skipped, backlog = claim_review_detailed(who, k, dry_run=dry)
        for pth in got: print(pth)
        print(f'# {"would claim" if dry else "claimed"} {len(got)} review rows for {who} (ttl {REVIEW_CLAIM_TTL}m, backlog {backlog})')
        if skipped:
            for label, reason in skipped:
                print(f'# skipped {label}: {reason}', file=sys.stderr)
        # GATE-CLAIMREVIEW-EMPTY-0043: 0 claimed against a non-empty backlog is
        # a gate defect, not idle capacity -- exit nonzero so no lane silently
        # converts its review slots to production (dispatcher LOG 00:35-00:39).
        if k > 0 and not got and backlog > 0:
            # CTXREV-0643: every skip a LIVE review claim = reviews are happening
            # in other lanes; production fills this lease (L-742), not a refusal.
            if skipped and all(('review claim live' in r or 'producer-lane' in r) for _, r in skipped):
                print(f'# CLAIMREVIEW-UNFILLABLE-LIVE: backlog {backlog}, all {len(skipped)} live-claimed or own-producer -- production fills the lease', file=sys.stderr)
                sys.exit(0)
            print(f'# CLAIMREVIEW-EMPTY: backlog {backlog} done-unreviewed, 0 claimable by {who} '
                  f'({len(skipped)} skipped, reasons above) -- route these rows to another lane, do not fill review slots with production', file=sys.stderr)
            sys.exit(3)
        sys.exit(0)
    if a[0] == 'settle-gap':
        dry = '--dry-run' in a
        got = settle_gap_rows(dry_run=dry)
        for pth in got: print(pth)
        print(f'# {"would settle" if dry else "settled"} {len(got)} GAP rows (done + settled_by gate)')
        sys.exit(0)
    if a[0] == 'reown-esc':
        dry = '--dry-run' in a
        got = reown_esc_rows(dry_run=dry)
        for pth in got: print(pth)
        print(f'# {"would reown" if dry else "reowned"} {len(got)} past-dl deadline rows auto-claimed/re-laned (DASH-ESC-REOWN-0711 row 46147)')
        sys.exit(0)
    if a[0] == '--test': test()
    if a[0] == '--stats':
        S = stats()
        print(f"{'lane':11}{'pending':>8}{'claimable':>10}{'held':>6}{'claimed':>8}{'done1h':>7}")
        for l, s in S.items():
            print(f"{l:11}{s['pending']:>8}{s['claimable']:>10}{s['held']:>6}{s['claimed']:>8}{s['done_1h']:>7}")
        for sub in SUBLANES:
            print(f"{'noema-'+sub:16}claimable {len(claimable('noema-'+sub))}")
        fam, lay = layer_counts()
        print(f"layer: open families {len(fam)} open rows {sum(fam.values())} (statuses {','.join(OPEN_STATUSES)})")
        for l in LAYERS:
            print(f"layer: {l:16} {lay.get(l,0)}")
        sys.exit(0)
    if a[0] == '--lane-of':
        print(lane_of(parse(a[1]))); sys.exit(0)
    lane = a[0].lower(); n = 10
    if '--n' in a: n = int(a[a.index('--n') + 1])
    if lane == 'overflow':
        # DASH-ESC-REOWN-0711 (row 46147): the dispatcher wake IS the consumer,
        # so it runs the auto-claim writer before listing -- surfacing alone
        # left past-dl rows unclaimed while reown-esc had no caller.
        _auto = reown_esc_rows()
        print(f"# esc-auto-claim: {len(_auto)} past-dl deadline rows auto-claimed/re-laned this wake"
              + (f" ({', '.join(os.path.basename(p)[:-3] for p in _auto)})" if _auto else ''))
        q = overflow(); allr = list(rows())
        uncl = [d for d in q if 'UNCLAIMABLE-BY-DISPATCHER' in (d.get('_overflow_note') or '')]
        print(f"# overflow (spare capacity): {len(q) - len(uncl)} claimable + {len(uncl)} named unclaimable deadline rows (showing {min(n, len(q))})")
        for d in q[:n]:
            note = f"  [{d['_overflow_note']}]" if d.get('_overflow_note') else ''
            print(f"{os.path.basename(d['_path'])[:-3]:>8}  {d.get('tier','T?'):3} U{unit_of(d) or '--'} {d.get('id','?'):40} → {d.get('target_file','')[:60]}{note}")
        sys.exit(0)
    if lane not in LANES and not (lane.startswith('noema-') and lane[6:] in SUBLANES): print('unknown lane', lane, LANES, SUBLANES); sys.exit(2)
    q = claimable(lane); allr = list(rows())
    print(f"# lane {lane}: {len(q)} claimable (showing {min(n, len(q))}) — order: ESC deadlines, unblocks-most, PDF-approval, T0, tier, OLDEST first (PRIORITY-2222)")
    for d, age in stale_claims():
        if lane_of(d) == lane: print(f"# STALE-CLAIM {os.path.basename(d['_path'])[:-3]} {d.get('id','?')} claimed {age}m no update — requeue or finish")
    for d in q[:n]:
        sf = result_landed_flag(d) or stale_flag(d, allr) or target_claimed_flag(d, allr)
        print(f"{os.path.basename(d['_path'])[:-3]:>8}  {d.get('tier','T?'):3} {d.get('id','?'):40} → {d.get('target_file','')[:70]}" + (f"  [{sf}]" if sf else ""))
    rb = review_backlog()
    try:
        ST = json.load(open(os.path.join(HERE, '..', 'hq', 'STRATEGY.json')))
    except Exception:
        ST = {'review_mode': 'ELEVATED' if len(rb) > 40 else 'NORMAL', 'alloc': {'lane_min_reviews': 1 if len(rb) > 40 else 0, 'learning_teamwork_review_share': 0.5}}
    A = ST.get('alloc', {}); mn = A.get('lane_min_reviews', 0)
    share = A.get('learning_teamwork_review_share', 0) if lane in ('learning', 'teamwork') else (1.0 if lane == 'reviews' else 0)
    if mn or share or lane == 'reviews':
        _now = _now_est(); _cb = sum(1 for d in rb if not _review_skip_reason(d, lane, _now))
        print(strategy_header(ST.get('review_mode'), ST.get('t','?'), mn, share, _cb, lane))
        print(f"# REVIEW BACKLOG (done-unreviewed, oldest first, unclaimed): {len(rb)} (claimable by {lane}: {_cb}) — claim before reviewing: lane_queue.py claim-review {lane} --n <K> (LANE-EFFECT-2319); being reviewed now: {len(review_backlog(True)) - len(rb)}")
        for d in rb[:n]:
            print(f"{os.path.basename(d['_path'])[:-3]:>8}  RV  {d.get('id','?'):40} owner {d.get('owner','?'):8} → {d.get('target_file','')[:50]}")
