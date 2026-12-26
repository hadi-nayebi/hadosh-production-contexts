import ast, re, sys, os
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
src=open(os.path.join(OPS,'roles/test_roles_fix.py')).read()
tree=ast.parse(src)
table=None; exact=None
for node in ast.walk(tree):
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name) and t.id=='ORDER_GATE_TABLE':
                table=ast.literal_eval(node.value)
            if isinstance(t, ast.Name) and t.id=='_EXACT_STATE':
                exact=ast.literal_eval(node.value)
from collections import Counter
print('templates', len(table), Counter(table.values()))
ln={t:c for t,c in table.items() if c in ('launch-nothing','no-launch')}
print('launch-nothing/no-launch', len(ln), 'exact-state listed', len(exact))
# broader audit: any done-when mentioning running/runs/worker(s)/job(s) counts, at least/exactly/minimum, numbers
broad=re.compile(r'running|\bruns?\b|worker|at least|exactly|minimum|\b\d+\b|\bone\b|\btwo\b|\bthree\b', re.I)
print('\n-- launch-nothing/no-launch templates whose DONE-WHEN matches broad audit --')
for t,c in sorted(ln.items()):
    dw=t.split('Done when',1)[-1]
    if broad.search(dw):
        print(c, '| listed' if t in exact else '| NOT LISTED', '|', t)
print('\n-- launch-nothing/no-launch templates whose BODY (pre Done-when) matches broad audit --')
for t,c in sorted(ln.items()):
    body=t.split('Done when',1)[0]
    if broad.search(body):
        print(c, '|', t)
print('\n-- ALL classes: done-when with runs/running (class check) --')
for t,c in sorted(table.items()):
    dw=t.split('Done when',1)[-1]
    if re.search(r'\bruns\b|running', dw):
        print(c,'|',t)
# builder regex replication
exact_re=re.compile(r"\b(?:one|\d+)\b[^.]*\b(?:runs|running|covers)\b|\bevery running\b|\brunning jobs match running workers\b|\bno running job\b|\bworker is running\b|\bworkers run\b|\bjobs run\b")
flagged={t for t,c in table.items() if c in ('launch-nothing','no-launch') and exact_re.search(t.split('Done when',1)[-1])}
print('\nbuilder regex flagged == listed:', flagged==set(exact), len(flagged))
