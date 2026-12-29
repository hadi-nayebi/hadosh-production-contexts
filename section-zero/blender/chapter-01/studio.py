#!/usr/bin/env python3
"""Chapter 1 command line. All edits operate on sources in the current project copy."""
import argparse, json, os, sys, time, fcntl, contextlib
from pathlib import Path
from timeline import Production, ROOT, load, write, digest, valid
from engine import assemble_scenes, execute, blender, scene_file, scene_id, ensure_scene, log

def show(v):
    print(json.dumps(v,ensure_ascii=False,indent=2))

def control_change(p,i,values,label,apply):
    old=p.controls(i)
    if set(values)-set(old):raise ValueError('Unknown controls')
    changed={k:v for k,v in values.items() if v!=old[k]}
    rules={v['key']:v for v in p.rules.values() if v['unit']==i}
    for k,v in changed.items():
        if k not in rules or not rules[k]['min']<=v<=rules[k]['max']:raise ValueError(f'Unsupported edit {k}={v}')
    new={**old,**changed}
    delta=p.change(i,old,new)
    data=dict(action=label,before=old,after=new,work=delta)
    if apply and changed:
        undo=p.out/'undo'/f'{time.time_ns()}.json'
        write(undo,data)
        write(p.root/p.units[i]['controls'],new)
        data['undo']=undo.name
        mark_stale(p)
    show(data)
def mark_stale(p):
    # Never leave a previous review movie looking current.
    master=p.root/'Chapter-1.blend'
    meta=master.with_suffix('.source.json')
    if master.exists() and meta.exists() and digest(master)==load(meta)['hash']:
        os.replace(master,master.with_name('Previous-revision.blend'))
        os.replace(meta,master.with_name('Previous-revision.source.json'))
    write(p.out/'changed.json',dict(rebuild='python3 studio.py build',reason='Control source changed'))
def undo(p):
    items=sorted((p.out/'undo').glob('*.json'))
    if not items:raise ValueError('No pending changes')
    f=items[-1]
    data=load(f)
    i=data['work']['unit']
    if p.controls(i)!=data['after']:raise ValueError('Source changed separately. Inspect undo receipt before restoring.')
    write(p.root/p.units[i]['controls'],data['before'])
    f.replace(f.with_suffix('.restored'))
    mark_stale(p)
    show(dict(restored=i,controls=data['before']))
def lookup(p,q,u=None):
    if u is not None and q.replace(':','').isdigit():
        n=p.frame(q)
        if not 1<=n<=p.units[u]['frames']:raise ValueError('Outside local clock')
        q=str(n+p.offset[u])
    if q.replace(':','').isdigit():
        n=p.frame(q)
        i,f=p.at(n)
        c=p.controls(i)
        cues=[v for v in p.cues if v['unit']==i and v['local']<=f]
        controls=[k for k,r in p.rules.items() if r['unit']==i and r['check'][0]<=f<=r['check'][1]]
        return dict(unit=i,joined=n,local=f,sample=(n-1)*p.spf,
                    cue=cues[-1] if cues else None,scene=p.units[i]['scene'],
                    poses={k:v[f-1] or None for k,v in p.layers(i,c).items()},
                    controls=[p.lookup(k)[0] for k in controls],review=p.window(n))
    return [r for r in p.lookup(q) if u is None or r['unit']==u]
def main():
    par=argparse.ArgumentParser(description=__doc__)
    par.add_argument('--project',type=Path,default=ROOT,help='project containing chapter.json')
    par.add_argument('--threads',type=int,default=6)
    a=par.add_subparsers(required=True,dest='action')
    sub=a.add_parser('inspect');sub.add_argument('query');sub.add_argument('--unit',type=int)
    sub=a.add_parser('edit');sub.add_argument('id');sub.add_argument('value',type=float);sub.add_argument('--apply',action='store_true')
    sub=a.add_parser('capture');sub.add_argument('unit',type=int);sub.add_argument('copy',type=Path);sub.add_argument('--apply',action='store_true')
    a.add_parser('restore')
    for action in ('plan','pictures','resume','scenes','preview'):
        sub=a.add_parser(action)
        sub.add_argument('--unit',type=int)
        if action=='preview':sub.add_argument('center')
        elif action!='scenes':sub.add_argument('--range',nargs=2,dest='span',metavar=('FIRST','LAST'))
    a.add_parser('build')
    a.add_parser('verify').add_argument('--reference',type=Path)
    a.add_parser('times')
    args=par.parse_args()
    p=Production(args.project)
    mode=args.action
    if mode=='inspect':return show(lookup(p,args.query,args.unit))
    if mode=='times':
        data=(p.out/'times.jsonl').read_text().splitlines()
        return show([json.loads(l) for l in data][-30:])
    start=time.monotonic()
    p.out.mkdir(exist_ok=True)
    with (p.out/'.studio.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if mode=='edit':
            r=p.rules[args.id]
            val=int(args.value) if isinstance(r['default'],int) and args.value.is_integer() else args.value
            return control_change(p,r['unit'],{r['key']:val},args.id,args.apply)
        if mode=='restore':return undo(p)
        if mode=='capture':
            temp=p.out/'capture.json'
            blender(p,'capture',args.unit,source=args.copy.resolve(),dest=str(temp))
            return control_change(p,args.unit,load(temp)['values'],'Blender custom properties',args.apply)
        unit=getattr(args,'unit',None)
        units=[unit] if unit else list(p.units)
        if mode=='scenes':
            if unit:
                ensure_scene(p,unit)
                if p.units[unit].get('base'):ensure_scene(p,unit,True)
            else:assemble_scenes(p)
            return
        if mode=='verify':
            for i,u in p.units.items():
                for b in ([False,True] if u.get('base') else [False]):
                    path=scene_file(p,i,b)
                    if digest(path)!=load(path.with_suffix('.source.json'))['hash']:raise ValueError('Modified scene')
                    blender(p,'check',i,source=path,signature=scene_id(p,i,b))
            info=load(p.root/'Chapter-1.source.json')
            if info['revision']!=p.revision():raise ValueError('Master is stale')
            if info.get('conform') and digest(p.root/info['conform'])!=info['conform_sha']:raise ValueError('Movie is stale')
            blender(p,'verify_master',revision=p.revision(),source=p.root/'Chapter-1.blend',conform=info['conform'],conform_sha=info['conform_sha'])
            if args.reference:
                from media import verify
                verify(p,args.reference.resolve())
            return
        window=None
        if getattr(args,'span',None):
            a,b=[p.frame(v) for v in args.span]
            if b<a or unit and b>p.units[unit]['frames']:raise ValueError('Invalid frame range')
            off=p.offset[unit] if unit else 0
            window=(off+a,off+b)
        if mode=='preview':
            if args.center in p.rules:
                rule=p.rules[args.center]
                center=p.offset[rule['unit']]+rule.get('focus',sum(rule['check'])//2)
            else:center=lookup(p,args.center,unit)['joined']
            units=list(p.units)
            window=p.window(center)
        if mode=='build':assemble_scenes(p)
        result=execute(p,units,window,mode=='plan',args.threads)
        if mode=='plan':return show(result)
        if mode in ('preview','build'):
            from media import publish_local,review
            if mode=='preview':path=review(p,window)
            else:
                path=publish_local(p)
                assemble_scenes(p,conform=True)
                (p.out/'changed.json').unlink(missing_ok=True)
            log(p,stage=mode,seconds=round(time.monotonic()-start,3),path=path.name,renders=result['to_render'])
if __name__=='__main__':
    if not __debug__:raise ValueError('Run with assertions enabled')
    main()
