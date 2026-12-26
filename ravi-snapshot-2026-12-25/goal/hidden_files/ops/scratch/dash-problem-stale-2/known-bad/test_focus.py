"""Fixture test for focus.py + focus-aware orders (DASH-READY-FOCUS, H121).
Run: python3 test_focus.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import focus as F

ok = True
def chk(c, msg):
    global ok
    print(('PASS ' if c else 'FAIL ') + msg)
    ok &= bool(c)

reg = {'focus': {'unit': 'U1', 'rule': 'Only Unit 1 jobs run'}}
allowed = F.focus_units(reg)
chk(allowed == {'U1'}, 'focus unit read from jobs.json data, not hard-coded')
chk(F.focus_units({'focus': {'unit': 'U1', 'allowed_units': ['U2']}}) == {'U1', 'U2'},
    'allowed_units names the pipeline next unit')
chk(F.focus_units({}) == set(), 'no focus in register = unrestricted')

J = lambda i, **k: dict(id=i, **k)
chk(F.item_units(J('FA-J3', task='U5 fourth-direction FAR from data')) == {'U5'}, 'task-leading U5')
chk(F.item_units(J('FA-J12', task='U6 Hub tails/grid origin')) == {'U6'}, 'task-leading U6')
chk(F.item_units(J('RD-A07B10', task='U5+U6 leader/trace rods')) == {'U5', 'U6'}, 'U5+U6 pair')
chk(F.item_units(J('FA-J18', task='U4->U5 join one transform')) == {'U4', 'U5'}, 'U4->U5 join')
chk(F.item_units(J('RD-U2-NATIVE', task='Unit 2 render route (Unit 1 plates)')) == {'U2'},
    'id unit wins over a later reference')
chk(F.item_units(J('GATE-U2-FRESH', task='Fresh Unit 2 frame dump')) == {'U2'}, 'id segment U2')
chk(F.item_units(J('U34-SESSIONS', units=['U3', 'U4'])) == {'U3', 'U4'}, 'explicit units list')
chk(F.item_units(J('CYCLES-U56')) == {'U5', 'U6'}, 'U56 id pair convention')
chk(F.item_units(J('RD-ENC', task='One encode; U5/U6 light routes use bt709')) == {'U5', 'U6'},
    'units named mid-task still count')
chk(F.item_units(J('U1-LETTER-PROOF', unit='U1', task='One proof frame')) == {'U1'}, 'explicit unit field')
chk(F.item_units(J('GATE-EVAL-HOLES', task='gate must FAIL on stored-key dumps')) == set(),
    'kit/gate work is unit-neutral')
chk(F.item_units(J('RD-KIT-GRID', units=[], title='Redo grid look')) == set(),
    'explicit empty units = neutral')

chk(F.rank(J('U1-X'), allowed) == 0, 'focus-unit job ranks first')
chk(F.rank(J('KIT-X'), allowed) == 1, 'unit-neutral job refills after focus work')
chk(F.rank(J('FA-J3', task='U5 x'), allowed) is None, 'held-unit job never ready')
chk(F.rank(J('RENDER-S1-U1', unit='U1', status='held', held_reason='audit'), allowed) is None,
    'held focus-unit job is not ready')
chk(F.rank(J('FA-J3', task='U5 x'), set()) == 0, 'no focus = old behaviour')

ready = [J('FA-J3', task='U5 a'), J('GRID-BENCH', task='bench'), J('U1-LETTER-PROOF', unit='U1'),
         J('FA-J11', task='U6 b'), J('GATE-X', task='gate')]
chk([j['id'] for j in F.ready_first(ready, allowed)] == ['U1-LETTER-PROOF', 'GATE-X'],
    'refill: focus first, positive-neutral after, held/unproven dropped')
chk(F.rank(J('GRID-BENCH', type='research', task='Run origin-grid/stability/grid-method-bench.py at next free slot'), allowed) is None,
    'GRID-BENCH: no unit named is not neutral (01:35 regression)')
chk(F.rank(J('FA-J35', type='build', task='Harden FA-J22 fix script before any reuse'), allowed) is None,
    'FA-J35: no unit named is not neutral (01:35 regression)')
chk(F.rank(J('SHARED-X', type='build', units=[]), allowed) == 1,
    'explicit empty units = positively neutral')
chk(F.rank(J('DASH-X', type='ops'), allowed) == 1, 'ops work is positively neutral')

# jobs_diag: 1 worker running, held jobs ready by deps -> only in-focus ordered
import dashboard as D
reg2 = {'focus': {'unit': 'U1'}, 'requests': [], 'jobs': [
    dict(id='FA-J2', type='build', status='done', request='H1'),
    dict(id='FA-J3', type='build', status='scheduled', request='H1', task='U5 fourth direction', depends=['FA-J2']),
    dict(id='FA-J11', type='build', status='scheduled', request='H1', task='U6 FILM_FRAME', depends=['FA-J2']),
    dict(id='FA-J13', type='build', status='scheduled', request='H1', task='U6 grid windows', depends=['FA-J2']),
    dict(id='U1-LETTER-PROOF', type='review', status='scheduled', request='H1', unit='U1', depends_on=['FA-J2']),
]}
diag = D.jobs_diag(reg2, [dict(status='running', name='w1')])
orders = ' '.join(d['change'] for d in diag)
chk('U1-LETTER-PROOF' in orders, 'jobs_diag orders the ready Unit 1 job')
chk(not any(x in orders for x in ('FA-J3', 'FA-J11', 'FA-J13')),
    'jobs_diag never orders held Unit 5/6 jobs')
reg2['jobs'] += [
    dict(id='GRID-BENCH', type='research', status='scheduled', request='H1',
         task='Run origin-grid/stability/grid-method-bench.py at next free slot; record file size, RSS, frame_set ms'),
    dict(id='FA-J35', type='build', status='scheduled', request='H1',
         task='Harden FA-J22 fix script before any reuse: recursive subtree walk'),
]
orders = ' '.join(d['change'] for d in D.jobs_diag(reg2, [dict(status='running', name='w1')]))
chk(not any(x in orders for x in ('GRID-BENCH', 'FA-J35')),
    'jobs_diag never orders GRID-BENCH/FA-J35 during Unit-1 focus')

# method_panel: counts film-wide, orders in-focus only
import method_panel as M
reg3 = {'focus': {'unit': 'U1'}, 'jobs': [
    dict(id='FA-J12', type='build', status='done', task='U6 Hub tails'),
    dict(id='U1-NEW', type='build', status='done', unit='U1'),
    dict(id='FA-J20', type='build', status='done', task='U6 x', method_verdict='shortcut'),
]}
m = M.metrics(reg3)
chk(sorted(m['unreviewed']) == ['FA-J12', 'U1-NEW'], 'method counts stay film-wide')
chk(m['unreviewed_focus'] == ['U1-NEW'] and m['no_redo_focus'] == [],
    'method orders filtered to focus')
d = M.diag(m)
chk(any('U1-NEW' in x['problem'] for x in d) and not any('FA-J12' in x['problem'] for x in d),
    'no review order for held-unit build FA-J12')

print('ALL PASS' if ok else 'FAILURES')
sys.exit(0 if ok else 1)
