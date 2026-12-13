# v97 planted bad case: collect past panel deadline must serve previous
# panel labelled stale, never blow the 150 s caller timeout (row 8384).
import importlib.util, pathlib, time
here = pathlib.Path(__file__).parent
src = (here/'collect.py').read_text()
assert 'VERSION = 97' in src and 'panel deadline 110s' in src and 'GH call deadline 20s' in src
spec = importlib.util.spec_from_file_location('collect_v97', here/'collect.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
sp = m.stale_panel('trajectories')  # not in last_good: snapshot fallback
assert sp and sp['stale'] is True and sp['stale_since'], sp
m.T0 = time.time() - 200  # planted: already past deadline
ran = []
out = m.panel('trajectories', lambda: ran.append(1) or {'fresh': True})
assert not ran and out['stale'] is True and 'deadline' in out['stale_reason'], out
print('test_v97 ok')
