"""Planted test FIX-STAGEWRITER-BUDGET (2026-12-20): an 11-file job + a 209-file job (> HOUR_CAP)
livelocked the writer (each cycle spent its hour budget on blobs, hit the cap, put all back).
Run: STAGE_HID=$(mktemp -d) python3 tests/test_stage_writer_budget.py"""
import os, sys, tempfile
os.environ.setdefault('STAGE_HID', tempfile.mkdtemp())
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stage_writer as w
def E(i, nb, nt=1): return {'id': i, 'job_id': i, 'files': [{'rel': f'a/{i}{k}.png', 'sha': f'{i}{k}'} for k in range(nb)] + [{'rel': f's/{i}{k}.json', 'sha': 't'} for k in range(nt)]}
u4, u8, sm = E('U4', 9, 2), E('U8', 205, 4), E('SM', 2)
t, r = w.budget_split([u4, u8, sm], w.HOUR_CAP - w.RESERVE, {})
assert [e['id'] for e in t] == ['U4'] and [e['id'] for e in r] == ['U8', 'SM']
t, r = w.budget_split([u8, sm], 143, {})
assert len(t) == 1 and t[0]['_partial'] and len(t[0]['files']) == 143 and all(f['rel'].endswith('.png') for f in t[0]['files']) and r[0] is u8
rem = {f['rel']: f['sha'] for f in u8['files'] if f['rel'].endswith('.png')}
t, r = w.budget_split([u8, sm], 10, rem); assert [e['id'] for e in t] == ['U8', 'SM'] and not t[0].get('_partial')
t, r = w.budget_split([u4, sm], 3, {}); assert len(t) == 1 and t[0]['_partial'] and len(t[0]['files']) == 3 and [e['id'] for e in r] == ['U4', 'SM']
t, r = w.budget_split([u4, sm], 0, {}); assert t == [] and [e['id'] for e in r] == ['U4', 'SM']
q = os.path.join(os.environ['STAGE_HID'], 'STAGE_QUEUE.jsonl'); open(q, 'w').close()
w.put_back([dict(u8, _partial=True)]); assert open(q).read() == ''
t, r = w.budget_split([E('M', 131), sm], 63, {}); assert len(t) == 1 and t[0]['_partial'] and len(t[0]['files']) == 63 and r[0]['id'] == 'M'
print('PASS test_stage_writer_budget')
