#!/usr/bin/env python3
"""Chapter 1 command line. All edits operate on sources in the current project copy."""
import io, math, struct, argparse, json, os, sys, time, fcntl, contextlib
from pathlib import Path
from timeline import Production, ROOT, load, write, digest, valid, seal
from engine import assemble_scenes, execute, blender, scene_file, scene_id, ensure_scene, log

def show(v):
    print(json.dumps(v,ensure_ascii=False,indent=2))

def control_change(p,i,values,label,apply):
    old=p.controls(i)
    if set(values)-set(old):raise ValueError('Unknown controls')
    if any(type(v) not in (int,float) or not math.isfinite(v) for v in values.values()):
        raise ValueError('Each captured control must be a finite number')
    changed={k:v for k,v in values.items() if v!=old[k]}
    rules={v['key']:v for v in p.rules.values() if v['unit']==i}
    for k,v in changed.items():
        if k not in rules or not rules[k]['min']<=v<=rules[k]['max']:raise ValueError(f'Unsupported edit {k}={v}')
        # Blender stores the editable animation values at single precision.
        # Reject a decimal-only change before spending time on scene generation.
        if k=='sign_lift' and rules[k]['object']=='B007 | On the back bench':
            anim=load(p.root/'unit1-build/spec/anim.json')
            ch,=[a for a in anim['channels'] if a['owner']==rules[k]['object'] and a['path']=='location' and a['index']==2]
            handles=(ch['keys'][0]['hr'][1],ch['keys'][1]['hl'][1])
            if all(struct.pack('!f',h+v)==struct.pack('!f',h+old[k]) for h in handles):
                raise ValueError('Sign handles have the same value at Blender precision')
        if struct.pack('!f',v)==struct.pack('!f',old[k]):
            raise ValueError(f'{k} has the same value at Blender precision')
    new={**old,**changed}
    delta=p.change(i,old,new)
    data=dict(action=label,before=old,after=new,work=delta)
    if apply and changed:
        undo=p.out/'undo'/f'{time.time_ns()}.json'
        write(undo,{**data,'original_text':(p.root/p.units[i]['controls']).read_bytes().decode('utf-8')})
        write(p.root/p.units[i]['controls'],new)
        data['undo']=undo.name
        mark_stale(p)
        data['cached']=cached_scenes(Production(p.root),i)
    show(data)

def cached_scenes(q,i):
    """Keep reusable Blender scenes consistent with an applied edit or undo."""
    relinked=[]
    for base in ([False,True] if q.units[i].get('base') else [False]):
        token=scene_id(q,i,base)
        photo=q.exposure_key(i,q.controls(i))
        if not valid(q.cache/'scenes'/(token+'.blend')):continue
        if photo and not valid(q.cache/'photos'/(photo+'.png')):continue
        with contextlib.redirect_stdout(io.StringIO()):
            try:restored=ensure_scene(q,i,base)
            except RuntimeError:continue
        relinked.append(restored.name)
    return relinked

def mark_stale(p):
    # Never leave a previous review movie looking current.
    master=p.root/'Chapter-1.blend'
    meta=master.with_suffix('.source.json')
    if master.exists() and meta.exists() and digest(master)==load(meta)['hash']:
        old=master.with_name(f'Previous-{time.time_ns()}.blend')
        os.replace(master,old)
        os.replace(meta,old.with_suffix('.source.json'))
    movie=p.out/'Chapter-1.mp4'
    if movie.is_file() and valid(movie):
        old=p.out/f'Previous-{time.time_ns()}.mp4'
        for x,y in [(movie,old),(movie.with_suffix('.revision'),old.with_suffix('.revision')),
                    (Path(str(movie)+'.receipt'),Path(str(old)+'.receipt'))]:
            if x.exists():os.replace(x,y)
        seal(old)
    review=p.out/'Joined-review.mp4'
    if review.is_file() and valid(review) and review.with_suffix('.json').is_file():
        old=p.out/'previous-reviews'/f'{time.time_ns()}.mp4'
        old.parent.mkdir(exist_ok=True)
        os.replace(review,old)
        os.replace(review.with_suffix('.json'),old.with_suffix('.json'))
        Path(str(review)+'.receipt').unlink(missing_ok=True)
        seal(old)
    write(p.out/'changed.json',dict(rebuild='python3 studio.py build',reason='Control source changed'))
def recover_movie(q, expected):
    """Restore a matching sealed conform. Leave unrelated or untracked files alone."""
    movie = q.out / 'Chapter-1.mp4'
    revision = movie.with_suffix('.revision')
    if any(f.exists() for f in (movie, revision, Path(str(movie) + '.receipt'))):
        return False
    for old in sorted(q.out.glob('Previous-*.mp4'), reverse=True):
        meta = old.with_suffix('.revision')
        if not meta.is_file() or not valid(old) or digest(old) != expected:
            continue
        if load(meta).get('source') != q.revision():
            continue
        os.replace(old, movie)
        os.replace(meta, revision)
        seal(movie)
        Path(str(old) + '.receipt').unlink(missing_ok=True)
        return True
    return False


def undo(p):
    items=sorted((p.out/'undo').glob('*.json'))
    if not items:raise ValueError('No pending changes')
    f=items[-1]
    data=load(f)
    i=data['work']['unit']
    if p.controls(i)!=data['after']:raise ValueError('Source changed separately. Inspect undo receipt before restoring.')
    target=p.root/p.units[i]['controls']
    if 'original_text' in data:
        if json.loads(data['original_text'])!=data['before']:raise ValueError('Invalid undo input')
        tmp=target.with_name('.restore-'+target.name)
        tmp.write_bytes(data['original_text'].encode('utf-8'))
        os.replace(tmp,target)
    else:write(target,data['before'])
    f.replace(f.with_suffix('.restored'))
    mark_stale(p)
    # Restore generated scenes only from sealed cache entries. A hand-edited file
    # must survive intact. Never launch a long rebuild as an undo side effect.
    from timeline import key
    from engine import has_scene
    q=Production(p.root)
    relinked=cached_scenes(q,i)
    master=q.root/'Chapter-1.blend'
    if not master.exists() and not master.with_suffix('.source.json').exists():
        for receipt in sorted(q.root.glob('Previous-*.source.json'),reverse=True):
            info=load(receipt)
            if info.get('revision')!=q.revision():continue
            original=receipt.with_suffix('').with_suffix('.blend')
            if not original.exists() or digest(original)!=info['hash']:continue
            try:
                if not all(has_scene(scene_file(q,j,b),scene_id(q,j,b))
                     for j,u in q.units.items() for b in ([False,True] if u.get('base') else [False])):continue
            except RuntimeError:continue
            conform=info.get('conform')
            if conform not in (None,'out/Chapter-1.mp4'):continue
            args=dict(revision=q.revision(),conform=conform,conform_sha=info.get('conform_sha'))
            signature=key(args,digest(ROOT/'editor.py'),[digest(scene_file(q,j)) for j in q.units])
            if info['signature']!=signature:continue
            if conform:
                if not recover_movie(q, args['conform_sha']):continue
                relinked.append(conform)
            os.replace(original,master)
            os.replace(receipt,master.with_suffix('.source.json'))
            relinked.append(master.name)
            break
    show(dict(restored=i,controls=data['before'],cached=relinked,
              next_step='python3 studio.py scenes' if master.name not in relinked else 'python3 studio.py verify'))
def control_info(p,record):
    if 'impact' not in record:return record
    unit=record['unit']
    source=p.units[unit]
    paths=[source['scene']]
    affected=record['impact']['layers']
    if 'picture' in affected and 'base' in source:paths.append(source['base'])
    if record['impact']['exposure']:
        paths.append((p.out/(source['exposure']+'.png')).relative_to(p.root).as_posix())
    return dict(record,dependencies=paths)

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
                    controls=[control_info(p,p.lookup(k)[0]) for k in controls],review=p.window(n))
    hits=[control_info(p,r) for r in p.lookup(q) if u is None or r['unit']==u]
    if hits:return hits
    from locate import dialogue, owners
    return dialogue(p,q,u) or owners(p,q,u)
def main():
    par=argparse.ArgumentParser(description=__doc__)
    par.add_argument('--project',type=Path,default=ROOT,help='project containing chapter.json')
    par.add_argument('--threads',type=int,default=6)
    a=par.add_subparsers(required=True,dest='action')
    sub=a.add_parser('inspect');sub.add_argument('query');sub.add_argument('--unit',type=int)
    sub=a.add_parser('edit');sub.add_argument('id');sub.add_argument('value',type=float);sub.add_argument('--apply',action='store_true')
    sub=a.add_parser('capture');sub.add_argument('unit',type=int);sub.add_argument('copy',type=Path);sub.add_argument('--apply',action='store_true')
    a.add_parser('restore')
    sub=a.add_parser('listen',help='Exact inclusive WAV from the continuous mix')
    sub.add_argument('first');sub.add_argument('last');sub.add_argument('--unit',type=int)
    sub=a.add_parser('quick',help='Fast five-second review with the pinned unchanged context')
    sub.add_argument('id')
    sub.add_argument('--plan',action='store_true')
    for action in ('plan','pictures','resume','scenes','preview'):
        sub=a.add_parser(action)
        sub.add_argument('--unit',type=int)
        if action=='preview':sub.add_argument('center')
        elif action!='scenes':sub.add_argument('--range',nargs=2,dest='span',metavar=('FIRST','LAST'))
    a.add_parser('build')
    sub=a.add_parser('review-cut',help='Generate a separate verified joined review against the approved cache')
    sub.add_argument('--plan',action='store_true')
    a.add_parser('verify').add_argument('--reference',type=Path)
    a.add_parser('estimate',help='Measured control timings and pending work').add_argument('id')
    a.add_parser('times')
    args=par.parse_args()
    p=Production(args.project)
    if p.root!=ROOT and (p.root/'studio.py').is_file():
        raise ValueError('Run the target chapter’s own studio.py. --project is for a shared-engine fixture.')
    if p.root!=ROOT and any(not unit.get('operations') or not any(
            rule.get('shared') and rule['pattern']==unit['operations']+'.py' for rule in p.assets)
            for unit in p.units.values()):
        raise ValueError('External projects must register their shared scene module')
    mode=args.action
    if getattr(args,'unit',None) is not None and args.unit not in p.units:par.error('Unknown unit')
    if mode=='inspect':return show(lookup(p,args.query,args.unit))
    if mode=='estimate':
        from latency import estimate
        return show(estimate(p,args.id,args.threads))
    if mode=='times':
        from latency import report
        return show(report(p))
    start=time.monotonic()
    p.out.mkdir(exist_ok=True)
    with (p.out/'.studio.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if mode=='edit':
            r=p.rules[args.id]
            val=int(args.value) if isinstance(r['default'],int) and args.value.is_integer() else args.value
            return control_change(p,r['unit'],{r['key']:val},args.id,args.apply)
        if mode=='restore':return undo(p)
        if mode=='listen':
            from audition import listen
            return show(listen(p,args.first,args.last,args.unit))
        if mode=='quick':
            from quick import short
            return show(short(p,args.id,args.threads,args.plan))
        if mode=='review-cut':
            from review_cut import run
            return show(run(p,args.threads,args.plan))
        if mode=='capture':
            temp=p.out/'capture.json'
            artist=args.copy.resolve()
            before=digest(artist)
            revision=scene_id(p,args.unit)
            blender(p,'check',args.unit,source=artist,signature=revision)
            blender(p,'capture',args.unit,source=artist,dest=str(temp))
            if digest(artist)!=before or scene_id(Production(p.root),args.unit)!=revision:
                raise ValueError('Artist file or source changed during capture')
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
            if info['hash']!=digest(p.root/'Chapter-1.blend'):raise ValueError('Untracked master edit')
            if info['revision']!=p.revision():raise ValueError('Master is stale')
            if info.get('conform') and digest(p.root/info['conform'])!=info['conform_sha']:raise ValueError('Movie is stale')
            blender(p,'verify_master',revision=p.revision(),source=p.root/'Chapter-1.blend',conform=info['conform'],conform_sha=info['conform_sha'])
            if args.reference:
                if not info['conform']:raise ValueError('Build a current movie before comparing it with R5')
                from media import verify
                verify(p,args.reference.resolve())
            log(p,stage='verify',seconds=round(time.monotonic()-start,3),reference=bool(args.reference))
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
                if unit is not None and rule['unit']!=unit:raise ValueError('Control belongs to a different unit')
                center=p.offset[rule['unit']]+rule.get('focus',sum(rule['check'])//2)
            else:
                data=lookup(p,args.center,unit)
                if isinstance(data,dict):
                    center=data['joined']
                else:
                    positions=[]
                    for match in data:
                        if 'id' in match and args.center.casefold()!=match['cue'].casefold():
                            positions.append(p.offset[match['unit']]+match.get('focus',sum(match['check'])//2))
                        elif 'id' not in match and 'joined' in match:positions.append(match['joined'])
                    if len(set(positions))!=1:raise ValueError('Use inspect, then choose one control or a numbered frame')
                    center=positions[0]
            units=list(p.units)
            window=p.window(center)
        if mode=='build':assemble_scenes(p)
        result=execute(p,units,window,mode=='plan',args.threads)
        if mode=='plan':return show(result)
        if mode in ('preview','build'):
            from media import publish_local,review
            work=[]
            if mode=='preview':path=review(p,window,work)
            else:
                path=publish_local(p,work)
                assemble_scenes(p,conform=True)
                (p.out/'changed.json').unlink(missing_ok=True)
            log(p,stage=mode,seconds=round(time.monotonic()-start,3),path=path.name,
                renders=result['to_render'],window=str(window),media_work=work,
                threads=tuple(sorted({min(2,args.threads) if k.endswith('/picture') and p.units[int(k.split('/')[0])]['profile'].startswith('gen')
                       else args.threads for k in result['affected']})) if result['to_render'] else None,
                layers=sorted(result['affected']),exposures=result['exposure_jobs'])
if __name__=='__main__':
    if not __debug__:raise ValueError('Run with assertions enabled')
    main()
