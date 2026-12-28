"""Join a variable-duration Unit 7 review to the registered Unit 8 opening.

    python join78.py Unit-07.mp4 Unit-07.wav Preview-07-08.mp4

The default second source is u8-open.mp4 with its original u8-open.wav
next to this program. Override with --video8 and --wav8 as a pair.
The duration and sample boundary come from each video and its original PCM.
Read-only sources. The output and its .json receipt must both be new files.
"""
from pathlib import Path
from fractions import Fraction
import argparse, hashlib, json, subprocess as sp, sys, tempfile, wave, array, math
ROOT=Path(__file__).resolve().parent
FF=['ffmpeg','-nostdin','-loglevel','error','-xerror','-n','-threads','3','-filter_threads','1','-filter_complex_threads','1']
FPS=30
SR=48000
SPF=SR//FPS

def check(condition,msg):
    if not condition: raise ValueError(msg)

def run(*args):
    return sp.check_output([str(x) for x in args])

def sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def info(path,pcm=None):
    dat=json.loads(run('ffprobe','-v','error','-show_streams','-show_data_hash','sha256','-of','json',path))
    v,a=dat['streams']
    count=int(v['nb_frames'])
    check(count>3 and (v['codec_name'],v['pix_fmt'],v['color_space'])==('h264','yuv420p','bt709'),'Expected H.264 4:2:0 Rec.709')
    check((v['width'],v['height'],Fraction(v['avg_frame_rate']))==(1280,720,FPS),'Expected 1280x720 at 30 fps')
    check((a['channels'],int(a['sample_rate']))==(2,SR),'Expected 48 kHz stereo')
    for track in (v,a):
        check(track['start_pts']==0 and track['duration_ts']*Fraction(track['time_base'])==Fraction(count,FPS),f'Clock mismatch on {path.name}')
    if pcm is not None:
        with wave.open(str(pcm),'rb') as src:
            check(src.getcomptype()=='NONE' and src.getnchannels()==2 and src.getframerate()==SR and src.getnframes()==count*SPF,'WAV duration or format mismatch '+pcm.name)
    return count,v['extradata_hash']

def pics(path):
    raw=run(*FF,'-i',path,'-map','0:v:0','-an','-fps_mode','passthrough','-pix_fmt','yuv420p','-c:v','rawvideo','-threads','1','-f','framemd5','-')
    rows=[r.split(',')for r in raw.decode().splitlines() if r and r[0]!='#']
    check([int(r[2]) for r in rows]==list(range(len(rows))),f'Incorrect video timestamps in {path}')
    return [r[-1].strip() for r in rows]

def seek(path,n):
    raw=run(*FF,'-ss',f'{(n-.05)/FPS:.10f}','-i',path,'-map','0:v:0','-an','-frames:v','1','-pix_fmt','yuv420p','-threads','1','-f','rawvideo','-')
    return hashlib.md5(raw).hexdigest()

def pcm16(path,start,length):
    return run(*FF,'-i',path,'-map','0:a:0','-af',f'atrim=start_sample={start}:end_sample={start+length}','-c:a','pcm_s16le','-f','s16le','-')

def run_join(seven,w7,eight,w8,dest):
    n,h=info(seven,w7)
    m,h8=info(eight,w8)
    check(h==h8,'Video headers differ. Encode the opening using the same libx264 settings as Unit 7.')
    receipt=dest.with_suffix('.json')
    check(dest.suffix=='.mp4' and not dest.exists() and not receipt.exists(),'Choose a new .mp4 output and receipt')
    with tempfile.TemporaryDirectory(dir=dest.parent)as temp:
        tmp=Path(temp)
        for video,stem in [(seven,'seven.mp4'),(eight,'eight.mp4')]:
            run(*FF,'-i',video,'-map','0:v:0','-an','-c:v','copy','-video_track_timescale','15360','-movie_timescale',SR,tmp/stem)
        timeline=tmp/'video.ffconcat'
        timeline.write_text('ffconcat version 1.0\nfile seven.mp4\nduration %.12f\nfile eight.mp4\n'%(n/FPS))
        audio='[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS[a];[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[out]'
        film=tmp/'joined.mp4'
        run(*FF,'-f','concat','-safe','0','-i',timeline,'-i',w7,'-i',w8,'-filter_complex',audio,'-map','0:v:0','-map','[out]','-c:v','copy','-c:a','aac','-ar',SR,'-ac','2','-b:a','256k','-video_track_timescale','15360','-movie_timescale',SR,'-movflags','+faststart','-metadata','title=Direction · Unit 7 into the concept sphere',film)
        count,_=info(film)
        check(count==n+m,'Unexpected output frame count')
        expected=pics(seven)+pics(eight)
        got=pics(film)
        check(len(got)==count and expected==got,'Decoded picture mismatch')
        targets=sorted({n-2,n-1,n,n+1,n+2,count-1})
        for i in targets:check(seek(film,i)==expected[i],'Seek mismatch, frame '+str(i+1))
        decoded=pcm16(film,0,count*SPF)
        check(len(decoded)==count*SPF*4,'Decoded stereo length mismatch')
        span=min(n*SPF,SR,m*SPF)
        ref=pcm16(w7,n*SPF-span,span)+pcm16(w8,0,span)
        seam=decoded[(n*SPF-span)*4:(n*SPF+span)*4]
        v=array.array('h',seam)
        err=sum((a-b)**2 for a,b in zip(v,array.array('h',ref)))/(span*4)
        jump=max(abs(v[2*span+k]-v[2*span+k-2])for k in range(2))
        dbfs=round(10*math.log10(max(err,1e-15)/(32768**2)),2)
        check(dbfs < -30,'Large RMS error at the audio seam')
        result=dict(movie=dest.name,sha256=sha(film),fps=FPS,clock=SR,frames=count,seconds=count/FPS,first_unit8_frame=n+1,cut_seconds=n/FPS,cut_sample=n*SPF,unit8_frames=m,pcm_sample_frames=count*SPF,full_decoded_pictures_verified=len(got),matched_seeks=[k+1 for k in targets],stereo_max_jump_s16=jump,seam_error_dbfs=dbfs,source_sha256=[sha(p) for p in (seven,w7,eight,w8)])
        film.rename(dest)
        receipt.write_text(json.dumps(result,indent=2)+'\n')
        return result

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ['video7','wave7','output']:cli.add_argument(k,type=Path)
    cli.add_argument('--video8',type=Path,default=ROOT/'u8-open.mp4')
    cli.add_argument('--wav8',type=Path,default=ROOT/'u8-open.wav')
    a=cli.parse_args()
    print(json.dumps(run_join(a.video7,a.wave7,a.video8,a.wav8,a.output),indent=2))
