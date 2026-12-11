import importlib.util,pathlib,json,sys,base64
sp=importlib.util.spec_from_file_location('sz',str(pathlib.Path.home()/'workspace/section-zero/polish/pipeline/wt/tools/sz_job.py'))
sz=importlib.util.module_from_spec(sp); sys.argv=sys.argv[:1]+['x']; sp.loader.exec_module(sz)
BR='muse/section-zero-polish'
h=sz.head(BR); t=sz.api('GET',f'/git/trees/{h}')
e=next(x for x in t['tree'] if x['path']=='HQ.json')
b=sz.api('GET',f"/git/blobs/{e['sha']}")
open('HQ.json','wb').write(base64.b64decode(b['content'])); json.dump({'head':h,'blob':e['sha']},open('pre.json','w'))
d=json.load(open('HQ.json')); ids=[m.get('id','') for m in d['messages']]
print(h,len(ids),[i for i in ids if i.startswith('m-muse-0')][-6:])
