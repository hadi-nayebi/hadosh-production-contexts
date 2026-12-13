# planted: B101.0a (Unit12 v6 inserted beat) must be a beat; B094j/B060-ALT-a versions must not
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitmap
assert unitmap.BEAT_RX.match('B101.0a') and unitmap.BEAT_RX.match('B035.1')
assert not unitmap.BEAT_RX.match('B094j') and not unitmap.BEAT_RX.match('B060-ALT-a')
um=unitmap.build()
assert 'B101.0a' in um['beats'], um['beats_total']
u12=[u for u in um['units'] if u['n']==12][0]
ids=[b['id'] for b in u12['beats']]
assert ids.index('B101') < ids.index('B101.0a') < ids.index('B101.1'), ids
assert unitmap.self_test(um)==[], unitmap.self_test(um)
print('test_unitmap_pointletter PASS B101.0a in Unit12, total', um['beats_total'])
