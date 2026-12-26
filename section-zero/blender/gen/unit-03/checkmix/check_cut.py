#!/usr/bin/env python3
"""Check the two Direction review files after mux.py. Read only, JSON on stdout.

From the folder containing audio-work and filmwork:
    python3 checkmix/check_cut.py 3 Unit-03-review.mp4 Units-01-03-review.mp4
    python3 checkmix/check_cut.py 4 Unit-04-review.mp4 Units-01-04-review.mp4

Requires FFmpeg, FFprobe and NumPy. This test compares the decoded pictures
and the encoded sound with the frozen sources, then checks joins against the
continuous master. Separate from the coded-image checks in mux.py.
"""
from pathlib import Path
import argparse, hashlib, json, subprocess
import numpy as np

COUNTS = {2:4104, 3:4084, 4:1962}
AUDIO = {
    'Unit-03.m4a': '0b5a6290efbade72b77706bf5d5fea827919434b1ed896a3083fbf2365c723df',
    'Unit-04.m4a': '2702e8b4891e08aba321f92305c65837a91360e547e56e566e3cb7cc17ddf237',
    'Units-01-03.m4a': 'ca55a0a24bd88e8359057009071d0a7ea92fd5a9c1d60f9f45173b5e2e0bc8d2',
    'Units-01-04.m4a': '5729dde538d6e7ccd913ffbdaec4a8a8ea8b8c59a755c4ecc7170df9953fdff9'
}
MASTER = {3:'0b83fb8d7573d57a640b9ad3155a036adba50255eb32584dba791775c43580f5',
          4:'e2453fcbc0baae922ee54f3f36927036caa5b9694b0c3ca0ef498f8f5f1c98fb'}
OPENING = '976a684b326b0de8e7ea2dbb767e7947bc35ad762aff7f68b9616b9db4f4a8e3'

def must(condition, detail):
    if not condition:
        raise ValueError(detail)

def sha(p):
    with p.open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()

def ff(path, *out, start=None):
    seek=[] if start is None else ['-ss',f'{start/30:.9f}']
    return subprocess.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-threads','2',
                                  *seek,'-i',path,*out,'-'])

def packet_sha(path, kind):
    return ff(path,'-map',f'0:{kind}:0','-c','copy','-f','hash','-hash','sha256').decode().strip().split('=')[-1]

def report_streams(path,n,mix):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
    must(len(info)==2,path)
    v,=[x for x in info if x['codec_type']=='video']
    a,=[x for x in info if x['codec_type']=='audio']
    for stream,expected in [(v,dict(codec_name='h264',width=1280,height=720,pix_fmt='yuv420p',avg_frame_rate='30/1',
                                     start_pts=0,time_base='1/15360',duration_ts=n*512,nb_frames=str(n))),
                             (a,dict(codec_name='aac',sample_rate='48000',channels=2,start_pts=0,
                                     time_base='1/48000',duration_ts=n*1600))]:
        for k,exp in expected.items():
            must(stream.get(k)==exp,(path,k,stream.get(k),exp))
    sound=packet_sha(path,'a')
    must(sound==AUDIO[mix],('Audio differs from '+mix,path))
    return dict(filename=path.name,bytes=path.stat().st_size,sha256=sha(path),frames=n,seconds=n/30,
                audio_frames_per_channel=1600*n,source_mix=mix,aac_sha256=sound,
                colour=[v.get(x) for x in ('color_space','color_transfer','color_primaries')])

def decoded_crc(path,n,start=None):
    limit=[] if start is None else ['-frames:v','1']
    data=ff(path,'-map','0:v:0','-an','-c:v','rawvideo','-threads:v','1','-fps_mode','passthrough',
            *limit,'-f','framecrc',start=start)
    rows=[s.split(b',') for s in data.splitlines() if not s.startswith(b'#')]
    must(len(rows)==n,(path,len(rows),n,start))
    for i,row in enumerate(rows):
        must(int(row[4])==1382400,(path,i,'decoded frame dimensions'))
        if start is None:
            must((int(row[2]),int(row[3]))==(i,1),(path,i,'discontinuous decoded frames'))
    return [s[5].strip() for s in rows]

def compare(name,x,y):
    must(len(x)==len(y),name)
    for k,(a,b) in enumerate(zip(x,y),1):
        must(a==b,(name,'decoded frame mismatch',k))

def audio_window(path,cut):
    # 1 s of preroll gives the decoder room to settle after an AAC seek.
    buf=ff(path,'-map','0:a:0','-t','1.1','-f','f32le',start=cut-30)
    samples=np.frombuffer(buf,dtype='<f4').reshape(-1,2)[43200:52800]
    must(len(samples)==9600,(path,cut,len(samples)))
    return samples.astype(float)

def seam(movie,flac,cut):
    x,y=[audio_window(p,cut) for p in (movie,flac)]
    corr=float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()))
    must(corr>.995,('Audio alignment',cut,corr))
    diff=np.abs(np.diff(x.mean(axis=1)))
    rms=lambda p: round(float(10*np.log10(np.mean(p*p)+1e-15)),3)
    return dict(after_frame=cut,seconds=cut/30,sample_index=cut*1600,correlation_to_master=round(corr,8),
                rms_dbfs_100ms=[rms(x[:4800]),rms(x[4800:])],
                mono_step=float(diff[4799]),mono_p999_step=float(np.percentile(np.delete(diff,4799),99.9)))

def check(unit,solo,joined,root,pictures=None):
    assets=root/'audio-work'
    work=root/'filmwork'
    cuts=[1356,4104,8188][:unit-1]
    n=cuts[-1]+COUNTS[unit]
    master=work/f'Mix-01-0{unit}.flac'
    opening=assets/'Opening-picture.mp4'
    if pictures is None:
        pictures=[work/'export'/f'Picture-0{i}.mp4' for i in range(3,unit+1)]
    must(len(pictures)==unit-2,'Supply each picture from Unit 3 through the requested unit')
    must(packet_sha(opening,'v')==OPENING,'Incorrect opening stream')
    must(sha(master)==MASTER[unit],'Unexpected unfaded FLAC')
    proof=dict(unit=unit,opening_video_packets_sha256=OPENING,master_sha256=MASTER[unit],
               solo=report_streams(solo,COUNTS[unit],f'Unit-0{unit}.m4a'),
               joined=report_streams(joined,n,f'Units-01-0{unit}.m4a'))
    proof['seams']=[seam(joined,master,cut) for cut in cuts]
    ref=[]
    for i,src in enumerate([opening,*pictures],2):
        ref.extend(decoded_crc(src,COUNTS[i]))
    compare('solo vs picture',ref[cuts[-1]:],decoded_crc(solo,COUNTS[unit]))
    compare('joined vs inputs',ref,decoded_crc(joined,n))
    seek=sorted({0,n-1,*[f for c in cuts for f in (c-1,c,c+1)]})
    for f in seek:
        compare(f'seek to frame {f+1}',ref[f:f+1],decoded_crc(joined,1,start=f))
    proof.update(decoded_frame_crc_matches={'solo':COUNTS[unit],'joined':n,'opening':4104},join_seek_frames_1_based=[f+1 for f in seek])
    return proof

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('unit',type=int,choices=[3,4])
    p.add_argument('solo',type=Path)
    p.add_argument('joined',type=Path)
    p.add_argument('--root',type=Path,default=Path.cwd())
    p.add_argument('--pictures',nargs='+',type=Path,help='Alternative source picture paths from Unit 3 onward')
    print(json.dumps(check(**vars(p.parse_args())),indent=2))
