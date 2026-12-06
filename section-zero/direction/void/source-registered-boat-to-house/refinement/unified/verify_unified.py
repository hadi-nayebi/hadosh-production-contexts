"""Verify the encoded reference, preserved media, cue timings, and camera geometry."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from make import AUDIO_T, CUT, CUT_FRAME, PREFIX_AAC, RATE, words
import numpy as np

D=Path(__file__).resolve().parent
PLAN=json.loads((D/'timeline.json').read_text())

def ffprobe(path,*args):
    return json.loads(subprocess.check_output(['ffprobe','-v','error',*args,'-of','json',path]))

def packets(path,stream):
    return ffprobe(path,'-select_streams',stream,'-show_packets','-show_entries',
                   'packet=pts,dts,duration,data_hash','-show_data_hash','sha256')['packets']

def timeline(encoded):
    d=ffprobe(encoded,'-show_streams')['streams']
    expected=CUT+sum(v['seconds'] for v in PLAN.values())
    assert len(d)==2 and d[0]['codec_type']=='video' and d[1]['codec_type']=='audio',d
    assert d[0]['width']==1280 and d[0]['height']==720 and d[0]['r_frame_rate']=='30/1'
    assert int(d[0]['nb_frames'])==round(expected*30),(expected,d[0])
    assert d[1]['sample_rate']==str(RATE) and d[1]['channels']==2,d[1]
    assert abs(float(d[1]['duration'])-expected)<.03,(expected,d[1]['duration'])
    return expected,d

def decode(encoded):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',encoded,'-map','0:v:0','-map','0:a:0',
                    '-f','null','-'],check=True)

def audio(encoded,t,n):
    cmd=['ffmpeg','-v','error','-nostdin','-ss',str(t),'-i',encoded,'-t',str(n),
         '-vn','-ar',str(RATE),'-ac','2','-f','f32le','-']
    return np.frombuffer(subprocess.check_output(cmd),dtype='<f4').reshape(-1,2)

def level(a):
    return round(float(20*np.log10(max(1e-7,np.sqrt(np.mean(a*a))))),2)

def geometry():
    import set3d
    b=set3d.Mesh()
    center,front=set3d.crt(b)
    path=set3d.storyboard(center,front,15.2)
    points=np.array([path(t)[0] for t in np.linspace(0,15.1666,456)])
    previous=points[:-1]
    frame=np.where((previous[:,1]<5.28)&(points[1:,1]>=5.28))[0]
    assert len(frame)==1,frame
    x,y,z=points[1+frame[0]]
    assert abs(x)<1.48 and 1.23<z<3.83,(x,y,z)
    return {'sill_crossing_s':round(float((frame[0]+1)/30),3),
            'sill_camera_xyz':np.round([x,y,z],3).tolist(),'end_camera_xyz':np.round(points[-1],3).tolist()}

def compare_audio(encoded, prior, expected):
    prior_a=packets(prior,'a:0')
    actual_a=packets(encoded,'a:0')
    # The output rather than the independent encoded suffix is compared.
    common=sum(x['data_hash']==y['data_hash'] for x,y in zip(prior_a[:PREFIX_AAC],actual_a[:PREFIX_AAC]))
    assert common>=PREFIX_AAC-1,(common,PREFIX_AAC)
    q=audio(encoded,AUDIO_T,expected-AUDIO_T)
    final=audio(encoded,expected-.61,.56)
    assert np.max(np.abs(q))<.98
    return {'prefix_identical_aac_packets':common,
            'new_mix_peak_dbfs':round(float(20*np.log10(np.max(np.abs(q)))),2),
            'final_pause_bed_rms_dbfs':level(final)}

def compare_pictures(encoded,prior):
    a=packets(prior,'v:0')
    b=packets(encoded,'v:0')
    prefix=sum(x['data_hash']==y['data_hash'] for x,y in zip(a[:CUT_FRAME],b[:CUT_FRAME]))
    assert prefix>=CUT_FRAME-30,prefix
    def decoded_hashes(path):
        cmd=['ffmpeg','-nostdin','-v','error','-i',path,'-map','0:v:0','-frames:v',
             str(CUT_FRAME),'-an','-pix_fmt','yuv420p','-f','framemd5','-']
        rows=subprocess.check_output(cmd,text=True).splitlines()
        return [line.split(',')[-1].strip() for line in rows if not line.startswith('#')]
    exact=decoded_hashes(prior)==decoded_hashes(encoded)
    assert exact, 'preserved visual frames differ' 
    pts=sorted(int(x['pts']) for x in b)
    assert pts==list(range(0,512*len(b),512))
    return {'prefix_identical_h264_packets':prefix,'prefix_exact_decoded_frames':CUT_FRAME,'continuous_30fps_picture_packets':len(b)}

def sentence_affinities():
    a=json.loads((D/'encoded-speech.json').read_text())
    from difflib import SequenceMatcher
    q={}
    for k, v in a.items():
        target=[words(w) for w in PLAN[k]['line'].split()]
        heard=[words(w['word']) for w in v]
        q[k]={'ordered_word_match':round(SequenceMatcher(None,target,heard,autojunk=False).ratio(),3),
              'recognized':' '.join(w['word'] for w in v)}
    return q

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('encoded')
    parser.add_argument('prior')
    parser.add_argument('--output',default='verification.json')
    a=parser.parse_args()
    length,info=timeline(a.encoded)
    decode(a.encoded)
    answer={'computer_seconds':length,'full_clock_origin':9137/30,'full_clock_end':length+9137/30,
            'first_revised_frame':CUT_FRAME,'decode':'passed',
            'video':compare_pictures(a.encoded,a.prior),'audio':compare_audio(a.encoded,a.prior,length),
            'camera':geometry(),'speech':sentence_affinities(),
            'sha256':hashlib.file_digest(Path(a.encoded).open('rb'),'sha256').hexdigest()}
    Path(a.output).write_text(json.dumps(answer,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in answer.items() if k!='speech'},indent=2))
