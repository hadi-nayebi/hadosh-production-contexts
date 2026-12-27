import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
P='/home/hatch/workspace/projects/section-zero-blender/'
L=lambda f: wavfile.read(f,mmap=True)[1].astype(np.float64)
rec=L(P+'clean-music/src/workshop-score.f32.wav')
srcs={'u6-score':L('u6score.wav')[:,0], 'cut16mix-voice':(L('c16mix.wav')-L('c16voice.wav'))[3200:,0], 'A':(L('mixA.wav')-L('voice.wav'))[:,0]}
for name,m in srcs.items():
    print(name,len(m))
    for F,f0 in [(746,588),(843,881),(1924,980),(2260,490)]:
        s=int((F-1)/30*48000)-12000; x=m[s:s+24000]
        cc=fftconvolve(rec[:,0],x[::-1],'valid'); k=int(np.argmax(np.abs(cc)))
        r=rec[k:k+24000,0]; xb=x.reshape(-1,400); rb=r.reshape(-1,400); g=(xb*rb).sum(1)/((rb*rb).sum(1)+1e-20); res=(xb-rb*g[:,None]).ravel()
        w=np.hanning(24000); X=np.abs(np.fft.rfft(res*w))/(w.sum()/2); fr=np.fft.rfftfreq(24000,1/48000); b=(fr>f0-15)&(fr<f0+15)
        print('  F',F,f0,'rec off s',round(k/48000,3),'tone dB',round(20*np.log10(X[b].max()+1e-15),1),'resid rms dB',round(10*np.log10((res**2).mean()+1e-20),1))
