import sys,datetime,json
sys.path.insert(0,'/home/hatch/workspace/custom-connectors/custom.github-pat/bin')
import gh
R='/repos/hadi-nayebi/hadosh-production-contexts'
def body(x):
    st,d=x
    if isinstance(d,dict) and 'body' in d and 'status' in d: d=d['body']
    return st,d
out={}
for s in sys.argv[1:]:
    st,d=body(gh.call('GET',f'{R}/commits/{s}'))
    if st!=200 or not isinstance(d,dict) or 'sha' not in d: print(s,'MISSING',st); continue
    t=datetime.datetime.fromisoformat(d['commit']['committer']['date'].replace('Z','+00:00'))-datetime.timedelta(hours=5)
    fs=[f['filename'] for f in d.get('files',[])]
    out[s]={'time':t.strftime('%H:%M:%S'),'files':fs,'msg':d['commit']['message']}
    print(s,t.strftime('%H:%M:%S'),len(fs),'|',d['commit']['message'][:80].replace('\n',' '))
    for f in fs[:12]: print('    ',f)
for b in ['muse/sz-plans','muse/sz-b016-020','muse/section-zero-polish']:
    st,d=body(gh.call('GET',f'{R}/branches/'+b.replace('/','%2F')))
    print(b, d.get('commit',{}).get('sha','?')[:7] if isinstance(d,dict) else st)
json.dump(out,open('/home/hatch/workspace/section-zero/polish/plans/observe/audit/commits.json','w'),indent=1)
