"""Five-second control reviews, with pinned context and no full export dependency."""
import os, tempfile, time
from pathlib import Path
from timeline import Production, valid, seal, digest, key, codec, write, load
from engine import execute, log
import review_cut as cut
import media

def short(p,name,threads=6,plan=False):
    start=time.monotonic()
    if name not in p.rules:raise ValueError('Choose a control ID from inspect')
    folder=cut.check(p)
    names,ranges,_=cut.changes(p)
    first,last=p.lookup(name)[0]['review']
    n=last-first+1
    spans=[(max(a,first),min(b,last),i,t) for a,b,i,t in ranges if a<=last and b>=first]
    if len(spans)>1:raise ValueError('Multiple edits in this window. Use preview.')
    selection={}
    if spans:
        a,b,i,t=spans[0]
        clock=p.layers(i,p.controls(i))[t]
        selection[i,t]=set(clock[a-1-p.offset[i]:b-p.offset[i]])
    elif name in names:raise ValueError('Focus does not see the current edit')
    units=sorted({u for u,t in selection})
    poses=cut.review_poses(p,selection)
    token=key('quick',cut.FILM,name,first,last,p.revision(),codec(),
              digest(__file__),digest(cut.__file__),digest(media.__file__),[x.name for x in poses])
    target=p.out/'quick'/f'{name}-{first}-{last}-{token[:16]}.mp4'
    cached=cut.approved_output(target,token,poses)
    reused=bool(cached)
    if reused:
        work=dict(to_render=0,cache_hits=0,exposure_jobs=[],affected={},profile=[])
    else:
        work=execute(p,units,plan=plan,threads=threads,selection=selection)
    scope=dict(control=name,window=[first,last],source_intervals=[v[:2] for v in spans],
               renders=work['to_render'],hits=work['cache_hits'],exposures=work['exposure_jobs'],profile=work['profile'])
    if plan:return dict(**scope,affected=work['affected'],finished=reused)
    target.parent.mkdir(exist_ok=True,parents=True)
    if not reused:
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            tmp=Path(tmp)
            video=tmp/'picture.mp4'
            if spans and t=='strip':
                seq=tmp/'strip'
                seq.mkdir()
                for j,f in enumerate(range(a,b+1),1):
                    src=p.pose(i,p.controls(i),t,clock[f-1-p.offset[i]])
                    if not valid(src):raise ValueError('Invalid strip')
                    (seq/f'f{j:05}.png').symlink_to(src)
                media.overlay(folder/'Opening-R3.mp4',seq,a-first,b-first,n,video,seek=cut.stamp(first))
            elif spans:
                cut.draw(p,folder,(first,last,spans),video)
            else:
                mapped=p.units[p.at(first)[0]]['profile']=='map'
                colors=(['-vf','setparams=color_primaries=unknown:color_trc=unknown','-colorspace','bt709']
                        if mapped else media.encode.COLOR_TAGS)
                media.ff('-threads',2,'-ss',cut.stamp(first),'-i',folder/cut.REFERENCE,'-map','0:v:0','-an',
                         '-frames:v',n,'-threads',3,'-c:v','libx264','-preset','fast','-crf',14,
                         '-pix_fmt','yuv420p',*colors,*media.MUX,video)
            movie=tmp/'preview.mp4'
            media.merge(p,[video],[n],movie,p.root/p.data['mix'],first)
            if Production(p.root).revision()!=p.revision():raise ValueError('Source changed during preview')
            os.replace(movie,target)
            seal(target)
    label='reuse' if reused else 'edited' if spans else 'baseline'
    elapsed=round(time.monotonic()-start,3)
    actual=(min(2,threads) if spans and t=='picture' and p.units[i]['profile'].startswith('gen') else threads)
    log(p,stage='quick',control=name,mode=label,seconds=elapsed,renders=scope['renders'],
        threads=actual if scope['renders'] else None,profile=scope['profile'])
    result=dict(**scope,kind='Warm five-second review',mode=label,seconds=elapsed,
                file=target.relative_to(p.root).as_posix(),sha256=digest(target),revision=p.revision())
    if not reused:
        write(target.with_suffix('.json'),dict(result,token=token,pose_hashes={x.name:digest(x) for x in poses}))
    return result
