"""SYS-CLAIMPROOF-QUALITY-U3-3 enumeration test: finished_at spelling x window position
through cpq_enum.in_window; plus live set equality against the reviewer's 59/39 and
known-bads that must fail."""
import sys, datetime as dt, copy
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/scratch/claimproof-quality-u3-2')
import cpq_enum as C
tz = dt.timezone(dt.timedelta(hours=-5))
POS = {'before': dt.datetime(2026,12,25,11,59,0,tzinfo=tz), 'in': dt.datetime(2026,12,25,14,0,0,tzinfo=tz),
       'edge0': dt.datetime(2026,12,25,12,0,0,tzinfo=tz), 'edge1': dt.datetime(2026,12,25,16,49,0,tzinfo=tz),
       'after': dt.datetime(2026,12,25,16,50,0,tzinfo=tz)}
EXP = {'before': False, 'in': True, 'edge0': True, 'edge1': True, 'after': False}
ok = fail = 0
def check(name, cond):
    global ok, fail
    if cond: ok += 1
    else: fail += 1; print('FAIL', name)
V = {'id': 'REV-X', 'method_verdict': 'shortcut'}
for pos, t in POS.items():
    forms = {'iso': t.isoformat(), 'iso_utc': t.astimezone(dt.timezone.utc).isoformat(),
             'epoch_int': int(t.timestamp()), 'epoch_float': t.timestamp() + (0.0 if pos.startswith('edge') else 0.25)}
    for f, v in forms.items():
        check(f'{f}/{pos}', C.in_window(dict(V, finished_at=v), pre={}) == EXP[pos])
check('epoch 0.25s past edge1 out', C.in_window(dict(V, finished_at=POS['edge1'].timestamp()+0.25), pre={}) is False)
GARBAGE = [True, False, 'garbage', '', '2026-12-25 14:00', '25/12/2026', float('inf'), float('nan'), -1,
           10**400, 0, [1], {'t': 1}, 5e12]
for g in GARBAGE:
    try:
        C.in_window(dict(V, finished_at=g), pre={}); check(f'garbage {g!r:.20} refused', False)
    except C.FinishedAtError as e:
        check(f'garbage {g!r:.20} named', 'REV-X' in str(e))
# absent
check('absent no verdict -> out', C.in_window({'id': 'REV-Y'}, pre={}) is False)
check('absent verdict, verdict before 12:00 -> out', C.in_window(dict(V), pre={'REV-X': dict(V)}) is False)
try:
    C.in_window(dict(V), pre={}); check('absent verdict, no pre-window verdict refused', False)
except C.FinishedAtError as e:
    check('absent verdict refused by name', 'REV-X' in str(e))
# live set equality vs reviewer probe list (ISO or epoch, any parse)
import jobsdb
d = jobsdb.read()
rev = [j for j in d['jobs'] if C.gave_verdict(j) and C.in_window(j)]
sc = {j['id'] for j in rev if C.verdict(j).startswith('shortcut')}
check('live 59 reviews', len(rev) == 59); check('live 39 shortcut', len(sc) == 39)
check('listed == shortcut', {h[0] for h in C.HOLES} == sc)
DROPPED7 = {'REV-GATE-U2-GEN','REV-GATE-U2-GEN-2','REV-GATE-U2-GEN-3','REV-SYS-DAILIES-TRIGGER',
            'REV-SYS-DAILIES-TRIGGER-2','REV-SYS-ESTIMATE-DONE-PROMISE','REV-SYS-WRANGLER-ESTIMATE-BIND'}
check('7 dropped now counted', DROPPED7 <= sc)
# known-bads: round-2 parser on the same live data must miss the epoch reviews
import cpq_enum_r2 as R2
r2 = {j['id'] for j in d['jobs'] if R2.gave_verdict(j) and R2.in_window(j)}
check('known-bad: round-2 parser drops reviews', len(r2) < 59)
# known-bad: a hole list missing one dropped review fails main's set equality
saved = C.HOLES
C.HOLES = [h for h in saved if h[0] != 'REV-GATE-U2-GEN']
try:
    C.main(); check('known-bad missing review fails', False)
except AssertionError: check('known-bad missing review fails', True)
C.HOLES = saved
# known-bad: class/check mismatch (U2-COMPARE H4 as d) fails
C.HOLES = [(h[0], h[1], 'd', h[3], h[4]) if h[1].startswith('H4 provenance') else h for h in saved]
check('known-bad G1-only catch filed d', bool(C.class_check_consistent()))
C.HOLES = saved
print(f'{ok} PASS, {fail} FAIL'); print('ALL PASS' if not fail else 'FAILED'); sys.exit(1 if fail else 0)
