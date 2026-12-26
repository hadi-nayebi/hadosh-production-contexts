import numpy as np, json
from scipy.io import wavfile
P='/home/hatch/workspace/projects/section-zero-blender/'
L=lambda f: wavfile.read(f,mmap=True)[1].astype(np.float64)
bed=L('bed6.wav'); mA=L('mixA.wav'); vo=L('voice.wav'); musA=mA-vo
spots=[(670,733),(680,800),(693,800),(746,588),(803,742),(843,881),(1723,490),(1801,734),(1924,980),(2026,367),(2260,490)]
out=[]
def prom(x,f0):
    w=np.hanning(len(x)); X=np.abs(np.fft.rfft(x*w)); fr=np.fft.rfftfreq(len(x),1/48000)
    band=(fr>f0-12)&(fr<f0+12); nb=((fr>f0-150)&(fr<f0-30))|((fr>f0+30)&(fr<f0+150))
    return 20*np.log10(X[band].max()/np.median(X[nb]))
for F,f0 in spots:
    o=F+17 if F<=1613 else F+6
    t=(o-1)/30; s=int(t*48000)
    a=musA[s:s+24000,0]; b=bed[s:s+24000,0]
    out.append({'cut16_F':F,'out_F':o,'t_s':round(t,2),'Hz':f0,'A_prom_db':round(prom(a,f0),1),'B_prom_db':round(prom(b,f0),1),'A_minus_B_level_db':round(float(20*np.log10(np.sqrt((a**2).mean())/np.sqrt((b**2).mean()))),2)})
    print(out[-1])
# envelope join
e5=np.load(P+'clean-music/units/u5-envelope.npy'); e6=np.load(P+'clean-music/units/u6-envelope.npy')
print('env u5 last dB',20*np.log10(e5[-1]),'u6 first',20*np.log10(e6[0]))
# shutter xcorr
sh=wavfile.read(P+'clean-music/shutter-clean-original.wav')[1].astype(np.float64)
sh=sh[:,0] if sh.ndim>1 else sh
sh=sh/np.abs(sh).max(); n=len(sh)
from scipy.signal import fftconvolve
c=fftconvolve(bed[:,0],sh[::-1],'valid'); 
# normalized by local energy
en=np.sqrt(fftconvolve(bed[:,0]**2,np.ones(n),'valid'))*np.sqrt((sh**2).sum())
nc=c/(en+1e-12); print('shutter max normalized xcorr in bed',float(np.abs(nc).max()))
json.dump({'chimes':out,'env_join_db':[float(20*np.log10(e5[-1])),float(20*np.log10(e6[0]))],'shutter_ncc_max':float(np.abs(nc).max())},open('../audio_chimes.json','w'),indent=1)
