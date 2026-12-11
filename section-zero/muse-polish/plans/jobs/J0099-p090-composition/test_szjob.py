import sys,pathlib,importlib.util,subprocess
spec=importlib.util.spec_from_file_location('sz','/tmp/p090/sz_job.py'); sz=importlib.util.module_from_spec(spec); spec.loader.exec_module(sz)
T=pathlib.Path('/tmp/p090/t'); sz.POLISH=T; sz.JOBS=T/'plans/JOBS.md'; sz.TIMINGS=T/'TIMINGS.md'; sz.LESSONS=T/'plans/LESSONS.md'; sz.PLAYBOOKS=T/'plans/playbooks'; sz.LOCKS=T/'plans/locks'
def run(args):
    sys.argv=['sz_job.py']+args
    try: sz.main(); return 'ok'
    except SystemExit as e: return f'EXIT: {e}'
print('1 bad cat:', run(['job','start','--family','FIX','--cat','JSONX','--agent','aaaa1111','--title','t']))
print('2 good cat:', run(['job','start','--family','FIX','--cat','JSON-1','--agent','aaaa1111','--title','t']))
jid=[l for l in sz.JOBS.read_text().splitlines() if l.startswith('| J')][-1].split('|')[1].strip(); print('   id',jid)
print('3 self review:', run(['job','start','--family','REVIEW','--cat','REVIEW','--of',jid,'--agent','aaaa1111','--title','r']))
print('4 other review:', run(['job','start','--family','REVIEW','--cat','REVIEW','--of',jid,'--agent','bbbb2222','--title','r']))
print('5 end no eff:', run(['job','end',jid,'--status','done']))
print('6 end no lesson:', run(['job','end',jid,'--status','done','--effective','pending: x BEFORE 3']))
for i in range(5):
    run(['job','start','--family','FIX','--cat','PULSE-ADD','--agent','cccc','--title',f'p{i}'])
    j=[l for l in sz.JOBS.read_text().splitlines() if l.startswith('| J')][-1].split('|')[1].strip()
    print(f'7.{i} end ok:', run(['job','end',j,'--status','done','--effective','effective: offset 95→−20 ms','--lesson','PULSE-ADD: none: matched']))
print('8 condensed:', run(['lesson-condensed','PULSE-ADD','CND-9']))
print('9 audit:'); run(['job','audit'])
print(sz.LESSONS.read_text()[-400:])
