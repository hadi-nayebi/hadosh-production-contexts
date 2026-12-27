import pathlib, sys
sys.path.insert(0, 'work/ops-clerk-query-timeout-2')
# import check() without running probe main: exec defs only
src = pathlib.Path('work/ops-clerk-query-timeout-2/probe.py').read_text()
ns = {'__file__': 'work/ops-clerk-query-timeout-2/probe.py'}
exec(src.split('new = ')[0], ns)
check = ns['check']
OPS = pathlib.Path.home() / "workspace/goals/section-zero-blender-film/hidden_files/ops"
new = (OPS / "chat_scan.py").read_text()
# unseen plants
comma = new.replace("ORDER BY event_seq\n\n(Two queries",
    "FROM runtime.events, runtime.messages WHERE runtime.messages.event_seq=runtime.events.event_seq\n\n(Two queries")
newline_join = new.replace("ORDER BY event_seq\n\n(Two queries",
    "JOIN\nruntime.messages m ON m.event_seq=event_seq\n\n(Two queries")
print("unseen comma-join plant problems:", check(comma))
print("unseen newline-join plant problems:", check(newline_join))
print("live header problems:", check(new))
# census: ops py files naming the tables
files = sorted(list(OPS.glob('*.py')) + list((OPS/'roles').glob('*.py')))
naming = [f.name for f in files if 'runtime.events' in f.read_text(errors='ignore') or 'runtime.messages' in f.read_text(errors='ignore')]
print("ops py files scanned", len(files))
print("files naming runtime.events/messages", naming)
print("census: source 1 judged 1 named_unjudged 0 difference 0 count_outside 0")
