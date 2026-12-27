#!/usr/bin/env python3
"""Decode a five-frame seam and compare real final/initial picture and sound."""
from pathlib import Path
import argparse, subprocess as sp, tempfile, json, hashlib
from fractions import Fraction
import numpy as np

here=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('after',type=Path)
p.add_argument('--before',type=Path,default=here/'Unit-06-R6-review.mp4')
p.add_argument('-o','--out',type=Path,required=True)
p.add_argument('--join',type=Path,help='Optional already joined movie for a decoded seam match')
args=p.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
if args.before==here/'Unit-06-R6-review.mp4':
    assert hashlib.sha256(args.before.read_bytes()).hexdigest()=='fa66fd95f5d14f9a2509afc9a472c128a77ca2d328f99cb7f40fab041c70c4d6'

def info(file):
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',file]))['streams']
    v,=[s for s in streams if s['codec_type']=='video']
    a,=[s for s in streams if s['codec_type']=='audio']
    n=int(v['nb_frames']); assert n>=3
    assert [v['width'],v['height'],v['avg_frame_rate'],int(a['sample_rate']),a['channels']]==[1280,720,'30/1',48000,2]
    for track in [v,a]:
        assert int(track['start_pts'])==0
        assert Fraction(track['time_base'])*int(track['duration_ts'])==Fraction(n,30)
    return n

def decode(file,frame,args):
    return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-filter_threads','1','-threads','1','-ss',f'{frame/30:.9f}','-i',file,*args,'-threads','1','-'])

def visual(file,frame,count):
    b=decode(file,frame,['-map','0:v:0','-frames:v',str(count),'-pix_fmt','rgb24','-f','rawvideo'])
    return np.frombuffer(b,np.uint8).reshape(count,720,1280,3)
def pcm(file,frame,count):
    end=count*1600
    b=decode(file,frame,['-map','0:a:0','-af',f'atrim=end_sample={end}','-f','s16le'])
    return np.frombuffer(b,'<i2').reshape(end,2).astype(np.int32)

n,m=info(args.before),info(args.after)
edge=np.concatenate([visual(args.before,n-2,2),visual(args.after,0,3)])
a,b=pcm(args.before,n-3,3),pcm(args.after,0,3)
def rms(x): return round(float(20*np.log10(1e-9+np.sqrt((x.astype(float)**2).mean())/32768.)),2)
def diffs(x,y):
    d=np.abs(x.astype(np.int16)-y)
    return {'mean_abs_rgb_error':round(float(d.mean()),5),'max_abs_channel_error':int(d.max()),'over_20_fraction':round(float((d>20).mean()),6),
            'over_60_fraction':round(float((d>60).mean()),6),'identical':bool(np.array_equal(x,y))}
report={'prefix':args.before.name,'prefix_frames':n,'following':args.after.name,'following_frames':m,'cut_seconds':n/30.,
        'within_before':diffs(edge[0],edge[1]),'seam':diffs(edge[1],edge[2]),'within_after':diffs(edge[2],edge[3]),
        'sample_frames_per_picture':1600,'prefix_last_100ms_dbfs':rms(a),'following_first_100ms_dbfs':rms(b),
        'cut_jump_s16':int(abs(a[-1]-b[0]).max()),'silent_join':max(rms(a),rms(b))<-65}
if args.join:
    assert info(args.join)==n+m
    proof=visual(args.join,n-2,5)
    report['decoded_join_five_frames']=diffs(edge,proof)
    c=pcm(args.join,n-3,6)
    report['decoded_join_audio_residual_dbfs']=rms(c-np.concatenate([a,b]))
    report['decoded_join_click_s16']=int(abs(c[4800]-c[4799]).max())
with tempfile.TemporaryDirectory(dir=args.out) as tmp:
    spec=['montage','-limit','thread','1','-font','DejaVu-Sans-Mono','-background','#14191e','-fill','white','-pointsize','14']
    for image,k in zip(edge,range(5)):
        file=Path(tmp)/f'{k}.png'
        sp.run(['ffmpeg','-v','error','-xerror','-f','rawvideo','-pix_fmt','rgb24','-video_size','1280x720','-i','-','-threads','1','-frames:v','1',file],input=image.tobytes(),check=True)
        spec.extend(['-label',(f'before f{n+k-1}' if k<2 else f'after f{k-1}'),file])
    sp.run([*spec,'-geometry','384x216+3+4','-tile','5x1','-quality','95',args.out/'join.jpg'],check=True)
(args.out/'seam.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
