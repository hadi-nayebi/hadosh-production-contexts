"""Exercise production edits against independent clean builds. Use a disposable output folder."""
import sys,bpy,time,hashlib,tempfile,json,os,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import edits,project,build,camera,studio
import numpy as np
args=sys.argv[sys.argv.index('--')+1:]
OUT=Path(args[0]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
baseline=ROOT/'Chapter-2.blend'
base=edits.read('chapter.json')
source=edits.picture_source()
proof=OUT/'tests.json'
evidence=dict(scene=edits.sha(baseline),source=source,checks={})
def save():
    edits.atomic(proof,json.dumps(evidence,indent=1).encode())
def load(path=baseline):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert len(bpy.data.cameras)==len(bpy.data.scenes)==1
    assert s.sequence_editor.sequences[0].sound.filepath.startswith('//')
    assert s['audio_pcm_sha256']==edits.read('sound/mix.json')['pcm_sha256']
    return s

def witness(s):
    data={}
    for n in ['One common origin','ATLAS • Surface dots','Opal | boat','Origin light 0','arrow/home.cave/head','Crowns • wave 02']:
        m=s.objects[n].data
        raw=np.empty(len(m.vertices)*3,np.float32)
        m.vertices.foreach_get('co',raw)
        data[n]=hashlib.sha256(raw).hexdigest()
    return data

rail=edits.read('camera/tests.json')['easing']
trials={
    'caption':({'caption':dict(start=4182,end=4196,offset_px=[0,24])}, [4081,4181,*range(4182,4197),4197,4311,4550,5155],4189),
    'profile':({'profile':dict(width=1.25)},[1,490,1770,2808,2809,4580,5154,5155,5940,6810,7440,8314,8315,8640,9182,9467,9540,9900,9970,10240,10467,10733,11532],8640),
    'copy':({'copy_scale':1.10},[4381,4458,4459,4460,4512,4580,4644,4699,4700,4701,5155],4580),
    'easing':({'rail':rail['changes']},[757,758,759,760,761,762,2808],759),
    'atlas':({'retract':.29},[8315,8543,8544,8585,8621,8710,8785,8786,9000],8621),
    'grid':({'grid_width':1.35},[1,490,1550,2708,2808,2809,4189,5154,5155,8315,10000,11532],2809),
    'markers':({'markers':False},[2808,2809,5154,5155,8314,8315],None),
    'hold':({'hold':[8311,8318]},[8310,*range(8311,8320)],8315),
}
engine=project.compile_engine()
def run(case,more,frames,example):
    print('TRIAL',case,flush=True)
    cfg={**base,**more}
    ranges=edits.plan(cfg,{'location.0':rail['forecast']})
    row={'settings':more,'forecast':ranges,'inspected':frames,'times':{}}
    evidence['checks'][case]=row
    samples=row['times'];changed=[];last=time.monotonic()
    def timer(k):
        nonlocal last
        now=time.monotonic()
        samples[k]=round(now-last,4);last=now
    def img(r,f):
        return hashlib.sha256(r.raster(f)).hexdigest()
    s=load()
    r=project.Projector(s,engine)
    original=witness(s)
    cold={f:cache.obtain(base,{},f,r.raster) for f in frames}
    timer('restore_and_cold')
    del r
    bounds=edits.update(s,cfg)
    if case=='easing':
        assert camera.capture(s.camera)==cfg['rail']
        assert bounds['location.0']==rail['forecast']
    if case=='profile':
        new=witness(s)
        assert {n for n in original if original[n]!=new[n]}=={'arrow/home.cave/head','Crowns • wave 02'}
        row['unchanged_points_and_origins']=[n for n in new if original[n]==new[n]]
    timer('apply')
    r=project.Projector(s,engine)
    before=cache.renders
    inc={f:cache.obtain(cfg,ranges,f,r.raster) for f in frames}
    row['rendered']=cache.renders-before
    timer('incremental')
    # Test guards directly as well as through the cache.
    for f in reversed(frames):
        if inc[f]['rgb']!=cold[f]['rgb']:changed.append(f)
        if inc[f]['key']==cold[f]['key']:assert inc[f]['rgb']==img(r,edits.exposure(cfg,f)),('escaped',case,f)
    timer('guards')
    row['changed']=sorted(changed)
    if example:
        assert example in changed, (case,example,changed)
        for variant,rec in [('base',cold[example]),('trial',inc[example])]:
            shutil.copyfile(cache.root/(rec['key']+'.png'),OUT/f'{case}-{example}-{variant}.png')
    if case=='caption':assert sorted(changed)==list(range(4182,4197))
    if case=='markers':assert not changed
    if case=='hold':assert len({inc[f]['rgb'] for f in range(8311,8319)})==1
    if case=='profile':
        assert {490,5940,8314,8640,9467,9900,10467,11532}.issubset(changed) and 1 not in changed
    warm=cache.renders
    assert inc=={f:cache.obtain(cfg,ranges,f,r.raster) for f in frames}
    assert cache.renders==warm
    timer('warm')
    del r,s
    temp=cache.root/'Fresh.blend'
    build.build(cfg,temp)
    s=load(temp)
    temp.unlink()
    r=project.Projector(s,engine)
    timer('fresh_build_and_reload')
    for f in frames:
        got=img(r,edits.exposure(cfg,f))
        if got!=inc[f]['rgb']:
            (OUT/f'{case}-{f}-conflict.png').write_bytes(project.png(r.raster(edits.exposure(cfg,f))))
            raise ValueError(('clean mismatch',case,f,got,inc[f]['rgb']))
    timer('fresh_images')
    del r,s
    timer('advance')
    restored={f:cache.obtain(base,{},f,None) for f in frames}
    assert restored==cold and cache.renders==warm
    timer('rollback_cache')
    s=load()
    r=project.Projector(s,engine)
    assert witness(s)==original
    for f in sorted(set([frames[0],example or frames[1],frames[-1]])):
        assert img(r,f)==cold[f]['rgb']
    timer('rollback_reload_and_redraw')
    row['clean_matches_incremental']=row['undo_matches_baseline']=True
    row['warm_and_rollback_renders']=cache.renders-warm
    row['rgb']={f:[cold[f]['rgb'],inc[f]['rgb']] for f in frames}
    save()
    print('PASS',case,len(changed),row['rendered'],samples,flush=True)

def fault_injection():
    # Three known-good samples. Interrupt writing a new fourth one, corrupt
    # a single byte in the second, then request all four pictures again.
    r=project.Projector(load(),engine)
    ids=[4181,4182,4183,4197]
    first={f:cache.obtain(base,{},f,r.raster) for f in ids}
    victim=cache.root/(first[4182]['key']+'.png')
    tmp=cache.root/(cache.key(base,{},4125)+'.png')
    try:cache.obtain(base,{},4125,r.raster,fault=True)
    except InterruptedError:pass
    else:raise AssertionError('fault did not fire')
    assert not tmp.exists()
    src=victim.read_bytes()
    victim.write_bytes(src[:-1]+bytes([src[-1]^1]))
    start=cache.renders
    for f in ids:assert cache.obtain(base,{},f,r.raster)==first[f]
    assert cache.renders==start+1 and victim.read_bytes()==src
    cache.obtain(base,{},4125,r.raster)
    assert cache.renders==start+2 and tmp.exists()
    return {'interrupted_not_published':True,'same_size_corruption_repaired':True,'fresh_requests':5,'repairs':2}

with tempfile.TemporaryDirectory(dir=OUT)as directory:
    cache=edits.Cache(directory,source)
    for test,options in trials.items():
        if len(args)==1 or test in args[1:]:
            try:run(test,*options)
            except Exception as exc:
                evidence['checks'][test]['error']=str(exc)
                save()
                import traceback;traceback.print_exc()
    evidence['recovery']=fault_injection()
    save()
    assert not any('error'in d for d in evidence['checks'].values())
