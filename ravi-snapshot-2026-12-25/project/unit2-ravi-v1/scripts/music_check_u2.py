"""Unit 2 music checks: (1) internal repeats in u2-score (dup map); (2) Cut 13 Unit 2 mix = score + voice takes, sample-exact?"""
import soundfile as sf, numpy as np, json, subprocess as sp, librosa
from scipy.signal import fftconvolve, find_peaks
S='../unit1-final/work/snd/02/'
score,R=sf.read(S+'u2-score.wav',dtype='float64')
print('score',score.shape,R,len(score)/R)
# (1) self-similarity, 1 s blocks, corr>0.98, excluding +-1 s
SR=4000; m=librosa.resample(score.mean(1).astype(np.float32),orig_sr=R,target_sr=SR).astype(np.float64)
N=len(m); c2=np.concatenate([[0],np.cumsum(m*m)]); pairs=[]
for s0 in range(0,N-SR,SR//2):
    b=m[s0:s0+SR]; nb=np.linalg.norm(b)
    if nb<1e-3*np.sqrt(SR): continue
    cc=fftconvolve(m,b[::-1],mode='valid'); e=np.sqrt(np.maximum(c2[SR:]-c2[:-SR],1e-12)); r=cc/(e*nb)
    r[max(0,s0-SR):s0+SR]=0
    pk,_=find_peaks(r,height=0.98,distance=SR//2)
    pairs+= [(s0/SR,j/SR,float(r[j])) for j in pk]
print('self-similar 1 s block pairs (corr>0.98):',len(pairs)); print(pairs[:20])
# 2-beat-ish check at 0.95
# (2) Cut 13 mix decode of Mix-02+Mix-03
mix=np.concatenate([sf.read('../work/cut13/Audio/Mix-0%d.flac'%i,dtype='float64')[0] for i in (2,3)])
print('mix',mix.shape,len(mix)/R)
st=json.load(open('../work/cut13/opening/sound/u2-strips.json'))['strips']
voice=np.zeros_like(mix)
for r in st:
    t,_=sf.read(S+r['id']+'.wav',dtype='float64'); a=(r['start']-1)*1600; voice[a:a+len(t)]+=t[:,None]
res=mix-voice
for g in (1.0,):
    d=res-score[:len(res)]*g
    print('residual (mix - voice - score) max',np.abs(d).max(),'rms dB',20*np.log10(np.sqrt((d**2).mean())+1e-12))
# best gains by least squares
A=np.stack([score[:len(mix)].ravel(),voice.ravel()],1); coef,*_=np.linalg.lstsq(A,mix.ravel(),rcond=None)
d=mix.ravel()-A@coef
print('LSQ gains score,voice',coef,'residual max',np.abs(d).max(),'rms dB',20*np.log10(np.sqrt((d**2).mean())+1e-12),'mix rms dB',20*np.log10(np.sqrt((mix**2).mean())))
json.dump(dict(score_s=len(score)/R,self_pairs=pairs,lsq=coef.tolist(),resid_max=float(np.abs(d).max())),open('logs/music_check_u2.json','w'),indent=1)
