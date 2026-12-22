#!/usr/bin/env python3
"""Assemble the R4 review and matching Unit 5 export without recompressing any picture.
Run python join/assemble.py silent.mp4 Unit5.wav deliverables/ [--opening path/to/R4.mp4]
Requires ffmpeg, ffprobe and numpy. The review input is a constant-rate, closed-GOP
1280x720 30 fps video encoded with libx264 -preset fast -crf 15 -vf setsar=0
-pix_fmt yuv420p -video_track_timescale 15360, and 48 kHz stereo WAV.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, tempfile, time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import numpy as np

R4_HASH='2168d309dda4ec741377d5632210089574bac312061f7394566d0f3f55494a3d'
R4_N=10125
R4_S=R4_N*1600
PHASE=R4_S%1024
PADDING=(-R4_S)%1024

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
    # R4 changes picture parameter sets after the first unit. Inject the
    # Unit 5 parameter sets on IDRs even if the initial R4 header matches.
    # Only compressed-packet headers are restored, never image samples.
    raw5=tmp/'video.mp4'
    ff('-i',raw,'-map','0:v:0','-c:v','copy','-bsf:v','h264_mp4toannexb',
       '-video_track_timescale',15360,'-movie_timescale',48000,raw5)
    local(opening,'opening.mp4')
    bridge=tmp/'bridge.m4a'
    prefix=tmp/'prefix.m4a'
    flags=('-movie_timescale',48000,'-avoid_negative_ts','disabled')
    output_flags=('-c','copy','-video_track_timescale',15360,*flags,'-movflags','+faststart')
    # The old AAC stream ends with 320 real frames followed by 704 samples
    # of encoder padding. Place U5 on the same sample grid by offsetting its
    # AAC encoder by 320 zero frames, and use only complete packets in the join.
    ff('-i',voice,'-map','0:a:0','-af',f'adelay={PHASE}S:all=1','-c:a','aac',
       '-aac_pns','0','-b:a','256k',*flags,bridge)
    ff('-i',opening,'-map','0:a:0','-c:a','copy',*flags,prefix)
    (tmp/'v.list').write_text("ffconcat version 1.0\nfile 'opening.mp4'\nfile 'video.mp4'\n")
    (tmp/'a.list').write_text("ffconcat version 1.0\nfile 'prefix.m4a'\n"
        f"duration {(R4_S+PADDING)/48000:.6f}\nfile 'bridge.m4a'\ninpoint {1024/48000:.6f}\n")
    single=tmp/'Unit5.mp4'
    joined=tmp/'Joined.mp4'
    ff('-copyts','-i',raw5,'-itsoffset',f'{-PHASE/48000:.6f}','-i',bridge,
       '-map','0:v:0','-map','1:a:0',*output_flags,single)
    ff('-copyts','-f','concat','-auto_convert','0','-safe','0','-i',tmp/'v.list',
       '-f','concat','-safe','0','-i',tmp/'a.list','-map','0:v:0','-map','1:a:0',*output_flags,joined)
    for p,frames in ((joined,R4_N+n),(single,n)):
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
    check((len(original),len(u))==(R4_N,n), 'Unexpected decoded lengths')
    check(u==export, 'Standalone differs from input video')
    check(original==combined[:R4_N], 'Opening frames changed')
    check(u==combined[R4_N:], 'Unit 5 frames changed')
    return dict(method='Per-frame Murmur3 on every decoded YUV420p frame plus continuous PTS and DTS checks',
                opening_matches=len(original),unit_matches=n,joined_matches=len(combined),
                boundary_hashes=[v.hex() for v in combined[R4_N-1:R4_N+1]])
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
    check(v1==v2 and v3==v0+shifted(v1,512*R4_N),'AVC packet data or timestamps changed')
    check(a0==a3[:len(a0)],'Opening AAC packets changed')
    check(a2[2][0]==PADDING and shifted(a2[2:],R4_S)==a3[len(a0):],'Unit AAC packet mismatch')
    return dict(method='SHA-256 of each R4 packet payload and each Unit 5 packet after in-band SPS/PPS insertion, PTS and DTS comparison, no picture re-encoding',
                original_video=len(v0),original_aac=len(a0),suffix_video=len(v1),suffix_aac=len(a2)-2,
                aac_seam_sample=R4_S+PADDING,unit_video_idr_at=R4_N+1)
def pcm(p, length=None):
    cap=[] if length is None else ['-af',f'atrim=end_sample={length}']
    data=ff('-i',p,'-map','0:a:0',*cap,'-f','f32le','-')
    x=np.frombuffer(data,dtype='<f4').reshape(-1,2)
    check(length is None or len(x)==length,f'{p.name} short audio')
    return x
def compareaudio(src,voice,standalone,joined,n):
    actual=pcm(joined, R4_S+1600*n)
    old=pcm(src)
    check(len(old)>=R4_S,'R4 audio too short')
    digest=lambda a:hashlib.sha256(a).hexdigest()
    check(digest(actual[:R4_S])==digest(old[:R4_S]),'Opening audio changed')
    u=pcm(standalone,n*1600)
    suffix=actual[R4_S:]
    error=np.abs(suffix-u)
    peak=float(error.max())
    active_error=float(error[PADDING:].max())
    check(peak<0.5/32768 and active_error==0,
          'AAC seam exceeds half a 16-bit level or suffix differs after padding. Ensure a 40ms silent U5 lead.')
    check(digest(actual[:len(old)])==digest(old),'Decoded prefix differed including AAC end padding')
    return dict(verified_stereo_sample_frames=R4_S,opening_f32le_sha256=digest(old[:R4_S]),
                decoded_padding_match=len(old)-R4_S,unit_max_delta_0_to_704=peak,
                unit_max_delta_after_704=active_error,exact_unit_stereo_sample_frames=len(u)-PADDING,
                unit_pcm_input_frames=n*1600,one_frame_samples=1600,
                seam_max_step=float(np.max(np.abs(np.diff(actual[R4_S-2:R4_S+2],axis=0)))))
def main():
    p=argparse.ArgumentParser(description='Verified lossless H.264 join for the R4 Direction opening')
    for k in ('silent','wave','output'):p.add_argument(k,type=Path)
    p.add_argument('--opening',type=Path,default=Path(__file__).resolve().parent.parent/'sources/R4.mp4')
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
    check(report['opening_sha256']==R4_HASH,'Wrong R4 opening')
    v4,n4=video(o)
    v,n=video(a.silent)
    check(n4==R4_N, 'Unexpected R4 duration')
    validate_audio(a.wave,n*1600)
    lead=pcm(a.wave,1920)
    check(np.isfinite(lead).all() and np.max(abs(lead[:PADDING]))<1e-5, 'Expected a quiet 40 ms lead')
    report['source']={'video_sha256':filehash(a.silent),'wav_sha256':filehash(a.wave),
                      'unit_frames':n,'unit_seconds':n/30,'joined_seconds':(n+R4_N)/30}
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
        for name in ['Unit5.mp4','Joined.mp4','QA.json']:os.replace(tmp/name,a.output/name)
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
