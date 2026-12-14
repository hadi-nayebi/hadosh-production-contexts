# v97 planted bad case: collect past panel deadline must serve previous
# panel labelled stale, never blow the 150 s caller timeout (row 8384).
import importlib.util, pathlib, time
here = pathlib.Path(__file__).parent
src = (here/'collect.py').read_text()
# version-agnostic (8384 re-check 2026-12-14: VERSION=147, exact-version assert rotted)
assert 'v97 panel deadline (row 8384)' in src and '_run_deadline' in src and 'LOCK_NB' in src
spec = importlib.util.spec_from_file_location('collect_v97', here/'collect.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
sp = m.stale_panel('trajectories')  # not in last_good: snapshot fallback
assert sp and (sp.get('stale') or sp.get('panel_stale')) and sp['stale_since'], list(sp)[:5] if sp else sp  # v137+: panel_stale
m.T0 = time.time() - 200  # planted: already past deadline
ran = []
out = m.panel('trajectories', lambda: ran.append(1) or {'fresh': True})
assert not ran and (out.get('stale') or out.get('panel_stale')) and 'deadline' in out['stale_reason'], out.get('stale_reason')
print('test_v97 ok')
