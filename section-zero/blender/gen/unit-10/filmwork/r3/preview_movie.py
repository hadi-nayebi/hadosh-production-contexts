"""Render and verify a reduced-size playback copy inside Blender 4.3.2.

Open the saved scene and supply a matching audio directory and a fresh output
directory. --test-turn is exclusively for synthetic pipeline verification.
"""
from pathlib import Path
import argparse,hashlib,json,math,os,shutil,subprocess,sys,time,wave
from tempfile import TemporaryDirectory

import bpy
import numpy as np

def digest(p):
    with p.open('rb') as h:
        return hashlib.file_digest(h,'sha256').hexdigest()

def run(*parts):
    return subprocess.check_output([str(x) for x in parts])

def render(audio,dest,step,percent,samples,test):
    if dest.exists(): raise FileExistsError(dest)
    s=bpy.context.scene
    assert s.frame_start==1 and s.render.fps==30 and s.render.fps_base==1
    assert not any(x.is_missing for x in bpy.data.libraries)
    meta=json.loads((audio/'speech.json').read_text())
    assert (meta['mode']=='synthetic')==test
    assert s.frame_end==meta['totalFrames'] and len(meta['paragraphs'])==83
    wav=audio/'mix.wav'
    assert digest(wav)==s['mix_sha256']==meta['mixSHA256']
    strip,=s.sequence_editor.sequences
    assert strip.type=='SOUND' and strip.sound.packed_file
    assert strip.frame_start==1 and abs(strip.frame_final_duration-s.frame_end)<=1
    assert s.render.engine=='CYCLES' and s.camera is not None
    # Use each selected camera sample directly. Never stretch the voice.
    offset=round(30*meta['paragraphs'][57]['start']) if test else 0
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
    with TemporaryDirectory(dir=dest.parent) as temp:
        tmp=Path(temp)
        out=tmp/'out'
        out.mkdir()
        movie=out/('Synthetic-turn.mp4' if test else 'Direction-10-R3-Review.mp4')
        num=math.ceil(count/step)
        seen=set()
        for j in range(num):
            f=offset+j*step+1
            s.frame_set(f)
            image=tmp/f'{j:06}.png'
            r.filepath=str(image)
            bpy.ops.render.render(write_still=True)
            if image.stat().st_size<1000:raise ValueError('Small frame '+str(f))
            if j%60==0 or j==num-1:
                with image.open('rb') as h:
                    head=h.read(24)
                    assert int.from_bytes(head[16:20],'big')==rx and int.from_bytes(head[20:24],'big')==ry
                    h.seek(-8,2)
                    assert h.read(4)==b'IEND'
                seen.add(digest(image))
                print('Review sample',j+1,'of',num,'elapsed',round(time.monotonic()-t0,2),flush=True)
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
            release=False,scene=digest(Path(bpy.data.filepath)),movie=digest(movie),bytes=movie.stat().st_size)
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
    p.add_argument('--test-turn',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    render(args.audio.resolve(),args.output.resolve(),args.step,args.size,args.samples,args.test_turn)
