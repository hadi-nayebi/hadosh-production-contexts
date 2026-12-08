"""Remove the authored river effect and restore clipped syllable tails."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import subprocess as sp

import numpy as np
from scipy.io import wavfile
from scipy.interpolate import PchipInterpolator

from continue_direction_audio import commit_audio
from dryfit import read_audio
from repair_848 import AAC, RATE, ff

ROOT=Path(__file__).resolve().parent
RIVER_CLOCK=22_213*1600  # Beat 107 starts at frame 22213 on the full-cut clock.
EFFECT_ENTRY=4.6

def ramp(t,start,stop):
    phase=np.clip((t-start)/(stop-start),0.,1.)
    return .5-.5*np.cos(np.pi*phase)

def river_reference():
    raw=ff('-i',ROOT/'ground/assets/river-ambience.mp3','-af','highpass=f=93,lowpass=f=3100',
           '-vn','-ac','2','-ar',RATE,'-f','f32le','-',stdout=sp.PIPE).stdout
    return np.frombuffer(raw,'<f4').reshape(-1,2)

def remove_river(raw, start):
    index=np.arange(len(raw))+start-RIVER_CLOCK
    water=river_reference()[index]
    sample=index/RATE
    mix_side=(raw[:,0]-raw[:,1])*.5
    water_side=(water[:,0]-water[:,1])*.5

    # The river and narration are separate layers. Estimate the effect's
    # envelope from stereo difference, where centered narration cancels.
    knots=np.r_[EFFECT_ENTRY,np.arange(4.83,8.28,.17),sample[-1]]
    fits=[0.]
    for t in knots[1:]:
        mask=abs(sample-t)<.135
        a,b=water_side[mask],mix_side[mask]
        size=np.sqrt(np.dot(a,a)*np.dot(b,b))
        if np.dot(a,b)/max(1e-10,size)<.13:
            fits.append(fits[-1])
            continue
        fits.append(max(0.,np.dot(a,b)/max(1e-10,np.dot(a,a))))
    fits=np.maximum.accumulate(fits)
    gain=PchipInterpolator(knots,fits)(np.clip(sample,knots[0],knots[-1]))
    residual=raw-water*gain[:,None]
    active=sample>=7.05
    initial=np.dot(mix_side[active],water_side[active])
    remainder=np.dot((residual[:,0]-residual[:,1])[active]*.5,water_side[active])
    assert abs(remainder)<.11*abs(initial),(remainder,initial)
    print('River residue fraction',round(float(abs(remainder/initial)),3),flush=True)
    return residual

def restore_tail(raw,start,beat,origin,cut,fade_begin,fade_end):
    dry=read_audio(ROOT/'cont-takes'/f'{beat}.wav').mean(1)
    t=(np.arange(len(raw))+start-origin)/RATE
    idx=np.rint(t*RATE).astype(int)
    take=dry[np.clip(idx,0,len(dry)-1)]*((idx>=0)&(idx<len(dry)))
    match=(t>=cut-.041)&(t<cut-.008)
    gain=np.dot(raw[match].mean(1),take[match])/np.dot(take[match],take[match])
    assert .3<gain<1.5,gain
    added=take*gain*ramp(t,cut-220/RATE,cut)*(1-ramp(t,fade_begin,fade_end))
    print('Beat',beat,'restored ending at original speed',round(float(gain),3))
    return raw+added[:,None]

def patch(source,folder,span,repair):
    start=int(np.floor(span[0]*RATE/AAC))*AAC
    end=int(np.ceil(span[1]*RATE/AAC))*AAC
    data=ff('-ss',f'{start/RATE:.10f}','-i',source,'-vn','-ac','2','-ar',RATE,
            '-af',f'apad=whole_len={end-start},atrim=end_sample={end-start}',
            '-f','f32le','-',stdout=sp.PIPE).stdout
    raw=np.frombuffer(data,'<f4').reshape(-1,2)
    assert len(raw)==end-start
    fixed=repair(raw,start).astype(np.float32)
    assert np.max(abs(fixed))<.97
    wave=folder/f'clean-{start}.wav'
    wavfile.write(wave,RATE,fixed)
    out=wave.with_suffix('.m4a')
    ff('-i',wave,'-c:a','aac','-b:a','256k',out)
    return start,end,out

def finish(source,target):
    with TemporaryDirectory() as directory:
        folder=Path(directory)
        patches=[
            patch(source,folder,(580.63,581.16),lambda x,i:restore_tail(x,i,87,27_692_800,3.80,3.989,4.075)),
            patch(source,folder,(594.79,595.20),lambda x,i:restore_tail(x,i,89,28_434_240,2.515,2.69,2.74)),
            patch(source,folder,(744.93,748.8333333333),remove_river),
        ]
        commit_audio(source,patches,target)
        print('Audio spans',[(a/RATE,b/RATE) for a,b,_ in patches],flush=True)

if __name__=='__main__':
    finish(Path(sys.argv[1]),Path(sys.argv[2]))
