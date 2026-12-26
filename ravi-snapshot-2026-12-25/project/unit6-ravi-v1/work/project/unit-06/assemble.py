from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, tempfile, time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import numpy as np

import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from production import load
SPEC=load()
prefix_HASH=SPEC['prefix_sha256']
prefix_N=SPEC["frames"]-SPEC["units"][-1]["frames"]
prefix_S=prefix_N*1600
PHASE=prefix_S%1024
PADDING=(-prefix_S)%1024

def check(ok, reason):
    if not ok: raise ValueError(reason)
def now():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')
def filehash(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def run(command, *args):
    return subprocess.check_output([command,*map(str,args)])
def ff(*args):
    return run('ffmpeg','-hide_banner','-nostdin','-y','-v','error','-xerror',*args)
def probe(path,*opts):
    return json.loads(run('ffprobe','-v','error',*opts,'-of','json',path))
def streams(path):
    return {s['codec_type']:s for s in probe(path,'-show_streams','-show_data_hash','sha256')['streams']}
def video(path):
    s=streams(path)['video']
    for k,expected in dict(codec_name='h264',width=1280,height=720,pix_fmt='yuv420p',
        r_frame_rate='30/1',avg_frame_rate='30/1',time_base='1/15360',start_pts=0,has_b_frames=2).items():
        check(s[k]==expected,f'{path.name} expected {k}={expected}, received {s[k]}')
    n=int(s['nb_frames'])
    check(n>0 and int(s['duration_ts'])==n*512, 'Input duration/clock mismatch')
    return s,n
def validate_audio(p,num_samples):
    a=streams(p)['audio']
    check((int(a['sample_rate']),a['channels'],a['time_base'],int(a['duration_ts']))==
          (48000,2,'1/48000',num_samples),
          f'{p.name} requires 48 kHz stereo with {num_samples} samples per channel. Found {a.get("duration_ts")}')
    return a
def encode(raw, voice, opening, tmp, n):
    def local(path,name):
        dest=tmp/name
        try: dest.symlink_to(path.resolve())
        except OSError: shutil.copyfile(path,dest)
        return dest
    # prefix changes picture parameter sets after the first unit. Inject the
    # Unit 6 parameter sets on IDRs even if the initial prefix header matches.
    # Only compressed-packet headers are restored, never image samples.
    raw5=tmp/'video.mp4'
    ff('-i',raw,'-map','0:v:0','-c:v','copy','-bsf:v','h264_mp4toannexb',
       '-video_track_timescale',15360,'-movie_timescale',48000,raw5)
    local(opening,'opening.mp4')
    bridge=tmp/'bridge.m4a'
    prefix=tmp/'prefix.m4a'
    flags=('-movie_timescale',48000,'-avoid_negative_ts','disabled')
    output_flags=('-c','copy','-video_track_timescale',15360,*flags,'-movflags','+faststart')
    # Cut 10 ends exactly on a complete AAC packet. Skip the new encoder priming.
    check(PHASE==0, 'This join requires an AAC packet boundary')
    ff('-i',voice,'-map','0:a:0','-af',f'adelay={PHASE}S:all=1','-c:a','aac',
       '-aac_pns','0','-b:a','256k',*flags,bridge)
    ff('-i',opening,'-map','0:a:0','-c:a','copy',*flags,prefix)
    (tmp/'v.list').write_text("ffconcat version 1.0\nfile 'opening.mp4'\nfile 'video.mp4'\n")
    (tmp/'a.list').write_text("ffconcat version 1.0\nfile 'prefix.m4a'\n"
        f"duration {(prefix_S+PADDING)/48000:.6f}\nfile 'bridge.m4a'\ninpoint 0\n")
    single=tmp/'Unit6.mp4'
    joined=tmp/'Joined.mp4'
    ff('-copyts','-i',raw5,'-itsoffset',f'{-PHASE/48000:.6f}','-i',bridge,
       '-map','0:v:0','-map','1:a:0',*output_flags,single)
    ff('-copyts','-f','concat','-auto_convert','0','-safe','0','-i',tmp/'v.list',
       '-f','concat','-safe','0','-i',tmp/'a.list','-map','0:v:0','-map','1:a:0',*output_flags,joined)
    for p,frames in ((joined,prefix_N+n),(single,n)):
        check(video(p)[1]==frames,f'{p.name} frame count')
        a=validate_audio(p,frames*1600)
        check(a['start_pts']==0 and a['codec_name']=='aac',f'{p.name} AAC offset or format')
    return single,joined
def digestframes(p):
    table=ff('-threads','3','-i',p,'-map','0:v:0','-fps_mode','passthrough',
             '-c:v','rawvideo','-threads','1','-f','framehash','-hash','murmur3','-')
    hashes=[]
    for line in table.splitlines():
        if line.startswith(b'#'): continue
        _,dts,pts,duration,size,digest=line.split(b',')
        check((int(dts),int(pts),int(duration),int(size))==(len(hashes),len(hashes),1,1382400),
              f'{p.name} nonsequential picture {len(hashes)+1}')
        hashes.append(bytes.fromhex(digest.decode().strip()))
    return hashes
def compareframes(src,raw,standalone,joined,n):
    with ThreadPoolExecutor(max_workers=2) as pool:
        original,combined,u,export=list(pool.map(digestframes,(src,joined,raw,standalone)))
    check((len(original),len(u))==(prefix_N,n), 'Unexpected decoded lengths')
    check(u==export, 'Standalone differs from input video')
    check(original==combined[:prefix_N], 'Opening frames changed')
    check(u==combined[prefix_N:], 'Unit 6 frames changed')
    return dict(method='Per-frame Murmur3 on every decoded YUV420p frame plus continuous PTS and DTS checks',
                opening_matches=len(original),unit_matches=n,joined_matches=len(combined),
                boundary_hashes=[v.hex() for v in combined[prefix_N-1:prefix_N+1]])
def packets(p):
    data=probe(p,'-show_packets','-show_entries','packet=stream_index,pts,dts,duration,data_hash',
               '-show_data_hash','sha256')['packets']
    return [[(int(x['pts']),int(x['dts']),x['data_hash']) for x in data if x['stream_index']==i] for i in (0,1)]
def comparepackets(src,raw,standalone,joined):
    v0,a0=packets(src)
    v1,_=packets(raw)
    v2,a2=packets(standalone)
    v3,a3=packets(joined)
    shifted=lambda data,delta:[(p+delta,d+delta,h) for p,d,h in data]
    check(v1==v2 and v3==v0+shifted(v1,512*prefix_N),'AVC packet data or timestamps changed')
    check(a0==a3[:len(a0)],'Opening AAC packets changed')
    check(a2[1][0]==PADDING and shifted(a2[1:],prefix_S)==a3[len(a0):],'Unit AAC packet mismatch')
    return dict(method='SHA-256 of each prefix packet payload and each Unit 6 packet after in-band SPS/PPS insertion, PTS and DTS comparison, no picture re-encoding',
                original_video=len(v0),original_aac=len(a0),suffix_video=len(v1),suffix_aac=len(a2)-1,
                aac_seam_sample=prefix_S+PADDING,unit_video_idr_at=prefix_N+1)
def pcm(p, length=None):
    cap=[] if length is None else ['-af',f'atrim=end_sample={length}']
    data=ff('-i',p,'-map','0:a:0',*cap,'-f','f32le','-')
    x=np.frombuffer(data,dtype='<f4').reshape(-1,2)
    check(length is None or len(x)==length,f'{p.name} short audio')
    return x
def compareaudio(src,voice,standalone,joined,n):
    actual=pcm(joined, prefix_S+1600*n)
    old=pcm(src)
    check(len(old)>=prefix_S,'prefix audio too short')
    digest=lambda a:hashlib.sha256(a).hexdigest()
    check(digest(actual[:prefix_S])==digest(old[:prefix_S]),'Opening audio changed')
    u=pcm(standalone,n*1600)
    suffix=actual[prefix_S:]
    error=np.abs(suffix-u)
    peak=float(error.max())
    active_error=float(error[1024:].max())
    check(peak<0.5/32768 and active_error==0,
          'AAC seam exceeds half a 16-bit level or suffix differs after padding. Ensure a 40ms silent U6 lead.')
    check(digest(actual[:len(old)])==digest(old),'Decoded prefix differed including AAC end padding')
    return dict(verified_stereo_sample_frames=prefix_S,opening_f32le_sha256=digest(old[:prefix_S]),
                decoded_padding_match=len(old)-prefix_S,unit_max_delta_first_packet=peak,
                unit_max_delta_after_packet=active_error,exact_after_first_packet=len(u)-1024,
                unit_pcm_input_frames=n*1600,one_frame_samples=1600,
                seam_max_step=float(np.max(np.abs(np.diff(actual[prefix_S-2:prefix_S+2],axis=0)))))
def main():
    p=argparse.ArgumentParser(description='Verified lossless H.264 join for the prefix Direction opening')
    for k in ('silent','wave','output'):p.add_argument(k,type=Path)
    p.add_argument('--opening',type=Path,default=Path(__file__).resolve().parent.parent/'Inputs/Cut10.mp4')
    a=p.parse_args()
    start=time.monotonic()
    report={'start_utc':now(),'ffmpeg':run('ffmpeg','-version').splitlines()[0].decode(),'seconds':{}}
    prev=start
    def step(what):
        nonlocal prev
        cur=time.monotonic()
        report['seconds'][what]=round(cur-prev,3)
        print(now(),what,round(cur-prev,3),flush=True)
        prev=cur
    o=a.opening
    report['opening_sha256']=filehash(o)
    check(report['opening_sha256']==prefix_HASH,'Wrong prefix opening')
    v4,n4=video(o)
    v,n=video(a.silent)
    check(n4==prefix_N and n==SPEC['units'][-1]['frames'], 'Unexpected prefix duration')
    validate_audio(a.wave,n*1600)
    lead=pcm(a.wave,1920)
    check(np.isfinite(lead).all() and np.max(abs(lead))<1e-5, 'Expected a quiet 40 ms lead')
    report['source']={'video_sha256':filehash(a.silent),'wav_sha256':filehash(a.wave),
                      'unit_frames':n,'unit_seconds':n/30,'joined_seconds':(n+prefix_N)/30}
    step('inputs')
    a.output.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=a.output,prefix='verify-') as base:
        tmp=Path(base).resolve()
        standalone,joined=encode(a.silent,a.wave,o,tmp,n)
        step('assemble')
        report['packet_checks']=comparepackets(o,tmp/'video.mp4',standalone,joined)
        step('packet_checks')
        report['audio_checks']=compareaudio(o,a.wave,standalone,joined,n)
        step('audio_checks')
        report['frame_checks']=compareframes(o,a.silent,standalone,joined,n)
        step('frame_checks')
        report['outputs']={p.name:{'sha256':filehash(p),'size_bytes':p.stat().st_size} for p in (standalone,joined)}
        report['end_utc']=now()
        report['elapsed_seconds']=round(time.monotonic()-start,3)
        (tmp/'QA.json').write_text(json.dumps(report,indent=2)+'\n')
        for name in ['Unit6.mp4','Joined.mp4','QA.json']:os.replace(tmp/name,a.output/name)
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
