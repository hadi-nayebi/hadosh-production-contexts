import numpy as np, json, sys
sys.argv=[sys.argv[0]]; exec(open('envelope_fit.py').read().split("out={}")[0])
s=rd(P+'unit1-final/work/snd/03/u3-score.wav'); N=len(s)
o1=int(round(135.7333333333*SR)); o2=int(round(-19.5752291667*SR))
# segment 2 envelope (after splice)
a2=int(104.6*SR); g2=fit_env(s[a2:],SRC[a2+o2:N+o2],np.ones(N-a2,bool))
e2=s[a2:]-g2[:,None]*SRC[a2+o2:N+o2]
print('seg2 null dB',db(rms(e2)),'level',db(rms(s[a2:])),'max',float(np.abs(e2).max()))
# transition 102.5..105.5, two-source piecewise-linear fit, dense
A=int(102.5*SR); B=int(105.5*SR); n=np.arange(B-A); k=n//K; f=(n%K)/K; nk=k.max()+2
y=s[A:B]; r1=SRC[A+o1:B+o1]; r2=SRC[A+o2:B+o2]
M=np.zeros((2*(B-A),2*nk))
rows=np.arange(B-A)
for ch in range(2):
    R=rows+ch*(B-A)
    M[R,k]+= (1-f)*r1[:,ch]; M[R,k+1]+=f*r1[:,ch]
    M[R,nk+k]+=(1-f)*r2[:,ch]; M[R,nk+k+1]+=f*r2[:,ch]
sol,*_=np.linalg.lstsq(M,np.concatenate([y[:,0],y[:,1]]),rcond=None)
G1=sol[:nk]; G2=sol[nk:]
e=np.concatenate([y[:,0],y[:,1]])-M@sol
print('transition null dB',db(rms(e)),'level',db(rms(y)))
t=(A+np.arange(nk)*K)/SR
for i in range(0,nk,12): print(f'  t={t[i]:.3f} g1={G1[i]:.5f} g2={G2[i]:.5f}')
json.dump({'seg2_null_dB':db(rms(e2)),'transition_null_dB':db(rms(e)),'knot_t':t.tolist(),'g_src135':G1.tolist(),'g_srcm19':G2.tolist()},open('u3_splice.json','w'))
