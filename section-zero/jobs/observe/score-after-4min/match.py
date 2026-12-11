#!/usr/bin/env python3
"""Locate where each window of the 12:16 cut's audio comes from, among candidate source files.
Data-only: decoded 8 kHz mono float32 (ffmpeg), log band energies (24 bands, 60-3800 Hz, 50 ms hop),
normalised cross-correlation (per-band z-scores, summed). Output: JSON per window, best source/offset/ncc."""
import numpy as np, json, sys, os
from numpy.fft import rfft, irfft
SR=8000; HOP=400; WIN=800
D=os.path.dirname(os.path.abspath(__file__))
def load(k): return np.fromfile(f"{D}/raw/{k}.f32",dtype=np.float32)
def feats(x):
    n=(len(x)-WIN)//HOP
    idx=np.arange(WIN)[None,:]+HOP*np.arange(n)[:,None]
    fr=x[idx]*np.hanning(WIN)
    S=np.abs(np.fft.rfft(fr,axis=1))**2          # 401 bins, 10 Hz each
    edges=np.geomspace(60,3800,25); f=np.arange(S.shape[1])*SR/WIN
    B=np.stack([S[:,(f>=edges[i])&(f<edges[i+1])].sum(1) for i in range(24)],1)
    return np.log10(B+1e-9)
def lowfeats(F): return F[:,:7]                  # 60-~190 Hz: bass, under most voice energy
def ncc_scan(w,C):
    """w: (m,b) window, C: (n,b) candidate. returns ncc over offsets 0..n-m"""
    m,b=w.shape; n=C.shape[0]
    if n<m: return np.array([-1.0])
    wz=(w-w.mean(0))/(w.std(0)+1e-9)
    L=1<<int(np.ceil(np.log2(n+m)))
    num=np.zeros(n-m+1); den=np.zeros(n-m+1)
    for j in range(b):
        c=C[:,j]; cs=np.concatenate([[0],np.cumsum(c)]); cs2=np.concatenate([[0],np.cumsum(c*c)])
        mu=(cs[m:]-cs[:-m])/m; var=(cs2[m:]-cs2[:-m])/m-mu*mu
        r=irfft(rfft(c,L)*np.conj(rfft(wz[:,j],L)),L)[:n-m+1]
        num+=r/np.sqrt(np.maximum(var,1e-12))
    return num/(m*b)
if __name__=="__main__":
    mode=sys.argv[1] if len(sys.argv)>1 else "full"
    cands=sys.argv[2].split(",")
    t0,t1,wl,step=[float(v) for v in sys.argv[3:7]]
    F={k:feats(load(k)) for k in ["cut"]+cands}
    if mode=="low": F={k:lowfeats(v) for k,v in F.items()}
    fps=SR/HOP; out=[]
    t=t0
    while t+wl<=t1:
        a=int(t*fps); w=F["cut"][a:a+int(wl*fps)]
        row={"cut_t":round(t,2)}
        for k in cands:
            r=ncc_scan(w,F[k]); i=int(np.argmax(r))
            row[k]=[round(i/fps,2),round(float(r[i]),3)]
        out.append(row); t+=step
    json.dump(out,sys.stdout)
