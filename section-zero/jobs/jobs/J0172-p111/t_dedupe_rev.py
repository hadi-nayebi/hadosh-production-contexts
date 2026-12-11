import sys, importlib.util, os
os.environ.setdefault('SZ_POLISH','/tmp/rev-p111/pol'); os.makedirs('/tmp/rev-p111/pol/plans',exist_ok=True)
spec=importlib.util.spec_from_file_location('js', sys.argv[1]); js=importlib.util.module_from_spec(spec); spec.loader.exec_module(js)
H='| job | family | category | stretch | agent | title | start (EST) | end (EST) | took | status | effective | commit | deliverable | note | assignee |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n'
def row(j,ag,st,en,status,note=''): return f'| {j} | FIX | JSON-1 | b1 | {ag} | t | {st} | {en} | | {status} | — | — | — | {note} | ravi |\n'
S='2026-12-11 05:00:00'; E='2026-12-11 05:10:00'
ok=True
def chk(name,inp,exp):
    global ok
    out=js.dedupe_jobs((H+''.join(inp)).encode()).decode()
    r=out==H+''.join(exp); ok&=r; print('PASS' if r else 'FAIL', name)
    if not r: print(out)
# paused (end set) vs later ready (same end) -> ready
chk('paused vs ready', [row('J1','a',S,E,'paused'), row('J1','a',S,E,'ready','n')], [row('J1','a',S,E,'ready','n')])
# ready vs resumed -> resumed, order independent
chk('resumed beats ready', [row('J1','a',S,'','resumed→J2'), row('J1','a',S,'','ready')], [row('J1','a',S,'','resumed→J2')])
# running vs done
chk('done beats running', [row('J1','a',S,'','running'), row('J1','a',S,E,'pass')], [row('J1','a',S,E,'pass')])
# different jobs same id kept
chk('same id other agent kept', [row('J1','a',S,'','running'), row('J1','b','2026-12-11 05:00:01','','running')], [row('J1','a',S,'','running'), row('J1','b','2026-12-11 05:00:01','','running')])
# short legacy row and non-J lines untouched; duplicates in between preserved position
short='| J0009 | x | y |\n'
chk('short row + position', [row('J1','a',S,'','running'), short, 'some text\n', row('J1','a',S,E,'fail')], [row('J1','a',S,E,'fail'), short, 'some text\n'])
chk('exact dup collapse', [short, short], [short])
# agent with suffix "ravi-sub P059" vs "ravi-sub" -> key uses first word
chk('agent first word', [row('J1','ravi-sub P059',S,'','running'), row('J1','ravi-sub P059',S,E,'pass')], [row('J1','ravi-sub P059',S,E,'pass')])
print('ALL PASS' if ok else 'SOME FAIL')
