# v115 planted/real: locked extra-slot shown proposed must be caught; hinge parts reconcile
import importlib.util, os
spec=importlib.util.spec_from_file_location("unitmap", os.path.join(os.path.dirname(__file__),"unitmap.py"))
um=importlib.util.module_from_spec(spec); spec.loader.exec_module(um)
m=um.build()
assert m['beats_total']==195 and m['units_total']==14, (m['beats_total'],m['units_total'])
assert m['hinge_parts']==['B021s1','B036s1'] and m['transcript_lines_total']==197, m['hinge_parts']
assert all(u['state'] in ('locked','approved') for u in m['units']), [(u['label'],u['state']) for u in m['units']]
assert 'B101.1' in m['beats'] and 'B101.0a' not in m['beats']
assert um.self_test(m)==[] and len(um.self_test(m,planted=True))>=4
print('test_v115 PASS: 195 beats +2 hinge parts=197 lines, 14/14 locked/approved, B101.1 renumbered, planted locked-proposed caught')
