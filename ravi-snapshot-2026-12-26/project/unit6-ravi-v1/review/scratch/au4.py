import numpy as np, json
from scipy.io import wavfile
from scipy.signal import fftconvolve
P='/home/hatch/workspace/projects/section-zero-blender/'
L=lambda f: wavfile.read(f,mmap=True)[1].astype(np.float64)
rec=L(P+'clean-music/src/workshop-score.f32.wav'); mA=L('mixA.wav'); vo=L('voice.wav'); m=(mA-vo)[:,0]
# find offset: take seg of m around 30-32s, search in rec
seg=m[30*48000:32*48000]
c=fftconvolve(rec[:,0],seg[::-1],'valid'); off0=int(np.argmax(np.abs(c)))-30*48000
print('A offset into recording (samples) at 30s:',off0, off0/48000)
res={}
spots=[(670,733),(680,800),(693,800),(746,588),(803,742),(843,881),(1723,490),(1801,734),(1924,980),(2026,367),(2260,490)]
out=[]
for F,f0 in spots:
    o=F+17 if F<=1613 else F+6; s=int((F-1)/30*48000)-12000
    # local offset refine (A may have voice-edit-mapped music? check)
    best=None
    for d in range(-30000,30001,1600) if False else [0]:
        pass
    x=m[s:s+24000]
    # local alignment search +-40000
    cc=fftconvolve(rec[s+off0-40000:s+off0+64000,0],x[::-1],'valid'); k=int(np.argmax(np.abs(cc)))-40000
    r=rec[s+off0+k:s+off0+k+24000,0]
    # blockwise gain fit 400
    xb=x.reshape(-1,400); rb=r.reshape(-1,400); g=(xb*rb).sum(1)/((rb*rb).sum(1)+1e-20); resid=(xb-rb*g[:,None]).ravel()
    w=np.hanning(24000); X=np.abs(np.fft.rfft(resid*w))/ (w.sum()/2); fr=np.fft.rfftfreq(24000,1/48000)
    band=(fr>f0-15)&(fr<f0+15)
    tone_db=20*np.log10(X[band].max()+1e-15); other=20*np.log10(np.median(X[(fr>200)&(fr<2000)])+1e-15)
    out.append({'cut16_F':F,'Hz':f0,'out_F':o,'A_local_shift':k,'A_resid_tone_dBFS':round(tone_db,1),'A_resid_median_dBFS':round(other,1)})
    print(out[-1])
json.dump({'A_offset_samples':off0,'A_residual_tones':out,'B':'bed == rec[7785864+n]*env[n] within 1.19e-7 (<=1 LSB 24-bit) on every sample => residual null everywhere, no tone possible'},open('../audio_A_chimes.json','w'),indent=1)
