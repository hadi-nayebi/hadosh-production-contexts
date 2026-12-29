"""Local conform from current generated poses. No reference movie is a build input."""
from pathlib import Path
import os, subprocess, sys, tempfile, time, json, shutil, itertools, hashlib
from timeline import ROOT,key,load,write,digest,seal,valid,codec
from engine import log,commit_copy
sys.path.insert(0,str(ROOT/'kit'))
import encode
import size_r5 as row

MUX=['-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart','-map_metadata','-1']
def command(*args):
    return subprocess.check_output([str(x) for x in args])
def ff(*args):
    return command('ffmpeg','-nostdin','-n','-v','error','-xerror','-filter_threads','1','-filter_complex_threads','1',*args)
def info(path):
    return json.loads(command('ffprobe','-v','error','-show_streams','-of','json',path))['streams']
def confirm(path,n,p,mapped=False):
    video,*other=info(path)
    if (int(video['nb_frames']),video['avg_frame_rate'],int(video['start_pts']),video['width'],video['height'])!=(n,str(p.fps)+'/1',0,*p.data['dimensions']):
        raise ValueError(f'Incorrect picture stream at {path}')
    # The independent R5 map encodes declare the BT.709 matrix and limited range.
    # Their primaries and transfer fields are absent. The opening and joined master
    # explicitly carry both tags. Check each stream against its own exact profile.
    extras=(None,None) if mapped else ('bt709','bt709')
    if (video['codec_name']!='h264' or video['pix_fmt']!='yuv420p' or video['color_range']!='tv'
        or video.get('color_space')!='bt709' or (video.get('color_primaries'),video.get('color_transfer'))!=extras
        or video.get('sample_aspect_ratio','1:1')!='1:1' or video['time_base']!='1/15360'):
        raise ValueError(f'Unexpected conversion at {path}')
    step,rem=divmod(15360,p.fps)
    fields=json.loads(command('ffprobe','-v','error','-select_streams','v:0','-show_entries',
                'packet=pts,dts,duration','-of','json',path))['packets']
    if (rem or int(video['duration_ts'])!=n*step
        or sorted((int(f['pts']),int(f['duration'])) for f in fields)!=[(k*step,step) for k in range(n)]
        or any(int(a['dts'])>=int(b['dts']) for a,b in zip(fields,fields[1:]))):
        raise ValueError(f'Picture timestamp error at {path}')
def vcl(path):
    coded=ff('-i',path,'-map','0:v:0','-c:v','copy','-bsf:v',
        'h264_mp4toannexb,filter_units=pass_types=1-5','-f','framehash','-hash','sha256','-')
    return [row.split(b',')[5].strip() for row in coded.splitlines() if not row.startswith(b'#')]
def audio_clock(path):
    return command('ffprobe','-v','error','-select_streams','a:0','-show_entries',
                   'packet=pts,dts,duration,size','-of','csv=p=0',path)
def audio_hash(path):
    return ff('-i',path,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-').strip()
def merge(p,paths,counts,target,mix=None,first=1,full=False):
    """Rewrap the video tracks, preserving AU timing at each local boundary."""
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        folder=Path(tmp)
        mapped=lambda position:p.units[p.at(position)[0]]['profile']=='map'
        for i,(src,n) in enumerate(zip(paths,counts,strict=True)):
            confirm(src,n,p,mapped(first+sum(counts[:i])))
            ff('-i',src,'-map','0:v:0','-c:v','copy','-video_track_timescale','15360','-movie_timescale',p.data['audio_hz'],folder/f'{i}.mp4')
        playlist=folder/'list.ffconcat'
        playlist.write_text('ffconcat version 1.0\n'+''.join(f'file {i}.mp4\nduration {n/p.fps:.9f}\n' for i,n in enumerate(counts)))
        result=folder/'out.mp4'
        if mix and full: audio=['-i',mix,'-map','0:v:0','-map','1:a:0','-c','copy']
        elif mix:
            a=(first-1)*p.spf;b=a+sum(counts)*p.spf
            audio=['-i',mix,'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f'atrim=start_sample={a}:end_sample={b},asetpts=PTS-STARTPTS',*encode.AUDIO]
        else:audio=['-map','0:v:0','-c:v','copy','-an']
        ff('-f','concat','-safe','1','-i',playlist,*audio,*MUX,result)
        confirm(result,sum(counts),p,mapped(first))
        if len(paths)>1 or full:
            frames=[h for src in paths for h in vcl(src)]
            if len(frames)!=sum(counts) or frames!=vcl(result):raise ValueError('Coded pictures changed during join')
        if mix:
            sound=info(result)[1]
            if (sound['channels']!=2 or sound['codec_name']!='aac' or sound['start_pts']!=0 or
                sound['time_base']!='1/'+str(p.data['audio_hz'])):raise ValueError('Incorrect audio format')
            if int(sound['duration_ts'])!=sum(counts)*p.spf or sound['sample_rate']!=str(p.data['audio_hz']):
                raise ValueError('Audio samples shifted')
            if full and (audio_hash(mix)!=audio_hash(result) or audio_clock(mix)!=audio_clock(result)):
                raise ValueError('AAC payload, priming or packet timing changed')
        os.replace(result,target)

def overlay(source,strip,offset,last,n,target,*,seek=None):
    """Composite the cropped 8-sample label pass in limited-range BT.709."""
    x,y,w,h=row.RECT
    graph=(f'[1:v]scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[plate];'
           f'nullsrc=s={w}x{h}:r=30,trim=end_frame=1,format=gray,'
           "geq=lum='255*clip(min(min(X,W-X-1),min(Y,H-Y-1))/12,0,1)'[mask];"
           f'[plate][mask]alphamerge,settb=1/30,setpts=PTS-STARTPTS+{offset}[type];'
           f"[0:v][type]overlay=x={x}:y={y}:format=yuv420:eof_action=pass:repeatlast=0:enable='between(n,{offset},{last})'[out]")
    ff('-threads','1',*(['-ss',seek] if seek is not None else []),'-i',source,'-threads','1','-framerate','30','-start_number',1,
       '-i',strip/'f%05d.png','-filter_complex',graph,'-map','[out]','-an','-frames:v',n,
       '-threads:v','2','-preset','medium','-c:v','libx264','-crf','9','-pix_fmt','yuv420p',
       '-g','250','-sc_threshold','0',*encode.COLOR_TAGS,*MUX,target)

def composite(p,i,clock,base,a,b,tmp,target):
    lo,hi=max(a,row.FIRST),min(b,row.LAST)
    if lo>hi:
        shutil.copyfile(base,target)
        return
    strips=tmp/'strips';strips.mkdir()
    c=p.controls(i)
    for idx,f in enumerate(range(lo,hi+1),1):
        (strips/f'f{idx:05}.png').symlink_to(p.pose(i,c,'strip',clock[f-1]))
    if a!=1 or b!=len(clock):
        overlay(base,strips,lo-a,hi-a,b-a+1,target)
        return
    # Slice only at closed keyframes. An edited base may move a scene-cut keyframe.
    packets=json.loads(command('ffprobe','-v','error','-select_streams','v:0',
                         '-show_entries','packet=pts,flags','-of','json',base))['packets']
    boundaries={int(q['pts'])//512 for q in packets if 'K' in q['flags']}|{b}
    start=max(v for v in boundaries if v<lo)
    stop=min(v for v in boundaries if v>=hi)
    parts=[]; lengths=[]
    for k,(u,v) in enumerate(((0,start),(start,stop),(stop,b))):
        if u==v:continue
        segment=tmp/f'slice{k}.mp4'
        ff('-threads','1','-ss',f'{u/p.fps:.9f}','-i',base,'-map','0:v:0','-frames:v',v-u,'-an','-c:v','copy',*MUX,segment)
        if k==1:
            edited=tmp/'new.mp4'
            overlay(segment,strips,lo-1-start,hi-1-start,v-u,edited)
            segment=edited
        parts.append(segment);lengths.append(v-u)
    merge(p,parts,lengths,target)

def encode_pictures(p,i,clock,a,b,folder,target):
    u=p.units[i];c=p.controls(i)
    plan=clock[a-1:b];n=len(plan)
    seq=folder/'poses';seq.mkdir()
    if u['profile']=='map':
        # Preserve presentation order even when a one-frame insert splits a hold.
        listing=['ffconcat version 1.0']
        for k,(pose,group) in enumerate(itertools.groupby(plan)):
            path=seq/f'{k:05d}.png'
            path.symlink_to(p.pose(i,c,'picture',pose))
            listing.extend([f'file {path.name}',f'option framerate {p.fps}',f'duration {sum(1 for _ in group)/p.fps:.9f}'])
        playlist=seq/'timing.ffconcat'
        playlist.write_text('\n'.join(listing)+'\n')
        vf=(f'nlmeans=s=5.5:p=5:r=9,scale=1280:720:flags=lanczos:out_color_matrix=bt709,format=yuv420p,'
            f'fps={p.fps}:start_time=0:round=near,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n}')
        command('ffmpeg','-nostdin','-n','-v','error','-xerror','-filter_threads','5','-threads','2',
                '-f','concat','-safe','0','-i',playlist,'-vf',vf,'-an','-c:v','libx264','-threads','4',
                '-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                '-pix_fmt','yuv420p',*MUX,target)
    else:
        step=u.get('step',1) if a==1 and b==u['frames'] else 1
        if step>1 and any(f!=plan[(k//step)*step] for k,f in enumerate(plan)):step=1
        for k,f in enumerate(plan[::step],1):
            (seq/f'p_{k:05d}.png').symlink_to(p.pose(i,c,'picture',f))
        ff('-framerate',p.fps//step,'-start_number',1,'-i',seq/'p_%05d.png',
           '-an',*encode.VIDEO,'-threads',2,'-frames:v',n,*MUX,target)
    confirm(target,n,p,u['profile']=='map')

def segment(p,i,a,b,work=None):
    if any('version '+p.data['toolchain']['ffmpeg'] not in v['version'] for v in codec().values()):
        raise ValueError('Unexpected FFmpeg toolchain')
    c=p.controls(i)
    profile=p.layers(i,c)
    folder=p.cache/'encode'
    folder.mkdir(exist_ok=True,parents=True)
    paths={'picture':[],'strip':[]}
    for layer,pose,path in p.tasks(i,c,range(a,b+1)):
        if not valid(path):raise ValueError(f'Missing or stale pose {path.name}')
        paths[layer].append((pose,path.name,load(str(path)+'.receipt')['sha256']))
    token=key(digest(__file__),digest(ROOT/'kit/encode.py'),p.data['toolchain'],codec(),i,a,b,paths['picture'],profile['picture'][a-1:b])
    base=folder/(token+'.mp4')
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        tmp=Path(temp)
        if not valid(base):
            if work is not None:work.append(f'encode-{i}')
            start=time.monotonic()
            encode_pictures(p,i,profile['picture'],a,b,tmp,tmp/'encoded.mp4')
            os.replace(tmp/'encoded.mp4',base)
            seal(base)
            log(p,stage='encode',unit=i,frames=b-a+1,seconds=round(time.monotonic()-start,3))
        if paths['strip']:
            version=key(token,paths['strip'],profile['strip'][a-1:b])
            composed=folder/(version+'.mp4')
            if not valid(composed):
                if work is not None:work.append(f'composite-{i}')
                start=time.monotonic()
                composite(p,i,profile['strip'],base,a,b,tmp,tmp/'final.mp4')
                confirm(tmp/'final.mp4',b-a+1,p)
                os.replace(tmp/'final.mp4',composed)
                seal(composed)
                log(p,stage='composite',unit=i,seconds=round(time.monotonic()-start,3))
            return composed
        return base

def review(p,window,work=None):
    a,b=window
    parts=[];counts=[]
    for i in p.units:
        selected=p.local(i,a,b)
        if selected:
            parts.append(segment(p,i,selected.start,selected.stop-1,work));counts.append(len(selected))
    preview=p.out/f'Preview-{a:05}-{b:05}.mp4'
    if p.revision()!=type(p)(p.root).revision():raise ValueError('Source changed during preview')
    token=key('preview',digest(__file__),a,b,codec(),[digest(f) for f in parts],
              p.hash(p.data['mix']) if p.data.get('mix') else None)
    version=p.cache/'preview'/(token+'.mp4')
    meta=preview.with_suffix('.json')
    if preview.exists() and (not meta.is_file() or load(meta).get('sha256')!=digest(preview)):
        raise RuntimeError('Untracked preview. Save it separately before regenerating.')
    if valid(version):commit_copy(version,preview)
    else:
        if work is not None:work.append('mux')
        merge(p,parts,counts,preview,p.root/p.data['mix'] if p.data.get('mix') else None,a)
        commit_copy(preview,version)
        seal(version)
    write(meta,dict(first=a,last=b,source=p.revision(),sha256=digest(preview),token=token))
    return preview

def publish_local(p,work=None):
    """Write a local joined movie only. No network or publication."""
    out=p.out/'Chapter-1.mp4'
    rev=p.revision()
    if out.is_file() and not valid(out):raise RuntimeError('Unverified movie, save it separately before rebuilding')
    parts=[];counts=[]
    for i,u in p.units.items():
        picture=segment(p,i,1,u['frames'],work)
        parts.append(picture);counts.append(u['frames'])
    if rev!=type(p)(p.root).revision():raise ValueError('Inputs changed during encode')
    token=key(rev,digest(__file__),digest(ROOT/'kit/encode.py'),codec(),[digest(q) for q in parts])
    if valid(out) and out.with_suffix('.revision').exists() and load(out.with_suffix('.revision'))['token']==token:
        return out
    start=time.monotonic()
    if work is not None:work.append('mux')
    merge(p,parts,counts,out,p.root/p.data['aac'] if p.data.get('aac') else None,full=True)
    seal(out)
    write(out.with_suffix('.revision'),dict(source=rev,token=token,codec=codec(),units=[digest(q) for q in parts]))
    log(p,stage='mux',seconds=round(time.monotonic()-start,3))
    return out

def verify(p,ref):
    """Verify rendered RGB before the distribution movie against external references."""
    from PIL import Image
    movie=p.out/'Chapter-1.mp4'
    if not valid(movie) or load(movie.with_suffix('.revision'))['source']!=p.revision():
        raise ValueError('No current conform available for verification')
    for name,expected in {'baseline.json': '9ac86a1edffd2bc372d6c8979ed80f9224eb1fab3405681c30be69aa7c3580f9', 'picture.framehash': 'c84d5e378bffa00dcab4a9659230855e36c706f724e5cf1e68d3b2d6033849c4', 'poses.json': '11c31b75918a285315274615b7e9898f8055de135bbbbc2e50f5b8f64aa9586d', 'verify_picture.py': 'bcc65ad39813478416654fcc463bc840907c39fdaa0bdd6f7b1575e930a44797'}.items():
        if digest(ref/name)!=expected:raise ValueError(f'Unexpected R5 reference {name}')
    poses=load(ref/'poses.json')
    if {k:len(v['pose_to_rgb24_sha256']) for k,v in poses.items()}!={'3':1587,'4':1337}:
        raise ValueError('Incomplete R5 pose baseline')
    problems=[]
    for n,item in poses.items():
        i=int(n);c=p.controls(i)
        if p.schedule(i,c)!=item['pose_for_local_frame']:problems.append((n,'hold plan'))
        for number,expected in item['pose_to_rgb24_sha256'].items():
            path=p.pose(i,c,'picture',int(number))
            if not valid(path):problems.append((n,number,'missing or invalid'));continue
            with Image.open(path) as image:actual=hashlib.sha256(image.convert('RGB').tobytes()).hexdigest()
            if actual!=expected:problems.append((n,number,actual))
    write(p.out/'rgb-differences.json',problems)
    done=subprocess.run([sys.executable,'-I',str(ref/'verify_picture.py'),str(p.out/'Chapter-1.mp4')])
    if done.returncode or problems:raise RuntimeError(f'{len(problems)} RGB or cadence differences, first {problems[:1]}, verifier exit {done.returncode}')
