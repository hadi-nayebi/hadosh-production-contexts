"""Check source preservation, video timing and the audio seams in the actual export."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.signal import correlate

from assemble_recut import BASE, PLAN, FPS, RATE, native, new_time, original_time
from continue_direction import pcm

def strings(args):
    return subprocess.check_output(args,text=True)

def streams(media):
    return json.loads(strings(['ffprobe','-v','error','-show_streams','-of','json',str(media)]))['streams']

def packets(media,kind):
    return json.loads(strings(['ffprobe','-v','error','-select_streams',kind,'-show_packets','-show_entries',
                   'packet=pts,data_hash','-show_data_hash','md5','-of','json',str(media)]))['packets']

def frames(media, t, n):
    cmd=['ffmpeg','-v','error','-nostdin','-ss',str(t),'-i',str(media),'-map','0:v:0','-an',
         '-frames:v',str(n),'-pix_fmt','yuv420p','-f','framemd5','-']
    return [line.rsplit(',',1)[1].strip() for line in strings(cmd).splitlines()
                 if not line.startswith('#')]

def aud(media,t,dt):
    raw=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-ss',str(t),'-i',str(media),
          '-t',str(dt),'-vn','-ar',str(RATE),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,dtype='<f4').reshape(-1,2)

def seam_samples(media,boundaries):
    out={}
    for label,t in boundaries.items():
        sample=aud(media,t-.12,.24)
        peak=float(np.max(np.abs(sample)))
        rms=float(np.sqrt(np.mean(sample*sample)))
        out[label]={'peak':round(peak,5),'rms':round(rms,5)}
        assert peak<.95 and rms>.00005,(label,peak,rms)
    return out

def voice_at_cues(media):
    report={}
    padding=.10
    for n in (188,89,90,91,92,93):
        q=PLAN[str(n)]
        start=q['source_start']+.27
        dt=min(2.6,q['source_end']-start-.10)
        onset=2.1 if n==93 else q['voice_start']
        expected=new_time(n)+onset+.27
        raw=pcm(native(n),start,start+dt).mean(axis=1)[::6]
        heard=aud(media,expected-padding,dt+2*padding).mean(axis=1)[::6]
        delay=int(np.argmax(correlate(heard,raw,mode='valid',method='fft')))
        score=float(np.corrcoef(heard[delay:delay+len(raw)],raw)[0,1])
        error=round(delay/(RATE/6)-padding,4)
        assert score>.58 and abs(error)<.075,(n,score,error)
        report[str(n)]={'native_match':round(score,3),'offset_seconds':error}
    return report

def hashfile(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def run(prior,new):
    subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(new),
         '-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    end=BASE/FPS+sum(q['seconds'] for q in PLAN.values())
    v,a=streams(new)
    assert v['width']==1280 and v['height']==720 and v['r_frame_rate']=='30/1'
    assert int(v['nb_frames'])==round(end*30)
    assert abs(float(a['duration'])-end)<.03
    assert sorted(int(q['pts']) for q in packets(new,'v:0'))==list(range(0,512*round(end*30),512))
    equal=frames(prior,0.,BASE)==frames(new,0.,BASE)
    assert equal
    copies={}
    for start,stop in [(76,82),(84,86),(88,89)]:
        t=original_time(start)
        n=round((original_time(stop)-t)*FPS)
        assert frames(prior,t,n)==frames(new,new_time(start),n),(start,stop)
        copies[str(start)]=n
    p0=packets(prior,'a:0')
    p1=packets(new,'a:0')
    prefix=0
    for x,y in zip(p0,p1):
        if x['data_hash']!=y['data_hash']:
            break
        prefix+=1
    expect=int(np.floor((original_time(89)-.16)*RATE/1024))+1
    assert prefix==expect,(prefix,expect)
    seams=seam_samples(new,{'original_to_recut':new_time(74),
                    'wood_insert':new_time(188),'crt':new_time(92),'room':new_time(93)})
    return {'decode':'passed','computer_seconds':end,'full_film_end':end+9137/30,
       'prefix_pixel_identical_frames':BASE,'additional_copied_spans':copies,
       'prefix_identical_aac_packets':prefix,'audio_seams':seams,
       'encoded_voice_checks':voice_at_cues(new),
       'full_clock':{
           k:round(new_time(int(k))+9137/30,3) for k in PLAN},
       'sha256':hashfile(new)}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prior',type=Path)
    parser.add_argument('new',type=Path)
    args=parser.parse_args()
    answer=run(args.prior,args.new)
    Path(__file__).with_name('verification.json').write_text(json.dumps(answer,indent=2)+'\n')
    print(json.dumps(answer,indent=2))
