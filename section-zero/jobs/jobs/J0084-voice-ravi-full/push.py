import importlib.util,pathlib,json,sys,os
sp=importlib.util.spec_from_file_location('sz',str(pathlib.Path.home()/'workspace/section-zero/polish/pipeline/wt/tools/sz_job.py'))
sz=importlib.util.module_from_spec(sp); sys.argv=['x']; sp.loader.exec_module(sz)
BR='muse/sz-voice-ravi-full'; DIR='system/scenes/assets/audio/voice/placeholder-ravi/'
sz.branch(BR)
files=[(DIR+f.name,f.read_bytes()) for f in sorted(pathlib.Path('wav').glob('*.wav'))]
files.append((DIR+'MANIFEST.json',pathlib.Path('MANIFEST.json').read_bytes()))
h=sz.head(BR); cur=sz.tree_of(h)
files=[(r,d) for r,d in files if cur.get(r)!=sz.bsha(d)]
print('uploading',len(files),flush=True)
sha=sz.make_commit(BR,h,files,[],sys.argv[1] if len(sys.argv)>1 else 'J0084 P064 Ravi TTS takes, whole video')
print(json.dumps({'commit':sha,'n':len(files)}))
