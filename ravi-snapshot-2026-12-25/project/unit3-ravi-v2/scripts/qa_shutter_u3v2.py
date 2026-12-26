"""Shutter QA by matched filter (the shutter is a known sample): where is it in the final mix, is any left at the old
spot, and does the clean recording contain a shutter anywhere at all."""
import numpy as np, soundfile as sf, json, os
from scipy.signal import fftconvolve
H=os.path.expanduser('~/workspace/projects/section-zero-blender/'); A=H+'unit3-ravi-v2/work/audio/'
R=48000; SPF=1600
sh=sf.read(H+'clean-music/shutter-clean-original.wav',dtype='float64')[0].mean(1)
on=int(np.argmax(np.abs(sh)>0.1*np.abs(sh).max()))            # audible onset inside the sample
def mf(x):
    x=x.mean(1) if x.ndim==2 else x; c=fftconvolve(x,sh[::-1],'valid')
    e=np.sqrt(fftconvolve(x**2,np.ones(len(sh)),'valid'))*np.sqrt((sh**2).sum())+1e-12
    return c/e
mix=sf.read(A+'u3-v2.wav',dtype='float64')[0]; bed=sf.read(A+'u3-v2-music-bed.wav',dtype='float64')[0]
cm=mf(mix); i=int(np.argmax(cm))
cb=mf(bed)
rec=sf.read(H+'clean-music/src/workshop-score.f32.wav',dtype='float64')[0]; cr=mf(rec)
v1=sf.read(H+'unit3-ravi-v1/work/audio/u3-v1.wav',dtype='float64')[0]; c1=mf(v1); i1=int(np.argmax(c1))
out=dict(sample_audible_onset_offset=on,
 mix_best_match_sample=i,mix_best_match_ncc=round(float(cm[i]),3),
 mix_sample_start_frame=1+i/SPF, mix_audible_onset_frame=round(1+(i+on)/SPF,2),
 flash_start_out=2964, flash_peak_out=2970, keep_word_out=2970,
 audible_onset_minus_flash_start=round(1+(i+on)/SPF-2964,2), cut13_reference_audible_onset_minus_flash_start=round((4755243+on)/SPF+1-2970,2),
 second_best_in_mix_outside_pm1s=round(float(np.max(np.concatenate([cm[:max(0,i-R)],cm[i+R:]]))),3),
 bed_max_ncc=round(float(cb.max()),3), recording_max_ncc_anywhere=round(float(cr.max()),3),
 v1_best_match_frame=round(1+i1/SPF,1), v1_ncc=round(float(c1[i1]),3),
 v2_ncc_at_v1_spot=round(float(cm[max(0,i1-800):i1+800].max()),3))
out['pass']=abs(out['audible_onset_minus_flash_start']-out['cut13_reference_audible_onset_minus_flash_start'])<=1 and out['v2_ncc_at_v1_spot']<0.3 and out['recording_max_ncc_anywhere']<0.3
json.dump(out,open(H+'unit3-ravi-v2/deliver/QA-shutter.json','w'),indent=1); print(json.dumps(out,indent=0))
