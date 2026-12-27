import json,sys,subprocess,base64,os
G=os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py')
sb=json.load(open('prod-sha-branches.json')); inv={b:s for s,bs in sb.items() for b in bs}
br=sys.argv[1]
t={e['path']:e for e in json.load(open(f'trees/{inv[br]}.json'))['tree']}
for p in sys.argv[2:]:
    e=t[p]
    out=subprocess.run(['python3',G,'get',f"/repos/hadi-nayebi/hadosh-production-contexts/git/blobs/{e['sha']}"],capture_output=True,text=True).stdout
    d=json.loads(out); d=d.get('data',d)
    dst='repo/'+br.replace('/','_')+'/'+p
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    open(dst,'wb').write(base64.b64decode(d['content']))
    print(dst,os.path.getsize(dst))
