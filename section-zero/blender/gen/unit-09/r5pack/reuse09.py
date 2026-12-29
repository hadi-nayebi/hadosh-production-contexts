"""Prove equality outside one label edit before retaining unchanged R5 reels.

usage: python3 -B reuse09.py OLD_PROJECT OLD_CACHE NEW_CACHE NEW_EVIDENCE
Both trees must have been built from the corresponding R5 specifications.
Render frames 541..675 in NEW_CACHE first. No old interval is overwritten.
"""
import os,sys,json,hashlib,subprocess as sp,shutil,tempfile,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
SCENE='filmwork/unit9-final/Picture-09-GEN.blend'
MAP='filmwork/unit9-build/spec/map.json'
KEY='Azerbaijani'
N=2394
REEL=135
START=541
END=675

def need(ok,msg):
    if not ok: raise ValueError(str(msg))

def load(f):
    return json.loads(f.read_text())

def write(f,v):
    f.write_text(json.dumps(v,indent=1,ensure_ascii=False,sort_keys=True)+'\n')

def sha(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def sig(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def probe(out):
    import bpy
    s=bpy.context.scene
    need(bpy.app.version[:3]==(4,3,2) and s.frame_end==N and s.camera,'Wrong scene')
    files=json.loads(s['build'])
    need(files.pop(MAP.split('/',1)[-1])==sha(Path(bpy.data.filepath).parents[1]/MAP.split('/',1)[-1]),'Wrong saved map')
    # The sole modified record is an opacity window. Everything else in the
    # build, geometry, animation and maps must be the same in both scenes.
    shapes={}
    for mesh in bpy.data.meshes:
        shapes[mesh.name]=sig([list(v.co) for v in mesh.vertices])
    geometry=sig(shapes)
    objects=sig([(o.name,o.parent.name if o.parent else None,o.type,o.data.name if o.data else None,
                  o.data.body if o.type=='FONT' else None,
                  o.animation_data.action.name if o.animation_data and o.animation_data.action else None)
                 for o in sorted(s.objects,key=lambda i:i.name)])
    controls={}
    for act in bpy.data.actions:
        controls[act.name]=sig([(f.data_path,f.array_index,[(tuple(p.co),tuple(p.handle_left),tuple(p.handle_right),p.interpolation)
                                   for p in f.keyframe_points]) for f in act.fcurves])
    tags={};owners={}
    for kind in ['Text','Shade']:
        ob=s.objects[kind+' | Language | '+KEY]
        action=ob.animation_data.action
        owners[kind]=action.name
        # Test the entire interpolation, including visibility at the ends.
        tags[kind]=[(f.data_path,f.array_index,[f.evaluate(i) for i in range(1,N+1)]) for f in action.fcurves]
        controls.pop(action.name)
    write(out,dict(build=sig(files),clock=sig(s['staging_clock']),geometry=geometry,
                   objects=objects,controls=controls,owners=owners,tags=tags))

def compare(a,b):
    old,new=load(a),load(b)
    A=old.pop('tags');B=new.pop('tags')
    need(old==new,'More than the selected label changed. Re-render the full shot.')
    changed=set()
    for k in A:
        for (p,i,u),(q,j,v) in zip(A[k],B[k],strict=True):
            need((p,i)==(q,j),'Changed curve target')
            if u==v:continue
            need((p=='color' and i==3) or p in ('hide_render','hide_viewport'),(p,i))
            changed.update(f for f,(x,y) in enumerate(zip(u,v,strict=True),1) if x!=y)
    need(changed and min(changed)>=START and max(changed)<=END,'Edit escaped the selected interval')
    return dict(only_actions=old['owners'],other_actions=len(old['controls']),stable=sig(old),
                changed_frames=sorted(changed),geometry=old['geometry'],clock=old['clock'])

def boundary(root,stage,tag,frames,env):
    from verify import rgb_digest
    path=stage/tag
    sp.run([sys.executable,'-B','run.py','render',path,*map(str,frames)],cwd=root,env=env,check=True)
    return {str(f):rgb_digest(path/f'{f:05d}.png') for f in frames}

def run(before,source,target,evidence):
    import render_stamp09 as stamp
    before,source,target,evidence=map(Path.resolve,(before,source,target,evidence))
    need(source!=target and before!=HERE,'Separate sources required')
    a=load(before/MAP);b=load(HERE/MAP)
    wa=a['name_windows'].pop(KEY);wb=b['name_windows'].pop(KEY)
    need(a==b and wa==[21.78,22.66,25.72,26.3] and wb==[21.78,22.66,25.11,25.76],'Check intended timings')
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',THREADS=os.environ.get('THREADS','2'))
    meta={}
    for name,root,cache in [('old',before,source),('new',HERE,target)]:
        record=load(cache/'render-inputs.json')
        need(record['inputs']==stamp.sources(root) and record['settings']==dict(GLOW=1,SIZE=100,SAMPLES=4),'Unmatched rendering')
        meta[name]=record
    x=meta['old']['inputs']['files'];y=meta['new']['inputs']['files']
    need(x.keys()==y.keys() and {k for k in x if x[k]!=y[k]}=={SCENE,MAP} and
         meta['old']['inputs']['shared']==meta['new']['inputs']['shared'],'Source, assets or audio differ')
    frames=sorted(set([f for f in range(1,N+1,REEL)]+[min(f+REEL-1,N) for f in range(1,N+1,REEL)]))
    evidence.mkdir(exist_ok=True,parents=True)
    pin=sig(meta)
    check=evidence/'equivalence.json'
    if not check.exists():
        for name,root in [('old',before),('new',HERE)]:
            sp.run([os.getenv('BLENDER','blender'),'-t',env['THREADS'],'-b','--factory-startup','--disable-autoexec',
                    root/SCENE,'--python-exit-code','1','-P',Path(__file__).resolve(),'--','--probe',evidence/(name+'.json')],check=True,env=env)
        info=compare(evidence/'old.json',evidence/'new.json')
        print('Changed frames',info['changed_frames'],flush=True)
        for name,root in [('old',before),('new',HERE)]:
            dst=evidence/(name+'-rgb.json')
            observed=boundary(root,evidence,name+'-frames',frames,env)
            write(dst,observed)
        rgb=load(evidence/'new-rgb.json')
        need(rgb==load(evidence/'old-rgb.json') and len(rgb)==len(frames),'Different boundary renders')
        write(check,dict(pin=pin,probe=info,settings=meta['new']['settings'],boundary_rgb_sha256=rgb))
    cert=load(check)
    need(cert['pin']==pin and cert['probe']==compare(evidence/'old.json',evidence/'new.json') and
         cert['boundary_rgb_sha256']==load(evidence/'new-rgb.json')==load(evidence/'old-rgb.json') and
         set(map(int,cert['boundary_rgb_sha256']))==set(frames),'Check retained evidence')
    print('Verified identical unaffected curves and all boundary pictures',flush=True)
    imported=[]
    for f in range(1,N+1,REEL):
        old=source/f'{f:05d}.mp4';new=target/old.name
        last=min(f+REEL-1,N)
        stamp.interval(old,f,last)
        if f==START:
            stamp.interval(new,f,last)
            need(sha(new)!=sha(old),'Missing corrected interval')
            continue
        if not new.exists():
            tmp=target/('verified-'+new.name)
            shutil.copyfile(old,tmp)
            stamp.publish(tmp,new,f,last)
        stamp.interval(new,f,last)
        need(sha(old)==sha(new),'Reused picture stream changed')
        imported.append(load(old.with_suffix('.interval.json')))
    write(evidence/'provenance.json',dict(before=meta['old'],after=meta['new'],proof=cert,unchanged=imported,
          regenerated=[START,END],new_interval=load(target/f'{START:05d}.interval.json')))
    print('Proved and copied',len(imported),'identical intervals. Rendered',START,END,flush=True)

if __name__=='__main__':
    if '--probe' in sys.argv:probe(Path(sys.argv[-1]))
    else:
        p=argparse.ArgumentParser(description=__doc__)
        for f in ('before','source','target','evidence'):p.add_argument(f,type=Path)
        run(**vars(p.parse_args()))
