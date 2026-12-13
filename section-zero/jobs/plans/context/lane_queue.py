#!/usr/bin/env python3
"""lane_queue.py — LANES-1213 (Hadi 2026-12-13 16:11): side chats CONSUME laned rows; main chats mint+allocate.

  lane_queue.py <lane> [--n 10]   claimable rows for that lane, oldest tier first
  lane_queue.py --stats           per-lane pending/claimed/held/done-last-hour
  lane_queue.py --lane-of <row-file>   print derived lane (used by relabel)
  lane_queue.py --test            planted test

Claimable = status pending, lane == <lane> (front-matter `lane:`; falls back to
FAMILY_LANE map when absent), not held (waiting_for names JSON-COMPARTMENTS or
AUDIO-BASE-100, or a hold file is active), target_file present.
Lanes: context, learning, reviews, noema, teamwork, dispatcher, main. Table: plans/hq/LANES.md.
"""
import glob, os, re, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
CTX = os.path.join(HERE, '..', 'jobs', 'ctx')
LANES = ['context', 'learning', 'reviews', 'noema', 'teamwork', 'dispatcher', 'main']
HOLD_KEYS = ('JSON-COMPARTMENTS', 'AUDIO-BASE-100')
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
            d[m.group(1)] = m.group(2).strip().strip('"')
    d['_path'] = path
    return d

def lane_of(d):
    l = (d.get('lane') or '').strip().lower()
    if l in LANES:
        return l
    # UPDF-APPLY is a build row (JSON) → noema; checked before generic UPDF
    if (d.get('id') or '').upper().startswith('UPDF-APPLY'):
        return 'noema'
    return family_lane(d.get('family'), d.get('id'))

def held(d):
    w = (d.get('waiting_for') or '') + ' ' + (d.get('status') or '')
    return any(k in w for k in HOLD_KEYS) or d.get('status') in ('parked', 'waiting', 'waiting-context')

def rows():
    for p in glob.glob(os.path.join(CTX, '*.md')):
        d = parse(p)
        if d:
            yield d

def claimable(lane):
    out = []
    for d in rows():
        if d.get('status') != 'pending' or lane_of(d) != lane or held(d) or not d.get('target_file'):
            continue
        out.append(d)
    out.sort(key=lambda d: (TIER_ORDER.get(d.get('tier', 'T4'), 5), d.get('updated', '')))
    return out

def stats():
    now = datetime.datetime.now()
    S = {l: dict(pending=0, claimable=0, held=0, claimed=0, done_1h=0) for l in LANES}
    for d in rows():
        l = lane_of(d); st = d.get('status', '')
        if st == 'pending':
            S[l]['pending'] += 1
            if held(d): S[l]['held'] += 1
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
    global CTX
    tmp = tempfile.mkdtemp(); old = CTX; CTX = tmp
    def w(n, fm): open(os.path.join(tmp, n + '.md'), 'w').write('---\n' + fm + '\n---\nbody\n')
    w('1', 'id: UPDF-FIX-U99\nfamily: UPDF-FIX\nstatus: pending\ntarget_file: "x"\ntier: T2')
    w('2', 'id: LAYER-B999\nfamily: LAYER\nstatus: pending\ntarget_file: "x"\nwaiting_for: "JSON-COMPARTMENTS"')
    w('3', 'id: GAP-B001\nfamily: GAP\nstatus: pending')                      # no target → not claimable
    w('4', 'id: FIX-1\nfamily: FIX\nlane: context\nstatus: pending\ntarget_file: "y"')  # explicit lane wins
    w('5', 'id: UPDF-APPLY-U04-B048\nfamily: UPDF-APPLY\nstatus: pending\ntarget_file: "z"')
    c = [d['id'] for d in claimable('context')]
    ok = c == ['UPDF-FIX-U99', 'FIX-1'] or sorted(c) == ['FIX-1', 'UPDF-FIX-U99']
    ok &= [d['id'] for d in claimable('noema')] == ['UPDF-APPLY-U04-B048']   # held LAYER excluded
    CTX = old; shutil.rmtree(tmp)
    print('TEST', 'PASS' if ok else 'FAIL', c); sys.exit(0 if ok else 1)

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(2)
    if a[0] == '--test': test()
    if a[0] == '--stats':
        S = stats()
        print(f"{'lane':11}{'pending':>8}{'claimable':>10}{'held':>6}{'claimed':>8}{'done1h':>7}")
        for l, s in S.items():
            print(f"{l:11}{s['pending']:>8}{s['claimable']:>10}{s['held']:>6}{s['claimed']:>8}{s['done_1h']:>7}")
        sys.exit(0)
    if a[0] == '--lane-of':
        print(lane_of(parse(a[1]))); sys.exit(0)
    lane = a[0].lower(); n = 10
    if '--n' in a: n = int(a[a.index('--n') + 1])
    if lane not in LANES: print('unknown lane', lane, LANES); sys.exit(2)
    q = claimable(lane)
    print(f"# lane {lane}: {len(q)} claimable (showing {min(n, len(q))})")
    for d in q[:n]:
        print(f"{os.path.basename(d['_path'])[:-3]:>8}  {d.get('tier','T?'):3} {d.get('id','?'):40} → {d.get('target_file','')[:70]}")
