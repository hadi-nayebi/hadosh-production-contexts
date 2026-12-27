"""SYS-BUILDER-SELFPROBE proof: throughput first-round right-way counter.

Synthetic chains enumerate the boundary: right-first, shortcut-then-redo
(-2 suffix and redo_of), mixed multi-job review, re-review confirming an
earlier verdict (never recounts), verdict before the window, non-build and
system builds excluded, unsure never counted, fallback method_verdict +
reviewed_by shape. Plus the live baseline window 06:00-06:41 EST Dec 25 2026
recomputed from jobs.json (8 right / 4 shortcut of 12 first-round builds).
Run: python3 test_throughput_first_round.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import throughput as T
from drift_check import parse_t

ok = True
def chk(c, msg):
    global ok
    print(('PASS ' if c else 'FAIL ') + msg)
    ok &= bool(c)

def build(jid, **kw):
    d = dict(id=jid, type='build', kind='video', unit='U2', status='done')
    d.update(kw)
    return d

def review(jid, fin, verdicts):
    return dict(id=jid, type='review', kind='video', unit='U2', status='done',
                finished_at=fin, review_verdicts=verdicts)

T0 = parse_t('2026-12-25T06:00:00-05:00')
T1 = parse_t('2026-12-25T07:00:00-05:00')

reg = {'jobs': [
    build('A-RIGHT'), review('REV-A', '2026-12-25T06:10:00-05:00', {'A-RIGHT': 'right way'}),
    # shortcut first, redo -2 right: counts 1 first-round shortcut, redo never counts
    build('B-FIX'), build('B-FIX-2'),
    review('REV-B', '2026-12-25T06:11:00-05:00', {'B-FIX': 'shortcut'}),
    review('REV-B-2', '2026-12-25T06:12:00-05:00', {'B-FIX-2': 'right way'}),
    # redo_of shape (no suffix): redo excluded, first round shortcut counts
    build('C-FIX'), build('C-FIX-REDO', redo_of='C-FIX'),
    review('REV-C', '2026-12-25T06:13:00-05:00', {'C-FIX': 'shortcut', 'C-FIX-REDO': 'right way'}),
    # mixed multi-job review: one right, one shortcut, each counted once
    build('D-ONE'), build('D-TWO'),
    review('REV-D', '2026-12-25T06:14:00-05:00', {'D-ONE': 'right way', 'D-TWO': 'shortcut'}),
    # re-review confirming an in-window verdict: no recount
    review('REV-D-AGAIN', '2026-12-25T06:20:00-05:00', {'D-TWO': 'shortcut'}),
    # first verdict before the window, reconfirmed inside: not counted here
    build('E-OLD'),
    review('REV-E', '2026-12-25T05:30:00-05:00', {'E-OLD': 'shortcut'}),
    review('REV-E-AGAIN', '2026-12-25T06:21:00-05:00', {'E-OLD': 'shortcut'}),
    # non-build and system build: excluded
    dict(id='F-RESEARCH', type='research', kind='video', unit='U2', status='done'),
    build('SYS-G', kind='system'),
    review('REV-FG', '2026-12-25T06:22:00-05:00', {'F-RESEARCH': 'right way', 'SYS-G': 'shortcut'}),
    # unsure never counted, and does not block a later real verdict
    build('H-LATE'),
    review('REV-H', '2026-12-25T06:23:00-05:00', {'H-LATE': 'unsure'}),
    review('REV-H-2', '2026-12-25T06:24:00-05:00', {'H-LATE': 'right way'}),
    # fallback shape: method_verdict + reviewed_by, no review_verdicts
    build('I-FALLBACK', method_verdict='shortcut', reviewed_by='REV-I'),
    dict(id='REV-I', type='review', kind='video', unit='U2', status='done',
         finished_at='2026-12-25T06:25:00-05:00'),
]}
kind = {j['id']: j.get('kind') for j in reg['jobs']}
r = T.first_round_verdicts(reg, kind, T0, T1)
chk(r['first_round_right'] == 3, f"right-first counted: A-RIGHT, D-ONE, H-LATE (got {r})")
chk(r['first_round_shortcut'] == 4, f"shortcut-first counted: B-FIX, C-FIX, D-TWO, I-FALLBACK (got {r})")
chk(r['first_round_n'] == 7 and r['first_round_right_rate'] == round(3 / 7, 3),
    f"rate 3/7 (got {r['first_round_right_rate']})")
chk(r['first_round_shortcut_ids'] == ['B-FIX', 'C-FIX', 'D-TWO', 'I-FALLBACK'],
    f"shortcut ids named (got {r['first_round_shortcut_ids']})")
chk(T.is_redo_round(build('X-2')) and T.is_redo_round(build('X-10'))
    and T.is_redo_round(build('X', redo_of='W'))
    and not T.is_redo_round(build('U2-SPEC')) and not T.is_redo_round(build('X-1')),
    'redo-round shapes: -2/-10/redo_of yes; plain and -1 no')
empty = T.first_round_verdicts({'jobs': []}, {}, T0, T1)
chk(empty['first_round_n'] == 0 and empty['first_round_right_rate'] is None
    and empty['first_round_unwindowed'] == [],
    'empty register: n=0, rate None (never a fake 0% or 100%), none unwindowed')

# same-timestamp ties break by register order, never verdict class
# (SYS-BUILDER-SELFPROBE-2 known-bad: alphabetical order let "right" beat
# an earlier same-minute "shortcut", inflating the rate to 1.0)
TIE = '2026-12-25T06:30:00-05:00'
tie = {'jobs': [
    # shortcut verdict first in the register, right re-review same minute
    build('J-TIE'),
    review('REV-J', TIE, {'J-TIE': 'shortcut'}),
    review('REV-J-AGAIN', TIE, {'J-TIE': 'right way'}),
    # reverse control: right first in the register, shortcut same minute
    build('K-TIE'),
    review('REV-K', TIE, {'K-TIE': 'right way'}),
    review('REV-K-AGAIN', TIE, {'K-TIE': 'shortcut'}),
    # fallback shape tied with a review_verdicts event: the review jobs'
    # register positions decide (REV-L shortcut before REV-L-FALL right)
    build('L-TIE', method_verdict='right way', reviewed_by='REV-L-FALL'),
    review('REV-L', TIE, {'L-TIE': 'shortcut'}),
    dict(id='REV-L-FALL', type='review', kind='video', unit='U2', status='done',
         finished_at=TIE),
    # verdicts with no review finish timestamp: named, never dropped/counted
    build('M-NOFIN'),
    dict(id='REV-M', type='review', kind='video', unit='U2', status='done',
         review_verdicts={'M-NOFIN': 'shortcut'}),
    build('N-NOFIN', method_verdict='shortcut', reviewed_by='REV-N'),
    dict(id='REV-N', type='review', kind='video', unit='U2', status='done'),
    build('O-NOREVIEW', method_verdict='right way', reviewed_by='REV-MISSING'),
]}
tkind = {j['id']: j.get('kind') for j in tie['jobs']}
tr = T.first_round_verdicts(tie, tkind, T0, T1)
chk(tr['first_round_shortcut_ids'] == ['J-TIE', 'L-TIE'] and tr['first_round_right'] == 1
    and tr['first_round_n'] == 3,
    f"same-timestamp shortcut-then-right counts shortcut; right-then-shortcut "
    f"counts right; fallback tie by review position (got {tr})")
chk(tr['first_round_unwindowed'] == ['REV-M', 'REV-MISSING', 'REV-N']
    and tr['first_round_unwindowed_targets'] == ['M-NOFIN', 'N-NOFIN', 'O-NOREVIEW'],
    f"no-finish/missing-review verdicts named unwindowed, not counted (got {tr})")

# live baseline: 06:00-06:41 EST Dec 25 2026, first verdict per build
live = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobs.json')))
import focus
lkind = {j['id']: focus.job_kind(j, live) for j in live['jobs']}
base = T.first_round_verdicts(live, lkind,
                              parse_t('2026-12-25T05:59:59-05:00'),
                              parse_t('2026-12-25T06:41:59-05:00'))
chk(base['first_round_n'] == 12 and base['first_round_right'] == 8
    and base['first_round_shortcut'] == 4,
    f"live baseline 06:00-06:41 EST: 8 right / 4 shortcut of 12 (got {base})")
chk(base['first_round_shortcut_ids'] == ['U2-BUILDER-VERIFY-GEN', 'U2-FLIGHT-APEX',
                                         'U2-SELFTEST-GEN', 'U2-VERIFY-CAM-ROT'],
    f"live baseline shortcut ids (got {base['first_round_shortcut_ids']})")
# SYS-REVIEW-TIMESTAMP-WINDOW: a timeless review windows by the next recorded
# timestamp (review start, else target finish), named approx when counted;
# only no recorded timestamp anywhere stays unwindowed (tie case above).
approx = {'jobs': [
    build('P-TARGETFIN', finished_at='2026-12-25T06:15:00-05:00'),
    dict(id='REV-P', type='review', kind='video', unit='U2', status='done',
         review_verdicts={'P-TARGETFIN': 'shortcut'}),
    build('Q-REVSTART'),
    dict(id='REV-Q', type='review', kind='video', unit='U2', status='done',
         started_at='2026-12-25T06:16:00-05:00',
         review_verdicts={'Q-REVSTART': 'right way'}),
    build('R-FALLBACK', method_verdict='shortcut', reviewed_by='REV-R',
          finished_at='2026-12-25T06:17:00-05:00'),
    dict(id='REV-R', type='review', kind='video', unit='U2', status='done'),
]}
akind = {j['id']: j.get('kind') for j in approx['jobs']}
ar = T.first_round_verdicts(approx, akind, T0, T1)
chk(ar['first_round_n'] == 3 and ar['first_round_right'] == 1
    and ar['first_round_shortcut_ids'] == ['P-TARGETFIN', 'R-FALLBACK']
    and ar['first_round_approx_timestamp'] == ['REV-P', 'REV-Q', 'REV-R']
    and ar['first_round_unwindowed'] == [],
    f"timeless reviews window by recorded timestamp, approx named (got {ar})")
chk(not ({'REV-INV-U2', 'REV-RQ-FLAMENCO-TRIAL-2'} & set(base['first_round_unwindowed'])),
    f"live timeless reviews window by target finish, not unwindowed (got {base['first_round_unwindowed']})")
# live reference window 07:41-09:39 EST: the two shortcuts the timeless
# reviews hid are counted (was 3/3 right, rate 1.0, unwindowed 6)
ref = T.first_round_verdicts(live, lkind,
                             parse_t('2026-12-25T07:41:00-05:00'),
                             parse_t('2026-12-25T09:39:00-05:00'))
chk(ref['first_round_n'] == 5 and ref['first_round_right'] == 3
    and ref['first_round_shortcut'] == 2 and ref['first_round_right_rate'] == 0.6
    and ref['first_round_shortcut_ids'] == ['U2-BUILDER-CAMERA-KEYS', 'U2-BUILDER-HIDE-CARRIER']
    and ref['first_round_approx_timestamp'] == ['REV-U2-BUILDER-CAMERA-KEYS', 'REV-U2-BUILDER-HIDE-CARRIER']
    and ref['first_round_unwindowed'] == [],
    f"live 07:41-09:39: 3 right / 2 shortcut, approx named, none unwindowed (got {ref})")

# SYS-REVIEW-TIMESTAMP-WINDOW-2: invalid timestamp values never read exact
# or approx; a fake (non-review) reviewed_by windows approx/unwindowed,
# named, never exact at the unrelated job's finish.
import math
for v in [-1, 0, math.inf, -math.inf, math.nan, True, 'soon', '-1', 1, 1e308,
          '9999-12-31T00:00:00-05:00']:
    t, approx = T.verdict_time({'type': 'review', 'finished_at': v})
    chk(t is None, f'verdict_time finished_at={v!r} is not exact/approx (got {t}, {approx})')
t, approx = T.verdict_time({'type': 'review', 'finished_at': 'soon',
                            'finished': '2026-12-25T06:10:00-05:00'},
                           build('X', finished_at='2026-12-25T06:15:00-05:00'))
chk(approx and t == parse_t('2026-12-25T06:15:00-05:00'),
    f'garbage first field: consumer reads it too, falls to target approx (got {t}, {approx})')
t, approx = T.verdict_time({'type': 'review', 'started_at': -1},
                           build('X', finished_at='2026-12-25T06:15:00-05:00'))
chk(approx and t == parse_t('2026-12-25T06:15:00-05:00'),
    f'invalid started_at never approx (got {t}, {approx})')
fake = {'jobs': [
    build('S-FAKE', method_verdict='shortcut', reviewed_by='FAKE-BUILD',
          finished_at='2026-12-25T06:15:00-05:00'),
    dict(id='FAKE-BUILD', type='build', kind='video', unit='U2', status='done',
         finished_at='2026-12-25T06:20:00-05:00'),
    build('T-FAKE-NOFIN', method_verdict='right way', reviewed_by='FAKE-BUILD'),
]}
fr = T.first_round_verdicts(fake, {j['id']: j.get('kind') for j in fake['jobs']}, T0, T1)
chk(fr['first_round_shortcut_ids'] == ['S-FAKE']
    and fr['first_round_approx_timestamp'] == ['FAKE-BUILD']
    and fr['first_round_unwindowed'] == ['FAKE-BUILD']
    and fr['first_round_unwindowed_targets'] == ['T-FAKE-NOFIN'],
    f'fake reviewer: approx by target finish / unwindowed, named (got {fr})')
# compute(): fake reviewer still counts the defect / fix turn by the
# target's finish (approx), never exact at the fake's finish
comp = {'requests': [], 'jobs': [
    build('FIX-FAKE', redo_of='FIX-OLD', method_verdict='right way',
          reviewed_by='FAKE-BUILD', started_at='2026-12-25T06:05:00-05:00',
          finished_at='2026-12-25T06:15:00-05:00'),
    build('DEF-FAKE', method_verdict='shortcut', reviewed_by='FAKE-BUILD',
          finished_at='2026-12-25T06:16:00-05:00'),
    dict(id='FAKE-BUILD', type='build', kind='video', unit='U2', status='done',
         finished_at='2026-12-25T06:20:00-05:00'),
]}
cm = T.compute(comp, T0, T1)
chk(cm['fix_turn_med_min'] == 10.0 and cm['defects_pre_hadi'] == 1,
    f"compute fake reviewer: turn/defect by target finish (got {cm['fix_turn_med_min']}, {cm['defects_pre_hadi']})")

# SYS-FIX-TURN-LEGACY-VERDICT: backfill verdicts excluded from fix
# turnaround and named in fix_turn_excluded (RD-AUDIO read as 535.6 min).
# Enumeration: reviewer {own, legacy, missing} x lag {<=24h, >24h}.
FT0 = parse_t('2026-12-25T00:00:00-05:00')
FT1 = parse_t('2026-12-28T00:00:00-05:00')
def ftfix(jid, rb='REV-OWN'):
    return build(jid, redo_of='OLD', method_verdict='right way', reviewed_by=rb,
                 started_at='2026-12-25T06:00:00-05:00',
                 finished_at='2026-12-25T06:10:00-05:00')
def ftrev(jid, fin, **kw):
    d = dict(id=jid, type='review', kind='video', unit='U2', status='done',
             finished_at=fin)
    d.update(kw)
    return d
def ftcell(jobs):
    return T.compute({'requests': [], 'jobs': jobs}, FT0, FT1)
c = ftcell([ftfix('FIX-OWN'), ftrev('REV-OWN', '2026-12-25T06:30:00-05:00')])
chk(c['fix_n'] == 1 and c['fix_turn_med_min'] == 30.0 and c['fix_turn_excluded'] == [],
    f"fix-turn own review lag 20m counted (got {c['fix_turn_med_min']}, {c['fix_turn_excluded']})")
c = ftcell([ftfix('FIX-OWN'), ftrev('REV-OWN', '2026-12-26T06:10:00-05:00')])
chk(c['fix_n'] == 1 and c['fix_turn_excluded'] == [],
    'fix-turn lag exactly 24h counted (over = strictly over)')
c = ftcell([ftfix('FIX-OWN'), ftrev('REV-OWN', '2026-12-26T06:10:01-05:00')])
chk(c['fix_n'] == 0 and c['fix_turn_excluded'] == ['FIX-OWN'],
    f"fix-turn lag 24h+1s excluded+named (got {c['fix_turn_excluded']})")
for rid, kw in [('REV-LEGACY-U3-NO-METHOD-VERDICT', {}), ('rev-legacy-x', {}),
                ('REV-BATCH', {'method_verdict': 'mixed: 1 right way, 1 not reviewed - legacy'}),
                ('REV-BATCH', {'review_verdicts': {'OTHER': 'not reviewed - legacy'}})]:
    c = ftcell([ftfix('FIX-LEG', rb=rid), ftrev(rid, '2026-12-25T15:00:00-05:00', **kw)])
    chk(c['fix_n'] == 0 and c['fix_turn_excluded'] == ['FIX-LEG'],
        f"fix-turn legacy reviewer {rid} excluded+named (got n={c['fix_n']}, {c['fix_turn_excluded']})")
c = ftcell([ftfix('FIX-MISS', rb='REV-MISSING')])
chk(c['fix_n'] == 0 and c['fix_turn_excluded'] == ['FIX-MISS'],
    'fix-turn missing reviewer excluded+named')
for rb in [['REV-OWN'], {'id': 'REV-OWN'}, 42, True, '']:
    c = ftcell([ftfix('FIX-HOSTILE', rb=rb), ftrev('REV-OWN', '2026-12-25T06:30:00-05:00')])
    chk(c['fix_n'] == 0 and c['fix_turn_excluded'] == ['FIX-HOSTILE'],
        f'fix-turn hostile reviewed_by={rb!r} excluded+named, no crash')
c = ftcell([ftfix('FIX-EARLY'), ftrev('REV-OWN', '2026-12-25T05:00:00-05:00')])
chk(c['fix_n'] == 0 and c['fix_turn_excluded'] == ['FIX-EARLY'],
    'fix-turn verdict before start excluded+named (never negative)')
# live known-bad window: RD-AUDIO legacy backfill, was 535.6 n=1
c = T.compute(live, parse_t('2026-12-26T05:39:00-05:00'),
              parse_t('2026-12-26T07:39:00-05:00'))
chk('RD-AUDIO' in c['fix_turn_excluded'] and c['fix_turn_med_min'] != 535.6,
    f"live 05:39-07:39 Dec 26 RD-AUDIO excluded+named (got med={c['fix_turn_med_min']} "
    f"n={c['fix_n']} excl={c['fix_turn_excluded']})")

print('ALL PASS' if ok else 'FAILURES')
sys.exit(0 if ok else 1)
