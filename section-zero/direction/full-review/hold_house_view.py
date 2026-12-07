"""Hold the three house directions and replace the unnecessary axis-swap narration."""
from pathlib import Path
import json
import numpy as np
import cv2 as cv
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
import approved_direction as assembly
from focused_review import frames, box_weight, compose, smooth
from dryfit import read_audio, subtract
from continue_direction_audio import commit_audio, level
from repair_848 import RATE, AAC, pcm, ff

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'Section-Zero-Direction-Review-Final.mp4'
PICTURE=ROOT/'house-hold-picture.mp4'
TARGET=ROOT/'Section-Zero-Direction-Three-Directions.mp4'

def hold_picture():
    from vector_art import text, INK
    house=(737,116,873,236)
    label=(1117,94,1266,124)
    x,y,X,Y=house
    l,t,r,b=label
    sample=frames(MASTER,round(522.87*30),1)[0][y:Y,x:X]
    quiet=frames(MASTER,round(523.0*30),1)[0][128:158,l:r].copy()
    shape=box_weight(Y-y,X-x,10)
    letters=box_weight(b-t,r-l,3)
    def render(im,at):
        if not 522.87<=at<538.35:return im
        weight=smooth(at,522.87,523.18)*(1-smooth(at,537.26,538.35))
        existing=im[y:Y,x:X]
        delta=np.max(np.abs(sample.astype('i2')-existing),axis=2)
        visible=np.maximum(sample.max(2),existing.max(2))
        detail=np.float32((delta>2)&(visible>14))
        matte=cv.GaussianBlur(cv.dilate(detail,np.ones((7,7),np.uint8)),(0,0),2.2)[...,None]
        compose(im,house,sample,shape*matte*weight)
        if at>=523.833333:
            signal=im[t:b,l:r].mean(2)
            apparent=float(np.clip((signal.max()-8)/212,0,1))
            if apparent>.018:
                compose(im,label,quiet,letters)
                text(im,'material cost',1121,106,21,apparent,INK,left=True)
        return im
    return render

def mix():
    start=int((520.1666666667*RATE)//AAC)*AAC
    stop=int((527.17*RATE)//AAC)*AAC
    old=pcm(MASTER,start,stop)
    a=round(520.1666666667*RATE)-start
    region=old[a:]
    initial=read_audio(ROOT/'source-ref/voice/79.wav')[:round(6.68*RATE)]
    # This read was slightly equalized in the previous audio continuity pass.
    local=initial.mean(1)
    band=sosfiltfilt(butter(2,[1700,4400],btype='bandpass',fs=RATE,output='sos'),local)
    shaped=local+(10**(.9/20)-1)*band
    offset,corr,gain=subtract(region,shaped[:,None])
    assert corr>.993 and .8<gain<1.3,(offset,corr,gain)
    draft=old.copy()
    x=a+offset
    fade=384
    shaped[:fade]*=np.linspace(0,1,fade)
    shaped[-fade:]*=np.linspace(1,0,fade)
    draft[x:x+len(shaped)]-=(shaped*gain)[:,None]
    residual=draft[x:x+len(shaped)].mean(1)
    assert np.std(residual)<.010
    cues=json.loads((ROOT/'house-view-cues.json').read_text())
    end=next(w['end'] for w in reversed(cues) if w['word'].lower().strip('.?!')=='more')
    fresh=read_audio(ROOT/'take-house-view.wav').mean(1)[:round((end+.090)*RATE)].copy()
    fresh[:fade]*=np.linspace(0,1,fade)
    fresh[-fade:]*=np.linspace(1,0,fade)
    fresh*=min(level(shaped*gain)/level(fresh),.76/np.max(np.abs(fresh)))
    y=a+round(.18*RATE)
    assert y+len(fresh)<len(draft)-round(.28*RATE)
    draft[y:y+len(fresh)]+=fresh[:,None]
    assert np.max(np.abs(draft))<.9
    wav=ROOT/'house-hold-mix.wav'
    encoded=wav.with_suffix('.m4a')
    wavfile.write(wav,RATE,draft)
    ff('-y','-i',wav,'-c:a','aac','-b:a','256k',encoded)
    print('Audio old voice fit and residual',round(corr,5),round(float(np.std(residual)),5))
    return [(start,stop,encoded)]

if __name__=='__main__':
    assembly.load_computer()
    assembly.MASTER=MASTER
    assembly.TARGET=PICTURE
    assembly.apply_patches([(522.87,538.35,hold_picture)])
    commit_audio(PICTURE,mix(),TARGET)
