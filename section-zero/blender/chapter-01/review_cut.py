"""Selective review against the exact archived Chapter 1. Separate from cold build.

Only controls with declared ranges can run here. The original source tree must
otherwise be intact. No archived frame is ever marked as a new Blender render.
"""
import json, os, tempfile, time
from pathlib import Path
from timeline import Production, ROOT, key, digest, runs, valid, write, seal, load, codec
from engine import execute, commit_copy, log
import media
from media import ff, command, MUX

REFERENCE = 'Chapter-1-Points.mp4'
SOURCE='ac8bca97113c836ca96cba66672d2c95458fa6556efec11f618ff6f2e46b7349'
FILM='24fc186a28084ba568cb2aec021fb4f6c21f60b1d6b0804b0ffa70ec1e5e24a9'
BASE='ac8314477466f575afe737139f28b81f0b912b9948be8bca28251f3777f08ea0'
FRAMES='4aeab01c7888d862a3ad0778ebff1c960b165410ffd1389ec4edd53db3b7df6f'
DURATION=10150
LOCKED={4:dict(lift_clearance=0.30,lift_height=1.30,register_slot=0.974,
               camera_pitch=18.,exit_start=1842,exit_end=1861,shutter=697)}

def check(p):
    if key(p.data,p.rules,p.cues,[p.inventory(i) for i in p.units],
           p.hash(p.data['mix']),p.hash(p.data['aac'])) != SOURCE:
        raise ValueError('Ordinary sources or audio changed. Use the source build for this revision.')
    if any('version '+p.data['toolchain']['ffmpeg'] not in v['version'] for v in codec().values()):
        raise ValueError('Unverified FFmpeg version')
    folder=p.root/'review-inputs'
    for f,expected in [(REFERENCE,FILM),('Opening-R3.mp4',BASE),('picture.framehash',FRAMES)]:
        path=folder/f
        if not path.is_file() or digest(path)!=expected:
            raise ValueError(f'Missing or changed reference {f}. See the editing guide.')
    return folder

def changes(p):
    import struct
    selection={}
    ranges=[]
    names=[]
    for i in p.units:
        c=p.controls(i)
        rules={k:r for k,r in p.rules.items() if r['unit']==i}
        default={r['key']:r['default'] for r in rules.values()}
        default.update(LOCKED.get(i,{}))
        if c.keys()!=default.keys() or any(c[k]!=v for k,v in LOCKED.get(i,{}).items()):
            raise ValueError('Nonlocal control change. Use the source build.')
        if default==c:continue
        for name,prior in default.items():
            if c[name]!=prior and struct.pack('!f',c[name])==struct.pack('!f',prior):
                raise ValueError('Change below Blender precision for '+name)
        names.extend(k for k,r in rules.items() if c[r['key']]!=r['default'])
        for layer,v in p.change(i,default,c)['layers'].items():
            selection[i,layer]={f for a,b in v['poses'] for f in range(a,b+1)}
            ranges.extend((a,b,i,layer) for a,b in v['joined'])
    if names and not ranges:raise ValueError('Unknown support')
    return names,sorted(ranges),selection

def groups(movie,ranges):
    """Closed groups in joined frame coordinates, one based and inclusive."""
    packets=json.loads(command('ffprobe','-v','error','-select_streams','v:0',
                  '-show_entries','packet=pts,flags','-of','json',movie))['packets']
    starts=[1+int(k['pts'])//512 for k in packets if 'K' in k['flags']]+[DURATION+1]
    if len(packets)!=DURATION or starts[0]!=1 or starts!=sorted(set(starts)):
        raise ValueError('Reference clock or keyframes changed')
    zones=[]
    for left,right in zip(starts,starts[1:]):
        here=[(max(a,left),min(b,right-1),i,t) for a,b,i,t in ranges if a<right and b>=left]
        if not here:continue
        if len({(i,t) for a,b,i,t in here})!=1:
            raise ValueError('Intersecting layer changes require a source build')
        if (zones and zones[-1][1]==left-1 and zones[-1][2][0][2:]==here[0][2:]
                and zones[-1][2][-1][1]+1==here[0][0]):
            zones[-1][1]=right-1
            zones[-1][2].extend(here)
        else:zones.append([left,right-1,here])
    return zones

def stamp(n):
    return f'{(n-1)/30:.9f}'

def video_hashes(movie,first=1,count=None):
    opts=['-ss',stamp(first)] if first>1 else []
    limit=['-frames:v',count] if count else []
    stream=ff('-threads',3,*opts,'-i',movie,'-map','0:v:0','-an',*limit,
              '-fps_mode','passthrough','-pix_fmt','yuv420p','-threads',2,
              '-f','framehash','-hash','sha256','-')
    return [l.rsplit(b',',1)[1].strip() for l in stream.splitlines() if not l.startswith(b'#')]

def frame_list(path):
    return [l.rsplit(b',',1)[1].strip() for l in path.read_bytes().splitlines() if not l.startswith(b'#')]

def draw(p,folder,zone,dest):
    """Use new Blender pictures for changed poses. The pinned review copy supplies guard
    pictures within a keyframe group. The type layer uses the unlettered base.
    """
    first,last,spans=zone
    i,layer=spans[0][2:]
    c=p.controls(i)
    schedule=p.layers(i,c)[layer]
    a=min(v[0] for v in spans);b=max(v[1] for v in spans)
    if any(x[1]+1!=y[0] for x,y in zip(spans,spans[1:])):
        raise ValueError('Sparse changes within the same encoding group require source build')
    n=last-first+1
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        tmp=Path(tmp)
        seq=tmp/'new';seq.mkdir()
        for k,f in enumerate(range(a,b+1),1):
            pose=schedule[f-p.offset[i]-1]
            path=p.pose(i,c,layer,pose)
            if not valid(path):raise ValueError(f'Invalid picture at {f}')
            (seq/f'f{k:05}.png').symlink_to(path)
        if layer=='strip':
            segment=tmp/'before.mp4'
            ff('-ss',stamp(first),'-i',folder/'Opening-R3.mp4','-map','0:v:0',
               '-an','-c:v','copy','-frames:v',n,*MUX,segment)
            media.overlay(segment,seq,a-first,b-first,n,dest)
        else:
            mapped=p.units[i]['profile']=='map'
            filters=('nlmeans=s=5.5:p=5:r=9,scale=1280:720:flags=lanczos:out_color_matrix=bt709,format=yuv420p'
                     if mapped else media.encode.COLOR_VF)
            graph=(f'[1:v]{filters},settb=1/30,setpts=PTS-STARTPTS+{a-first}[new];'
                   f"[0:v][new]overlay=0:0:format=yuv420:eof_action=pass:repeatlast=0:enable='between(n,{a-first},{b-first})'[v]")
            encoding=(['-threads',4,'-preset','fast','-crf',14,'-colorspace','bt709'] if mapped else
                      ['-threads',2,'-preset','medium','-crf',15,*media.encode.COLOR_TAGS])
            ff('-threads',2,'-ss',stamp(first),'-i',folder/REFERENCE,
               '-threads',2,'-framerate',30,'-start_number',1,'-i',seq/'f%05d.png',
               '-filter_complex',graph,'-map','[v]','-frames:v',n,'-an','-c:v','libx264',
               *encoding,'-pix_fmt','yuv420p','-g',250,'-sc_threshold',0,*MUX,dest)
    media.confirm(dest,n,p,p.units[i]['profile']=='map')

def join(p,folder,parts,path):
    """Retain original packet data outside the replaced keyframe groups."""
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        tmp=Path(tmp)
        listing=['ffconcat version 1.0']
        position=1
        def add(file,n):
            tag=str(len(listing))+'.mp4'
            (tmp/tag).symlink_to(file.resolve())
            listing.extend([f'file {tag}',f'duration {n/30:.9f}'])
        for a,b,new in [*parts,(DURATION+1,DURATION,None)]:
            if a>position:
                file=tmp/f'kept-{position}.mp4'
                ff('-ss',stamp(position),'-i',folder/REFERENCE,'-map','0:v:0','-an',
                   '-c:v','copy','-frames:v',a-position,*MUX,file)
                add(file,a-position)
            if new:add(new,b-a+1)
            position=b+1
        playlist=tmp/'review.ffconcat'
        playlist.write_text('\n'.join(listing)+'\n')
        ff('-f','concat','-safe',1,'-i',playlist,'-i',p.root/p.data['aac'],
           '-map','0:v:0','-map','1:a:0','-c','copy',*MUX,path)
    media.confirm(path,DURATION,p)
    mix=p.root/p.data['aac']
    if media.audio_clock(path)!=media.audio_clock(mix) or media.audio_hash(path)!=media.audio_hash(mix):
        raise ValueError('AAC payload or timestamps changed')

def validate(path,folder,ranges,parts):
    # Compare the continuous decode across both sides of every join. Random seeking
    # alone can hide a decoder state or color change when switching bitstreams.
    actual=video_hashes(path)
    reference=frame_list(folder/'picture.framehash')
    if len(actual)!=len(reference) or len(actual)!=DURATION:
        raise ValueError('Wrong decoded length')
    diff=[k for k,(a,b) in enumerate(zip(actual,reference),1) if a!=b]
    for a,b,chunk in parts:
        hashes=video_hashes(chunk)
        if len(hashes)!=b-a+1 or actual[a-1:b]!=hashes:
            raise ValueError(f'Playback through the join disagrees with the new segment at {a}')
    if any(not any(a<=f<=b for a,b,_ in parts) for f in diff):
        raise ValueError('Changed picture outside a replaced group')
    if any(not any(a<=f<=b for f in diff) for a,b,_,_ in ranges):
        raise ValueError('Expected visible change did not reach the movie')
    return dict(decoded=len(actual),changed_intervals=runs(diff),unchanged=DURATION-len(diff),
                independent_segments=len(parts),audio_packets_and_clock=True)

def review_poses(p,selection):
    return [p.pose(i,p.controls(i),layer,f) for (i,layer),poses in sorted(selection.items()) for f in sorted(poses)]

def approved_output(path,token,poses):
    """A verified film is a result in its own right. Discarded intermediate
    files do not invalidate it. Conflicting intermediate content does."""
    receipt=path.with_suffix('.json')
    if not path.exists():return None
    if not receipt.is_file() or not valid(path):
        raise ValueError('Untracked or damaged review. Save it separately before continuing.')
    saved=load(receipt)
    if saved.get('sha256')!=digest(path):
        raise ValueError('Review receipt mismatch')
    if saved.get('token')!=token:return None
    inputs=saved.get('pose_hashes',{})
    if set(inputs)!={x.name for x in poses}:raise ValueError('Review input list mismatch')
    if any(x.exists() and (not valid(x) or digest(x)!=inputs[x.name]) for x in poses):return None
    return saved

def run(p,threads=6,plan=False):
    start=time.monotonic()
    folder=check(p)
    names,ranges,selection=changes(p)
    zones=groups(folder/REFERENCE,ranges) if names else []
    scope=dict(controls=names,source_intervals=[v[:2] for v in ranges],encode_intervals=[z[:2] for z in zones])
    units=sorted({i for i,layer in selection})
    out=p.out/'Joined-review.mp4'
    receipt=out.with_suffix('.json')
    poses=review_poses(p,selection)
    token=key('joined-review',FILM,p.revision(),digest(__file__),digest(media.__file__),codec(),
              [x.name for x in poses])
    def seconds():return round(time.monotonic()-start,3)
    cached=approved_output(out,token,poses)
    if cached:
        if plan:return dict(**scope,finished=True,requested=0,cache_hits=0,to_render=0,profile=[],exposure_jobs=[],affected={})
        elapsed=seconds()
        log(p,stage='joined-review',seconds=elapsed,status=0,mode='reuse',renders=0,profile=[])
        return dict(cached,rendered=0,hits=0,profile=[],finished=True,
                    elapsed_seconds={'reuse':elapsed},previously_verified=True)
    work=execute(p,units,plan=plan,threads=threads,selection=selection)
    if plan:return dict(**scope,**work,finished=False)
    timings={'pictures_ready':seconds()}
    with tempfile.TemporaryDirectory(dir=p.out) as d:
        tmp=Path(d);target=tmp/'review.mp4'
        if not names:
            commit_copy(folder/REFERENCE,target)
            if digest(target)!=FILM:raise ValueError('Rollback mismatch')
            proof=dict(identical_baseline=True,decoded=None,audio_packets_and_clock=True)
        else:
            parts=[]
            for a,b,spans in zones:
                chunk=tmp/f'{a}.mp4'
                draw(p,folder,(a,b,spans),chunk)
                parts.append((a,b,chunk))
            timings['groups_ready']=seconds()
            join(p,folder,parts,target)
            timings['joined']=seconds()
            proof=validate(target,folder,ranges,parts)
        if p.revision()!=Production(p.root).revision():raise ValueError('Source changed during joined review')
        timings['verified']=seconds()
        result=dict(kind='Verified warm review only',token=token,source=p.revision(),sha256=digest(target),
                    **scope,**proof,pose_hashes={x.name:digest(x) for x in poses},profile=work['profile'],elapsed_seconds=timings,rendered=work['to_render'],hits=work['cache_hits'])
        os.replace(target,out)
        seal(out);write(receipt,result)
    log(p,stage='joined-review',seconds=seconds(),status=0,mode=','.join(names) or 'rollback',renders=work['to_render'],profile=work['profile'])
    return result
