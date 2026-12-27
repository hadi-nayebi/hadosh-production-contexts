"""SYS-FIX-TURN-LEGACY-VERDICT probe: fix turnaround inclusion.

Enumeration: reviewer {own review, legacy backfill, missing} x verdict lag
{<=24h after finish, >24h after finish}, plus the 24h boundary itself,
legacy marker spellings, hostile reviewed_by shapes, and the live
05:39-07:39 EST Dec 26 window (RD-AUDIO known-bad).
Run from OPS: python3 ../../../../projects/section-zero-blender/work/sys-fix-turn-legacy-verdict/probe.py
"""
import json, os, sys
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS)
import throughput as T
from drift_check import parse_t

ok = True
def chk(c, msg):
    global ok
    print(('PASS ' if c else 'FAIL ') + msg)
    ok &= bool(c)

def fix(jid, start, fin, rb='REV-OWN', **kw):
    d = dict(id=jid, type='build', kind='video', unit='U3', status='done',
             redo_of='OLD', method_verdict='right way', reviewed_by=rb,
             started_at=start, finished_at=fin)
    d.update(kw)
    return d

def review(jid, fin, **kw):
    d = dict(id=jid, type='review', kind='video', unit='U3', status='done',
             finished_at=fin)
    d.update(kw)
    return d

T0 = parse_t('2026-12-25T00:00:00-05:00')
T1 = parse_t('2026-12-28T00:00:00-05:00')
S, F = '2026-12-25T06:00:00-05:00', '2026-12-25T06:10:00-05:00'

def cell(jobs):
    return T.compute({'requests': [], 'jobs': jobs}, T0, T1)

# own review, lag inside 24h: counted (reference)
c = cell([fix('FIX-OWN', S, F), review('REV-OWN', '2026-12-25T06:30:00-05:00')])
chk(c['fix_n'] == 1 and c['fix_turn_med_min'] == 30.0 and c.get('fix_turn_excluded') == [],
    f"own review, lag 20m: counted 30.0, none excluded (got {c['fix_turn_med_min']}, n={c['fix_n']}, excl={c.get('fix_turn_excluded')})")
# own review, verdict exactly 24h after finish: boundary counts (over = strictly >)
c = cell([fix('FIX-OWN', S, F), review('REV-OWN', '2026-12-26T06:10:00-05:00')])
chk(c['fix_n'] == 1 and c.get('fix_turn_excluded') == [],
    f"own review, lag exactly 24h: counted (got n={c['fix_n']}, excl={c.get('fix_turn_excluded')})")
# own review, verdict 24h+1s after finish: excluded and named
c = cell([fix('FIX-OWN', S, F), review('REV-OWN', '2026-12-26T06:10:01-05:00')])
chk(c['fix_n'] == 0 and c['fix_turn_med_min'] is None and c.get('fix_turn_excluded') == ['FIX-OWN'],
    f"own review, lag 24h+1s: excluded+named (got n={c['fix_n']}, excl={c.get('fix_turn_excluded')})")
# legacy reviewer, lag inside 24h (RD-AUDIO shape): excluded and named
c = cell([fix('FIX-LEG', S, F, rb='REV-LEGACY-U3-NO-METHOD-VERDICT'),
          review('REV-LEGACY-U3-NO-METHOD-VERDICT', '2026-12-25T15:00:00-05:00')])
chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == ['FIX-LEG'],
    f"legacy reviewer, lag 8h50m: excluded+named (got n={c['fix_n']} med={c['fix_turn_med_min']}, excl={c.get('fix_turn_excluded')})")
# legacy reviewer, lag over 24h: excluded and named
c = cell([fix('FIX-LEG', S, F, rb='REV-LEGACY-X'),
          review('REV-LEGACY-X', '2026-12-27T06:10:01-05:00')])
chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == ['FIX-LEG'],
    f"legacy reviewer, lag >24h: excluded+named (got excl={c.get('fix_turn_excluded')})")
# legacy marker spellings: lowercase id, method_verdict, review_verdicts value
for rid, kw in [('rev-legacy-x', {}),
                ('REV-BATCH', {'method_verdict': 'mixed: 1 right way, 1 not reviewed - legacy'}),
                ('REV-BATCH', {'review_verdicts': {'FIX-LEG': 'right way', 'OTHER': 'not reviewed - legacy, evidence does not survive'}})]:
    c = cell([fix('FIX-LEG', S, F, rb=rid), review(rid, '2026-12-25T07:00:00-05:00', **kw)])
    chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == ['FIX-LEG'],
        f"legacy marker {rid} {sorted(kw)}: excluded+named (got n={c['fix_n']}, excl={c.get('fix_turn_excluded')})")
# missing reviewer (named but absent, and no reviewed_by at all): excluded+named
c = cell([fix('FIX-MISS', S, F, rb='REV-MISSING')])
chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == ['FIX-MISS'],
    f"missing reviewer: excluded+named (got n={c['fix_n']}, excl={c.get('fix_turn_excluded')})")
j = fix('FIX-NORB', S, F); del j['reviewed_by']
c = cell([j])
chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == ['FIX-NORB'],
    f"no reviewed_by: excluded+named (got excl={c.get('fix_turn_excluded')})")
# reference + known-bad together: median is the real fix only
c = cell([fix('FIX-OWN', S, F), review('REV-OWN', '2026-12-25T06:30:00-05:00'),
          fix('RD-SHAPE', '2026-12-25T22:19:11-05:00', '2026-12-25T22:29:16-05:00',
              rb='REV-LEGACY-U3-NO-METHOD-VERDICT'),
          review('REV-LEGACY-U3-NO-METHOD-VERDICT', '2026-12-26T07:14:50-05:00')])
chk(c['fix_n'] == 1 and c['fix_turn_med_min'] == 30.0 and c.get('fix_turn_excluded') == ['RD-SHAPE'],
    f"real fix + RD-AUDIO shape: med 30.0 n=1, RD excluded (got med={c['fix_turn_med_min']} n={c['fix_n']} excl={c.get('fix_turn_excluded')})")
# verdict before the fix started: not a turn, excluded+named (never negative)
c = cell([fix('FIX-EARLY', S, F), review('REV-OWN', '2026-12-25T05:00:00-05:00')])
chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == ['FIX-EARLY'],
    f"verdict before start: excluded+named (got med={c['fix_turn_med_min']}, excl={c.get('fix_turn_excluded')})")
# hostile reviewed_by shapes: no crash, excluded+named
for rb in [['REV-OWN'], {'id': 'REV-OWN'}, 42, True, '']:
    c = cell([fix('FIX-HOSTILE', S, F, rb=rb), review('REV-OWN', '2026-12-25T06:30:00-05:00')])
    chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == ['FIX-HOSTILE'],
        f"hostile reviewed_by={rb!r}: excluded+named, no crash (got n={c['fix_n']}, excl={c.get('fix_turn_excluded')})")
# hostile reviewer fields: wrong-shape verdict containers never crash;
# a legacy marker inside one excludes+named (safe direction, never hidden),
# wrong shapes without the marker leave an own review counted
c = cell([fix('FIX-OWN', S, F), review('REV-OWN', '2026-12-25T06:30:00-05:00',
          method_verdict=['legacy'], review_verdicts=['legacy'])])
chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == ['FIX-OWN'],
    f"wrong-shape legacy marker: excluded+named (got n={c['fix_n']}, excl={c.get('fix_turn_excluded')})")
c = cell([fix('FIX-OWN', S, F), review('REV-OWN', '2026-12-25T06:30:00-05:00',
          method_verdict=42, review_verdicts='right way')])
chk(c['fix_n'] == 1 and c.get('fix_turn_excluded') == [],
    f"wrong-shape reviewer verdict fields, no marker: counted (got n={c['fix_n']}, excl={c.get('fix_turn_excluded')})")
# shortcut verdict / non-fix / out-of-window: not candidates, not excluded-named
c = cell([fix('FIX-SHORT', S, F, method_verdict='shortcut'),
          review('REV-OWN', '2026-12-25T06:30:00-05:00')])
chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == [],
    f"shortcut fix: not counted, not excluded-named (got excl={c.get('fix_turn_excluded')})")
c = T.compute({'requests': [], 'jobs': [fix('FIX-OWN', S, F),
              review('REV-OWN', '2026-12-25T06:30:00-05:00')]}, T1, T1 + 3600)
chk(c['fix_n'] == 0 and c.get('fix_turn_excluded') == [],
    f"verdict outside window: not counted, not excluded-named (got excl={c.get('fix_turn_excluded')})")

# live known-bad window 05:39-07:39 EST Dec 26: RD-AUDIO backfill
live = json.load(open(os.path.join(OPS, 'jobs.json')))
c = T.compute(live, parse_t('2026-12-26T05:39:00-05:00'), parse_t('2026-12-26T07:39:00-05:00'))
print(f"live 05:39-07:39 Dec 26: fix_turn_med_min={c['fix_turn_med_min']} fix_n={c['fix_n']} "
      f"fix_turn_excluded={c.get('fix_turn_excluded')}")
chk('RD-AUDIO' in (c.get('fix_turn_excluded') or []) and c['fix_turn_med_min'] != 535.6,
    'live RD-AUDIO excluded+named, 535.6 gone from the median')
print('PROBE PASS' if ok else 'PROBE FAIL')
sys.exit(0 if ok else 1)
