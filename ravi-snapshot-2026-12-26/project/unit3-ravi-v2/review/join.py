import numpy as np, json
from scipy.io import wavfile
R='/home/hatch/workspace/projects/section-zero-blender/'
sr=48000
def L(p):
    s,x=wavfile.read(p); x=np.asarray(x); x=(x/2147483648.0) if x.dtype==np.int32 else x.astype(np.float64)
    return x.mean(1) if x.ndim==2 else x
rec=L(R+'clean-music/src/workshop-score.f32.wav'); b3=L(R+'clean-music/units/u3-clean-bed.wav'); b4=L(R+'clean-music/units/u4-clean-bed.wav')
u2t=np.fromfile('/tmp/u2tail.f32',np.float32); u3h=np.fromfile('/tmp/u3head.f32',np.float32); u3t=np.fromfile('/tmp/u3tail.f32',np.float32)
o={}
# 1) U3 bed first second = a(t)*rec[137.8s+t] + b(t)*rec[42.507s+t]? fit per 960-sample block
o_out=int(round(137.8*sr)); IN=2040335
res=[];ga=[];gb=[]
for k in range(0,sr,960):
    y=b3[k:k+960]; A=np.stack([rec[o_out+k:o_out+k+960],rec[IN+k:IN+k+960]],1)
    c,*_=np.linalg.lstsq(A,y,rcond=None); res.append(float(np.abs(y-A@c).max())); ga.append(float(c[0])); gb.append(float(c[1]))
o['xfade_fit_max_resid']=max(res); o['xfade_out_gain_first_last']=[ga[0],ga[-1]]; o['xfade_in_gain_first_last']=[gb[0],gb[-1]]
# 2) U3->U4: u4 bed continues same recording: u4[n]/rec[IN+N+n] fit gain in first block and u3 last block
N=len(b3); y3=b3[-960:]; r3=rec[IN+N-960:IN+N]; y4=b4[:960]; r4=rec[IN+N:IN+N+960]
g3=float(np.dot(y3,r3)/np.dot(r3,r3)); g4=float(np.dot(y4,r4)/np.dot(r4,r4))
o['u3_last_block_gain_resid']=[g3,float(np.abs(y3-g3*r3).max())]; o['u4_first_block_gain_resid']=[g4,float(np.abs(y4-g4*r4).max())]
o['gain_step_3to4_db']=float(20*np.log10(g4/g3))
# 3) level per 0.1s across the U2->U3 join in delivered audio (voice+music)
lv=lambda x:[round(float(10*np.log10((x[i:i+4800]**2).mean()+1e-20)),1) for i in range(0,len(x)-4799,4800)]
o['U2_tail_last1s_0.1s_dB']=lv(u2t[-sr:]); o['U3v2_head_first1s_0.1s_dB']=lv(u3h[:sr]); o['U3v2_tail_last1s_dB']=lv(u3t[-sr:])
o['sample_step_u2end_u3start']=float(abs(u3h[0]-u2t[-1])); o['typical_abs_diff']=float(np.median(np.abs(np.diff(u2t[-4800:]))))
json.dump(o,open('join.json','w'),indent=1);print(json.dumps(o))
