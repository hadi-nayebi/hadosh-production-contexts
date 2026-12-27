import numpy as np, json
from scipy.io import wavfile
from scipy.signal import fftconvolve
P='/home/hatch/workspace/projects/section-zero-blender/'
L=lambda f: wavfile.read(f,mmap=True)[1].astype(np.float64)
rec=L(P+'clean-music/src/workshop-score.f32.wav'); sc=L('u6score.wav')[:,0]
A=(L('mixA.wav')-L('voice.wav'))[:,0]; B=L('bed6.wav')[:,0]
# align A to u6-score
seg=A[20*48000:22*48000]; cc=fftconvolve(sc,seg[::-1],'valid'); k=int(np.argmax(np.abs(cc))); print('A[20s] == score at',k/48000,'s -> lag',(20*48000-k)/1600,'frames')
gA=np.dot(A[20*48000:22*48000],sc[k:k+96000])/np.dot(sc[k:k+96000],sc[k:k+96000]); print('gain A/score dB',20*np.log10(gA))
lag=20*48000-k
out=[]
spots=[(670,733),(680,800),(693,800),(746,588),(803,742),(843,881),(1723,490),(1801,734),(1924,980),(2026,367),(2260,490)]
def tone(x,f0):
    r=None
    cc=fftconvolve(rec[:,0],x[::-1],'valid'); kk=int(np.argmax(np.abs(cc))); r=rec[kk:kk+len(x),0]
    xb=x.reshape(-1,400); rb=r.reshape(-1,400); g=(xb*rb).sum(1)/((rb*rb).sum(1)+1e-20); res=(xb-rb*g[:,None]).ravel()
    w=np.hanning(len(x)); X=np.abs(np.fft.rfft(res*w))/(w.sum()/2); fr=np.fft.rfftfreq(len(x),1/48000); b=(fr>f0-15)&(fr<f0+15)
    return round(20*np.log10(X[b].max()+1e-15),1)
for F,f0 in spots:
    sa=int((F-1)/30*48000)+lag-12000          # where A carries that score moment
    o=F+17 if F<=1613 else F+6; sb=int((o-1)/30*48000)-12000
    sa=max(0,min(sa,len(A)-24000))
    out.append({'cut16_F(score)':F,'Hz':f0,'A_time_s':round((sa+12000)/48000,2),'A_tone_dBFS':tone(A[sa:sa+24000],f0),'B_out_F':o,'B_tone_dBFS':tone(B[sb:sb+24000],f0)})
    print(out[-1])
json.dump({'A_lag_vs_score_frames':lag/1600,'A_gain_vs_score_db':20*np.log10(gA),'spots':out},open('../audio_AB_chimes.json','w'),indent=1)
