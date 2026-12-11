import importlib.util,pathlib,json,sys,base64,time
sp=importlib.util.spec_from_file_location('sz',str(pathlib.Path.home()/'workspace/section-zero/polish/pipeline/wt/tools/sz_job.py'))
sz=importlib.util.module_from_spec(sp); sys.argv=sys.argv[:1]+['x']; sp.loader.exec_module(sz)
BR='muse/sz-voice-ravi-full'; DIR='system/scenes/assets/audio/voice/placeholder-ravi/'
files=[(DIR+f.name,f.read_bytes()) for f in sorted(pathlib.Path('wav').glob('*.wav'))]+[(DIR+'MANIFEST.json',pathlib.Path('MANIFEST.json').read_bytes())]
h=sz.head(BR); base=sz.api('GET',f'/git/commits/{h}')['tree']['sha']
cache=json.load(open('blobs.json')) if pathlib.Path('blobs.json').exists() else {}
tree=[]
for rel,d in files:
    k=sz.bsha(d)
    if cache.get(rel)!=k:
        for a in range(4):
            st,r=sz.gh.call('POST',sz.REPO+'/git/blobs',{'content':base64.b64encode(d).decode(),'encoding':'base64'})
            if st in (200,201): break
            if st in (403,429): sys.exit(f'stop {st} {json.dumps(r)[:200]}')
            print('retry',rel,st,flush=True); time.sleep(5*(a+1))
        else: sys.exit('failed '+rel)
        cache[rel]=r['sha']; json.dump(cache,open('blobs.json','w'))
    tree.append({'path':sz.PREFIX+rel,'mode':'100644','type':'blob','sha':cache[rel]})
t=sz.api('POST','/git/trees',{'base_tree':base,'tree':tree})
nc=sz.api('POST','/git/commits',{'message':'J0101 P068 step0: re-takes B082b (sail becomes sailed), B094f (ness part), B094j (ness arrow points) + MANIFEST','tree':t['sha'],'parents':[h]})
sz.api('PATCH',f'/git/refs/heads/{BR}',{'sha':nc['sha'],'force':False})
print(json.dumps({'commit':nc['sha'],'files':len(tree)}))
