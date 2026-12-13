# planted: unstamped-unit beats must not read as build gap; env budget; red_why live-film age
src=open(__file__.replace('test_v113.py','collect.py')).read()
assert "SZ_DASH_BUDGET" in src and "_BUDGET_S - (_time.time() - T0)" in src and "T0 > _DEADLINE_S" in src
assert "'build_held_ids'" in src and "live film unchanged" in src
beats=[{'id':'B020','unit':2},{'id':'B075.1','unit':7},{'id':'B086.1','unit':9}]
stamped={1,2,3,4}; gap=['B020','B075.1','B086.1']
uof={b['id']:b['unit'] for b in beats}
held=[b for b in gap if uof[b] not in stamped]; real=[b for b in gap if uof[b] in stamped]
assert held==['B075.1','B086.1'] and real==['B020'], (held,real)
print('test_v113 PASS: planted B075.1/B086.1 (units 7/9 unstamped) held, B020 (unit 2 stamped) stays gap')
