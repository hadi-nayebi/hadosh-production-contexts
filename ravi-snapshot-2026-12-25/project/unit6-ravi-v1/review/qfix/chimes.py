import numpy as np
A=np.fromfile('A.f32',np.float32);B=np.fromfile('B.f32',np.float32);bed=np.fromfile('bed.f32',np.float32)
n=min(len(A),len(B),len(bed));m=A[:n]-B[:n]+bed[:n]   # Option A music only
sr=48000;N=8192;hop=1200
win=np.hanning(N)
fr=np.fft.rfftfreq(N,1/sr)
T=[];S=[]
for i in range(0,n-N,hop):
    S.append(np.abs(np.fft.rfft(m[i:i+N]*win)));T.append((i+N/2)/sr)
S=np.array(S);T=np.array(T)
db=20*np.log10(S+1e-9)
# tonal peak measure: bin minus median of +-40 Hz neighbourhood
band=(fr>400)&(fr<1100);idx=np.where(band)[0]
from scipy.ndimage import median_filter
nb=median_filter(db,size=(1,61))
ton=db-nb
for f,t in [(590,22.8),(740,24.7),(880,26.0),(490,55.3),(735,57.9),(980,62.0),(490,73.2)]:
    k=np.argmin(abs(fr-f)); kk=slice(k-3,k+4)
    e=db[:,kk].max(1)
    w=(T>t-2)&(T<t+2)
    # onset = largest rise over 0.1 s
    ew=e[w];tw=T[w]
    d=ew[4:]-ew[:-4]; j=np.argmax(d)
    pk=np.argmax(ew)
    print(f"{f}Hz claim {t}: onset~{tw[j+2]:.2f}s rise {d[j]:.1f}dB, peak {tw[pk]:.2f}s tonality {ton[w][pk,kk].max():.1f}dB")
