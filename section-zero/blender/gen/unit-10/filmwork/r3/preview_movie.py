"""Render and verify a reduced-size playback copy inside Blender 4.3.2.

Open the saved scene and supply a matching audio directory and a fresh output
directory. The short tests are exclusively for synthetic pipeline verification.
"""
from pathlib import Path
import argparse,hashlib,json,math,os,shutil,subprocess,sys,time,wave
from tempfile import TemporaryDirectory

import bpy
from contextlib import nullcontext
import numpy as np

def digest(p):
    with p.open('rb') as h:
        return hashlib.file_digest(h,'sha256').hexdigest()

def run(*parts):
    return subprocess.check_output([str(x) for x in parts])

def render(audio,dest,step,percent,samples,test,cache=None,limit=0,device='CPU',landmarks_only=False):
    if landmarks_only and (not cache or limit or test):
        raise ValueError('The 24-picture pass needs a cache and no limit or clip option')
    if limit<0 or (limit and not cache):raise ValueError('A render limit requires a cache')
    if cache is not None and (cache==dest or dest in cache.parents or cache in dest.parents):
        raise ValueError('Use separate cache and output folders')
    if device!='CPU' and cache is None:raise ValueError('Choose a cache for the GPU render')
    if dest.exists(): raise FileExistsError(dest)
    s=bpy.context.scene
    assert s.frame_start==1 and s.render.fps==30 and s.render.fps_base==1
    assert not any(x.is_missing for x in bpy.data.libraries)
    meta=json.loads((audio/'speech.json').read_text())
    if landmarks_only and meta['mode']=='synthetic':
        assert s['clock']=='Synthetic join verification only'
        assert os.environ.get('DIRECTION_TEST_MIX')==str(audio)
    else:
        assert (meta['mode']=='synthetic')==bool(test)
    clock=json.loads((audio/'clock.json').read_text())
    assert json.loads(s['source_clock'])==clock['knots']
    assert clock['totalFrames']==s.frame_end and clock['fps']==30
    assert all(all(c[k]==p[k] for k in ('id','start','end'))
               for c,p in zip(clock['paragraphs'],meta['paragraphs'],strict=True))
    assert s.frame_end==meta['totalFrames'] and len(meta['paragraphs'])==83
    wav=audio/'mix.wav'
    assert digest(wav)==s['mix_sha256']==meta['mixSHA256']
    strip,=s.sequence_editor.sequences
    assert strip.type=='SOUND' and strip.sound.packed_file
    assert strip.frame_start==1 and abs(strip.frame_final_duration-s.frame_end)<=1
    assert s.render.engine=='CYCLES' and s.camera is not None
    # Use each selected camera sample directly. Never stretch the voice.
    offset=round(30*meta['paragraphs'][57]['start']) if test else 0
    if test=='bend':
        first,last=[clock['frames'][k] for k in ('150','155.7')]
        offset=(first+last)//2-31
        assert offset+1<=first<last<=offset+61
    count=61 if test else s.frame_end
    assert offset+count<=s.frame_end and count>0
    rx,ry=1280*percent//100,720*percent//100
    assert rx%2==ry%2==0 and rx*9==ry*16 and 30%step==0
    encoder=shutil.which('ffmpeg')
    probe=shutil.which('ffprobe')
    assert encoder and probe
    r=s.render
    r.resolution_x=1280
    r.resolution_y=720
    r.resolution_percentage=percent
    r.use_persistent_data=True
    r.use_sequencer=False
    r.use_compositing=True
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.image_settings.compression=4
    s.cycles.samples=samples
    s.cycles.use_denoising=False
    t0=time.monotonic()
    dest.parent.mkdir(parents=True,exist_ok=True)
    if cache is not None:
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from render_local import FrameStore,recipe
        info=recipe(bpy,audio,Path(__file__),(rx,ry),offset,count,step,samples,device)
        context=FrameStore(cache,info)
    else:
        context=nullcontext(None)
    with context as frames,TemporaryDirectory(dir=dest.parent) as temp:
        tmp=Path(temp)
        out=tmp/'out'
        out.mkdir()
        movie=out/(f'Synthetic-{test}.mp4' if test else 'Direction-10-R3-Review.mp4')
        num=math.ceil(count/step)
        seen=set()
        if landmarks_only:
            from render_local import landmarks
            rows=landmarks(clock,step)
            assert len(rows)==24
            numbers=[v['frame'] for v in rows]
        else:
            numbers=range(offset+1,offset+count+1,step)
        for j,f in enumerate(numbers):
            def draw(path):
                s.frame_set(f)
                r.filepath=str(path)
                bpy.ops.render.render(write_still=True)
            image=tmp/f'{j:06}.png'
            if frames is None:
                draw(image)
            else:
                file=frames.frame(f,draw,limit)
                if file is None:
                    print('Checkpoint saved',frames.made,'new',frames.reused,
                          'reused. Next source frame',f,'of',s.frame_end,flush=True)
                    return
                try:os.link(file,image)
                except OSError as err:
                    import errno
                    if err.errno!=errno.EXDEV:raise
                    shutil.copyfile(file,image)
            if image.stat().st_size<1000:raise ValueError('Small frame '+str(f))
            if landmarks_only or j%60==0 or j==num-1:
                with image.open('rb') as h:
                    head=h.read(24)
                    assert int.from_bytes(head[16:20],'big')==rx and int.from_bytes(head[20:24],'big')==ry
                    h.seek(-8,2)
                    assert h.read(4)==b'IEND'
                seen.add(digest(image))
                print('Review sample',j+1,'of',len(numbers),'elapsed',round(time.monotonic()-t0,2),flush=True)
        if frames is not None:
            assert frames.made+frames.reused==len(numbers)
            print('Frame cache verified',frames.reused,'reused',frames.made,'new',flush=True)
        if landmarks_only:
            assert len(seen)>=20
            sheet=out/'Camera.png'
            run(encoder,'-nostdin','-v','error','-xerror','-n',
                '-start_number',0,'-i',tmp/'%06d.png',
                '-vf','scale=320:180:flags=area,tile=4x6:nb_frames=24:padding=2:margin=2,format=rgb24',
                '-frames:v',1,'-threads','1','-update','1',sheet)
            from render_local import inspect_png
            inspect_png(sheet,1290,1094)
            elapsed=time.monotonic()-t0
            sizes=[]
            for i,row in enumerate(rows):
                photo=tmp/f'{i:06}.png'
                row['sha256']=digest(photo)
                sizes.append(photo.stat().st_size)
            summary=dict(samples=rows,columns=4,seconds=round(elapsed,3),new=frames.made,
                         reused=frames.reused,device=frames.recipe['device'],
                         estimatedImageBytes=math.ceil(sum(sizes)*num/len(sizes)),
                         picturesBeyondSheet=num-len(rows),sourceFrames=count)
            (out/'Camera.json').write_text(json.dumps(summary,indent=2)+'\n')
            print('Verified 24 landmarks',numbers,'in',round(elapsed,2),'seconds',flush=True)
            out.rename(dest)
            return
        assert len(seen)>=min(2,num)
        # Exact source clock even if the last picture only covers one tick.
        filt=f'fps=30,trim=end_frame={count},settb=1/30,setpts=N,format=yuv420p'
        af=f'atrim=start_sample={offset*1600}:end_sample={(offset+count)*1600},asetpts=N/SR/TB'
        common=[encoder,'-v','error','-nostdin','-xerror','-n']
        run(*common,'-framerate',30//step,'-start_number',0,'-i',tmp/'%06d.png',
            '-i',wav,'-vf',filt,'-af',af,'-map','0:v:0','-map','1:a:0',
            '-c:v','libx264','-threads',2,'-crf',15,'-preset','veryfast','-maxrate','3000k',
            '-bufsize','6000k','-c:a','aac','-b:a','192k','-ar',48000,'-ac',2,
            '-movie_timescale',48000,'-movflags','+faststart',movie)
        desc=json.loads(run(probe,'-v','error','-count_frames','-show_streams','-of','json',movie))
        stream,=[v for v in desc['streams'] if v['codec_type']=='video']
        track,=[v for v in desc['streams'] if v['codec_type']=='audio']
        assert int(stream['nb_read_frames'])==count
        assert (stream['width'],stream['height'],stream['r_frame_rate'])==(rx,ry,'30/1')
        assert (int(track['sample_rate']),track['channels'],track['time_base'])==(48000,2,'1/48000')
        assert abs(int(track['duration_ts'])-count*1600)<=48
        # A PNG's metadata can change while its pixels stay identical.
        # Check the decoded video itself at 5 fps, including the last shot.
        raw=run(*common,'-i',movie,'-an','-vf','fps=5,scale=160:90:flags=area,format=gray',
                '-f','rawvideo','-')
        grey=np.frombuffer(raw,'uint8').reshape((-1,160*90))
        assert len(grey)>=count//6 and len(grey)>=2
        changes=np.mean(abs(np.diff(grey.astype('int16'),axis=0)),axis=1)
        assert np.max(changes)>.05,'Unchanging video'
        darkest=int(grey.max(axis=1).min())
        assert darkest>30,('Check dark frame',int(grey.max(axis=1).argmin())/5)
        def decode(path,start):
            raw=run(*common,'-i',path,'-map','0:a:0','-vn','-af',
                f'atrim=start_sample={start*1600}:end_sample={(start+count)*1600}',
                '-ac',1,'-ar',48000,'-f','f32le','-')
            assert len(raw)==count*1600*4
            return np.frombuffer(raw,'<f4')
        a,b=decode(wav,offset),decode(movie,0)
        corr=float(np.sum(a*b,dtype='float64')/(np.sum(a*a,dtype='float64')*np.sum(b*b,dtype='float64'))**.5)
        assert corr>.99,corr
        receipt=dict(width=rx,height=ry,sourceFps=30,cameraFps=30//step,pictures=count,
            blenderRenders=num,seconds=count/30,correlation=corr,voiceMode=meta['mode'],
            cacheReused=frames.reused if frames is not None else 0,
            device=frames.recipe['device'] if frames is not None else 'scene setting',
            release=False,segment=test or 'whole',decodedSamples=len(grey),
            peakPixelChange=float(changes.max()),minimumHighlight=darkest,scene=digest(Path(bpy.data.filepath)),movie=digest(movie),bytes=movie.stat().st_size)
        (out/'verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('Decoded complete review',json.dumps(receipt),flush=True)
        out.rename(dest)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('audio',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--step',type=int,choices=[1,2,3,5],default=2)
    p.add_argument('--size',type=int,choices=[50,60,75,100],default=60)
    p.add_argument('--samples',type=int,choices=range(1,17),default=2)
    p.add_argument('--cache',type=Path,help='Keep checked PNGs across Linux sessions')
    p.add_argument('--limit',type=int,default=0,help='Stop after this many new pictures. Zero runs to completion.')
    p.add_argument('--landmarks',action='store_true',help='Render 24 checked pictures across the edit and stop')
    p.add_argument('--device',choices=['CPU','OPTIX','CUDA'],default='CPU')
    group=p.add_mutually_exclusive_group()
    for key in ('turn','bend'):
        group.add_argument('--test-'+key,action='store_const',const=key,dest='test')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    render(args.audio.resolve(),args.output.resolve(),args.step,args.size,args.samples,args.test,
           args.cache.absolute() if args.cache else None,args.limit,args.device,args.landmarks)
