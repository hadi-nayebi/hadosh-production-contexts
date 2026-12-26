"""Fixture test for method_panel.py (DASH-METHOD, H116). Run: python3 test_method_panel.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import method_panel as M
B = lambda i, st='done', **k: dict(id=i, type='build', status=st, **k)
ok = True
def chk(c, msg):
    global ok; print(('PASS ' if c else 'FAIL ') + msg); ok &= bool(c)
reg = {'jobs': [
 B('A', method_verdict='pro', method_source='Blender manual'),
 B('Bn', method_verdict='pro'),
 B('C', method_verdict='shortcut'),
 B('D', method_verdict='shortcut'),
 dict(id='REDO-D', type='build', status='scheduled', redo_of='D'),
 B('E'),
 B('F', st='code-done', method_verdict='unsure'),
 B('G', st='scheduled', method_verdict='pro', method_source='x'),
 B('H', st='superseded'),
 dict(id='R', type='review', status='done', method_verdict='pro', method_source='x'),
 B('I', method_verdict='weird'),
 dict(id='REDO-X', type='build', status='done', redo_of='C2'),
]}
m = M.metrics(reg)
chk(m['right'] == ['A'], 'right only with a cited source')
chk(sorted(m['unsure']) == ['Bn', 'F', 'I'], 'unsure: no source / unsure / unknown wording')
chk(sorted(m['shortcut']) == ['C', 'D'], 'shortcut bucket')
chk(m['unreviewed'] == ['E'], 'unreviewed shown honestly')
chk(m['n'] == 7, 'scope = finished builds excluding redo jobs')
chk(m['no_redo'] == ['C'], 'shortcut without redo job detected')
chk(m['redo_open'] == ['REDO-D'] and m['redo_done'] == ['REDO-X'], 'redo open/done counts')
d = M.diag(m)
chk(any(x['sev'] == 3 and 'C' in x['problem'] for x in d), 'DO NOW order for shortcut without redo')
chk(any(x['sev'] == 2 for x in d), 'DO NOW order for unreviewed with no method review')
reg['jobs'].append(dict(id='REV-METHOD', type='review', status='running', task='Method review'))
chk(not any(x['sev'] == 2 for x in M.diag(M.metrics(reg))), 'no unreviewed order while a method review runs')
chk(M.colour(m) == '#C62828', 'red when any shortcut')
chk(M.colour(M.metrics({'jobs': [B('A', method_verdict='pro', method_source='s')]})) == '#00664A', 'green only when all right')
chk(M.colour(M.metrics({'jobs': [B('E')]})) == '#B26A00', 'amber when unreviewed, never green')
r2 = {'jobs': [B('A', method_verdict='shortcut'), B('B', method_verdict='shortcut'),
               dict(id='RD', type='build', status='scheduled', redo_of='A,B')]}
chk(M.metrics(r2)['no_redo'] == [], 'comma-separated redo_of links both jobs')
r3 = {'jobs': [B('RW1', method_verdict='right way', method_source='s'),
               B('RW2', method_verdict='right way (REV-X)', method_source='s'),
               B('RW3', method_verdict='right_way', method_source='s')]}
chk(sorted(M.metrics(r3)['right']) == ['RW1', 'RW2', 'RW3'],
    '"right way" wording variants count as right, not unsure (Dec 25 2026)')
print('LINE:', m['line']); sys.exit(0 if ok else 1)
