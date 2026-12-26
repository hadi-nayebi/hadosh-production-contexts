import numpy as np, sys
sys.argv=[sys.argv[0]]; exec(open('envelope_fit.py').read().split("out={}")[0])
for u,oi in [(5,2554560),(6,3274560)]:
    s=rd(P+f'unit1-final/work/snd/0{u}/u{u}-score.wav'); N=len(s); r=SRC[oi:oi+N]
    g=fit_env(s,r,np.ones(N,bool)); e=s-g[:,None]*r
    per=[(i//SR,db(rms(e[i:i+SR])),db(rms(s[i:i+SR])),round(float(np.median(g[i:i+SR])),4)) for i in range(0,N-SR+1,SR)]
    print(u,[p for p in per if p[1]>-88])
