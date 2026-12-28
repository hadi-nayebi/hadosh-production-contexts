"""Timed production-path checks on a disposable scene. No uploads or retained footage."""
import json
import os
import subprocess as sp
import sys
import time
import wave
import numpy as np

from assemble09 import picture, exact_picture, movie, mux
from cumulative_audio import check_clock
from prepare_through08 import frames
from render_stamp09 import interval
from review09 import bitrate, encode_phone, compare

def packets(path):
    cmd=['ffprobe','-v','error','-select_streams','a:0','-show_packets',
         '-show_entries','packet=pts,dts,duration,size,data_hash','-show_data_hash','sha256',
         '-of','json',str(path)]
    records=json.loads(sp.check_output(cmd))['packets']
    assert records and all('data_hash' in r for r in records)
    return records

def image_changes(path,count):
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2',
                          '-i',str(path),'-map','0:v:0','-an','-vf','scale=412:232,format=gray',
                          '-fps_mode','passthrough','-f','rawvideo','-'])
    a=np.frombuffer(data,dtype=np.uint8).reshape(count,232,412)
    assert a.std(axis=(1,2)).min()>1.5 and a.max(axis=(1,2)).min()>75
    change=np.abs(np.diff(a.astype(np.int16),axis=0)).mean(axis=(1,2))
    return int(change.argmax())+1,float(change.max())

def window(dest,label,first,last,full_count):
    cache=dest/label
    n=last-first+1
    assert 135<n<=405 and last<=full_count
    env=dict(os.environ,SIZE='100',SAMPLES='4',GLOW='1',THREADS='3')
    cmd=[sys.executable,'batch09.py',str(cache),str(first),str(last)]
    started=time.monotonic()
    try:
        sp.run(cmd,check=True,cwd=dest,env=env)
    except sp.CalledProcessError:
        log=cache/'blender.log'
        if log.exists():print(log.read_text()[-1000:],flush=True)
        raise
    batch=time.monotonic()-started
    settings=json.loads((cache/'render-inputs.json').read_text())['settings']
    assert settings=={'GLOW':1,'SIZE':100,'SAMPLES':4}
    clips=sorted(cache.glob('[0-9][0-9][0-9][0-9][0-9].mp4'))
    assert len(clips)==(n+134)//135
    expected=[]
    for index,clip in enumerate(clips):
        left=first+135*index
        right=min(last,left+134)
        assert int(clip.stem)==left
        interval(clip,left,right)
        movie(clip,right-left+1,False)
        expected.extend(frames(clip))
    before=[c.stat().st_mtime_ns for c in clips]
    retry=sp.check_output(cmd,cwd=dest,env=env,text=True)
    assert 'Cycles' not in retry and before==[c.stat().st_mtime_ns for c in clips]
    joined=cache/'picture.mp4'
    picture(clips,cache/'segments.txt',joined)
    movie(joined,n,False)
    assert frames(joined)==expected and len(expected)==n
    # Rebuild the last five seconds through the exact range editor.
    if last==full_count:
        tail=cache/'tail.mp4'
        exact_picture([(joined,n-150,n)],tail)
        assert frames(tail)==expected[-150:]
        print('Last 150 picture samples matched after extraction.',flush=True)

    # Exercise AAC trimming and packet preservation with a temporary test signal.
    pcm=cache/'signal.wav'
    data=np.zeros((n*1600,2),dtype='<i2')
    data[::1600,0]=7000
    data[799::1600,1]=-5000
    with wave.open(str(pcm),'wb') as handle:
        handle.setparams((2,2,48000,0,'NONE',''))
        handle.writeframes(data.tobytes())
    master=cache/'test.mp4'
    mux(joined,pcm,master)
    movie(master,n)
    check_clock(master,n*1600)
    assert frames(master)==expected
    # Model the existing full review limit with a 320 kbps stereo track.
    total=22106+full_count
    rate=bitrate(total,round(320000*total/(8*30)))
    phone=cache/'test-phone.mp4'
    encode_phone(master,phone,cache,rate)
    movie(phone,n)
    check_clock(phone,n*1600)
    assert packets(master)==packets(phone)
    report=compare(master,phone,n)
    worst,change=image_changes(phone,n)
    print('MOTION09',json.dumps(dict(window=label,start=first,end=last,frames=n,
          seconds=round(batch,3),elapsed=round(time.monotonic()-started,3),
          bytes=sum(c.stat().st_size for c in clips),phone_bytes=phone.stat().st_size,
          video_bps=rate,mean_ssim=round(report['mean_luma_ssim'],6),
          inspect_low_ssim=first-1+report['inspect_frames_1_based'][0][0],
          inspect_largest_change=first+worst,mean_pixel_change=round(change,3),
          aac_samples=n*1600,scene_frames=full_count)),flush=True)

def exercise(dest,at,full_count):
    first=round(at(135))
    window(dest,'first-transfer',first,max(first+147,round(at(311))),full_count)
    # Cover the four named sources, changing evidence and the approach to the chat frame.
    first=round(at(1023))
    window(dest,'sources',first,max(first+147,round(at(1198))),full_count)
    first=round(at(1428))
    window(dest,'training',first,max(first+147,round(at(1612))),full_count)
    # Time the actual calibrated handoff, including both calculator operations.
    window(dest,'arithmetic',round(at(1892)),round(at(2062)),full_count)
    window(dest,'approach',full_count-156,full_count,full_count)
