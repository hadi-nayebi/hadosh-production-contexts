"""Scene and image cache operations. Work receipts survive an interrupted run."""
import subprocess, time, os, shutil, datetime, json
from pathlib import Path
from timeline import ROOT, Production, load, write, valid, seal, digest, key, runs, executable

def log(p, **event):
    dest=p.out/'times.jsonl'
    dest.parent.mkdir(parents=True,exist_ok=True)
    row={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),**event}
    with dest.open('a') as f:f.write(json.dumps(row,separators=(',',':'))+'\n')
    print(json.dumps(event,ensure_ascii=False),flush=True)
def blender(p,mode,unit=0,source=None,**params):
    temp=p.out/'jobs'
    temp.mkdir(exist_ok=True,parents=True)
    label=f'{mode}-{unit}-{time.time_ns()}'
    job=temp/(label+'.json')
    report=job.with_suffix('.log')
    write(job,dict(mode=mode,root=str(p.root),unit=unit,**params))
    cmd=['blender','--background','--factory-startup','--disable-autoexec','-t',str(params.get('threads',4))]
    if mode=='master':cmd+=['--app-template','Video_Editing']
    if source:cmd.append(str(source))
    cmd+=['--python-exit-code','1','-P',str(ROOT/'worker.py')]
    if mode=='check' and p.units[unit].get('scene_check'):
        test=p.units[unit]['scene_check']
        if test not in p.inventory(unit):raise ValueError('Unregistered scene check')
        cmd+=['-P',str(p.root/test)]
    cmd+=['--',str(job)]
    start=time.monotonic()
    with report.open('wb') as out:
        proc=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
    elapsed=round(time.monotonic()-start,3)
    event=dict(stage=mode,unit=unit,seconds=elapsed,status=proc.returncode,log=report.name)
    if mode=='render':
        # A killed process may leave many good sealed pictures. Do not
        # report the requested batch size as successfully generated work.
        tasks=params['tasks']
        frames=[frame for frame,path in tasks if valid(path)]
        event.update(requested=len(tasks),remaining=len(tasks)-len(frames),
                     count=len(frames),frames=runs(frames),layer=params['layer'],threads=params['threads'])
        if len(frames)!=len(tasks) and not event['status']:event['status']=1
    if mode=='scene':event.update(exposure=params.get('photo_job',False),base=params['base'])
    log(p,**event)
    if event['status']:
        note=''
        if mode=='render':
            note=(f"Verified {event['count']} of {event['requested']} poses in this batch. "
                  f"{event['remaining']} still needed. Rerun the same command to resume. ")
        raise RuntimeError(note+f"Check {report.name} (status {event['status']}). "+report.read_text(errors='replace')[-1600:])
    job.unlink()
    return elapsed

def scene_id(p,i,base=False):
    u=p.units[i]
    values=p.controls(i)
    if base:values={k:v for k,v in values.items() if k not in {r['key'] for r in p.rules.values() if r['unit']==i and set(r['influence'])=={'strip'}}}
    return key(p.link(i,values),base)

def scene_file(p,i,base=False):
    return p.root/p.units[i]['base' if base else 'scene']

def has_scene(path,signature):
    try:
        info=load(path.with_suffix('.source.json'))
        if info['hash']!=digest(path):
            raise RuntimeError(f'Unsourced scene change in {path.name}. Save it as a separate file, capture supported controls, then move that changed output aside.')
        return info['signature']==signature
    except FileNotFoundError:
        if path.exists():raise RuntimeError(f'Untracked {path.name}. Move it aside before rebuilding.')
        return False

def photo_file(p,i):
    name=p.units[i].get('exposure')
    return p.out/(name+'.png') if name else None

def commit_copy(source,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_suffix(dest.suffix+'.tmp')
    shutil.copyfile(source,tmp)
    os.replace(tmp,dest)

def ensure_scene(p,i,base=False):
    u=p.units[i]
    path=scene_file(p,i,base)
    token=scene_id(p,i,base)
    slot=p.cache/'scenes'/(token+'.blend')
    c=p.controls(i)
    photo_key=p.exposure_key(i,c)
    dest=photo_file(p,i)
    cached=p.cache/'photos'/(photo_key+'.png') if photo_key else None
    reuse=bool(cached and valid(cached))
    if has_scene(path,token):
        if not dest or (reuse and dest.is_file() and digest(dest)==digest(cached)):return path
        if reuse:
            commit_copy(cached,dest)
            return path
    if (not cached or reuse) and valid(slot):
        if cached:commit_copy(cached,dest)
        commit_copy(slot,path)
        log(p,stage='scene-restore',unit=i,seconds=0,base=base)
    else:
        if reuse:commit_copy(cached,dest)
        # In the same directory as the final scene so all relative paths survive commit.
        scratch=path.with_name('.generating-'+path.name)
        blender(p,'scene',i,base=base,path=str(scratch.relative_to(p.root)),signature=token,
                exposure=str(dest) if reuse else None,photo_job=bool(cached and not reuse))
        blender(p,'check',i,source=scratch,signature=token)
        if scene_id(Production(p.root),i,base)!=token:raise RuntimeError('Inputs changed during generation')
        if cached and not reuse:
            commit_copy(dest,cached)
            seal(cached)
        commit_copy(scratch,slot)
        seal(slot)
        os.replace(scratch,path)
    write(path.with_suffix('.source.json'),dict(signature=token,hash=digest(path),controls=c,inputs=p.inventory(i),
          exposure=photo_key,base=base,toolchain=p.data['toolchain'],blender_sha256=executable('blender')))
    return path

def assemble_scenes(p,conform=False):
    t=time.monotonic()
    for i,u in p.units.items():
        ensure_scene(p,i)
        if u.get('base'):ensure_scene(p,i,True)
    movie=p.out/'Chapter-1.mp4'
    master=p.root/'Chapter-1.blend'
    if not conform and movie.is_file() and valid(movie) and movie.with_suffix('.revision').exists():
        conform=load(movie.with_suffix('.revision')).get('source')==p.revision()
    args=dict(revision=p.revision(),conform=movie.relative_to(p.root).as_posix() if conform else None,
              conform_sha=digest(movie) if conform else None)
    mid=key(args,digest(ROOT/'editor.py'),[digest(scene_file(p,i)) for i in p.units])
    if not has_scene(master,mid):
        blender(p,'master',**args)
        try:
            blender(p,'verify_master',source=master,**args)
            if Production(p.root).revision()!=args['revision']:raise RuntimeError('Source changed during master generation')
            write(master.with_suffix('.source.json'),dict(signature=mid,hash=digest(master),**args))
        except Exception:
            if master.exists():os.replace(master,p.out/f'unverified-{time.time_ns()}.blend')
            raise
    log(p,stage='linked-master',seconds=round(time.monotonic()-t,3),revision=p.revision(),conformed=conform)

def pending(p,units,window=None,selection=None):
    groups={}
    total=0
    for i in units:
        selected=p.local(i,*window) if window else None
        for layer,f,path in p.tasks(i,p.controls(i),selected):
            if selection is not None and f not in selection.get((i,layer),()):continue
            total+=1
            if not valid(path):
                groups.setdefault((i,layer),[]).append((f,str(path)))
    return total,groups

def execute(p,units,window=None,plan=False,threads=6,selection=None):
    start=time.monotonic()
    if type(threads)!=int or threads<1 or threads>1024: raise ValueError('Invalid thread count')
    total,groups=pending(p,units,window,selection)
    if selection is not None and total!=sum(len(v) for v in selection.values()):
        raise ValueError('Requested pose outside the current schedule')
    n=sum(len(items) for items in groups.values())
    exposure=[]
    for i in units:
        if window and not p.local(i,*window):continue
        if not any(pair[0]==i for pair in groups):continue
        ex=p.exposure_key(i,p.controls(i))
        if ex and not valid(p.cache/'photos'/(ex+'.png')):exposure.append(p.units[i]['exposure'])
    # Record the actual work BEFORE any scene is regenerated. Never use the
    # cost of re-encoding ready poses to predict a new scene or photograph.
    profile=[]
    for (i,layer),tasks in groups.items():
        base=bool(layer=='picture' and p.units[i].get('base'))
        token=scene_id(p,i,base)
        actual=min(2,threads) if layer=='picture' and p.units[i]['profile'].startswith('gen') else threads
        cached=p.units[i].get('exposure') not in exposure
        if cached and has_scene(scene_file(p,i,base),token):state='ready'
        elif cached and valid(p.cache/'scenes'/(token+'.blend')):state='relink'
        else:state='generate'
        profile.append([i,layer,len(tasks),actual,state,not cached])
    profile.sort()
    result=dict(requested=total,cache_hits=total-n,to_render=n,exposure_jobs=exposure,profile=profile,
                affected={f'{i}/{layer}':runs(f for f,path in tasks) for (i,layer),tasks in groups.items()})
    if plan:return result
    log(p,stage='render-plan',seconds=round(time.monotonic()-start,3),**result)
    for (i,layer),tasks in groups.items():
        base=bool(layer=='picture' and p.units[i].get('base'))
        scene=ensure_scene(p,i,base)
        for j in range(0,len(tasks),256):
            block=tasks[j:j+256]
            if scene_id(Production(p.root),i,base)!=scene_id(p,i,base):raise RuntimeError('Source changed mid-render')
            # The inherited GEN preset limits full opening pictures to two threads.
            actual=min(2,threads) if layer=='picture' and p.units[i]['profile'].startswith('gen') else threads
            blender(p,'render',i,source=scene,signature=scene_id(p,i,base),tasks=block,layer=layer,threads=actual)
            if scene_id(Production(p.root),i,base)!=scene_id(p,i,base):raise RuntimeError('Source changed mid-render')
    log(p,stage='pictures',seconds=round(time.monotonic()-start,3),rendered=n,hits=total-n)
    return result
