"""Film-level music checks across the Unit 3-6 joins of PLAN P2 (beds only; voice proxy = Cut 16 voice where needed)."""
import numpy as np, soundfile as sf, json, sys
sys.argv=[sys.argv[0]]; exec(open('build_units.py').read().split("if __name__")[0])
rd=lambda p: sf.read(p,dtype='float64')[0]
b3,b4,b5=rd('units/u3-clean-bed.wav'),rd('units/u4-clean-bed.wav'),rd('units/u5-clean-bed.wav')
c=PLAN['units']; env6,_,i6=unit_env(6,240,[],floor=10**(-26.46/20)); b6=bed(c['6']['p_sample'],env6)  # first 8 s of Unit 6 (plan only)
db=lambda s: round(float(20*np.log10(np.sqrt((s**2).mean())+1e-12)),1)
def rows(a,b): x=np.concatenate([a[-4*R:],b[:4*R]]); return [db(x[i:i+R//2]) for i in range(0,8*R,R//2)]
e3=np.load('units/u3-envelope.npy'); e4=np.load('units/u4-envelope.npy'); e5=np.load('units/u5-envelope.npy')
out=dict(
 j34=dict(kind='seamless',recording_contiguous=c['3']['p_sample']+len(e3)==c['4']['p_sample'],env_step_dB=round(float(20*np.log10(e4[0]/e3[-1])),2),levels_m4_to_p4=rows(b3,b4)),
 j45=dict(kind='restart, 1 s equal-power crossfade in Unit 5 first second',levels_m4_to_p4=rows(b4,b5),xf_from=c['5']['xf_from_sample'],u4_end=c['4']['p_sample']+len(e4)),
 j56=dict(kind='seamless (plan)',recording_contiguous=c['5']['p_sample']+len(e5)==c['6']['p_sample'],env_step_dB=round(float(20*np.log10(env6[0]/e5[-1])),2),levels_m4_to_p4=rows(b5,b6),
          note='Unit 6 envelope = its Cut 16 curve floored at its own duck level -26.46 dB (1.6 dB under Units 3-5): Unit 6 upgrade decides'),
 film_end=dict(run_B_ends_recording_s=(c['6']['p_sample']+2340*1600)/R,recording_fade_starts_s=256.0,u6_info=i6))
for k in ('j34','j45','j56'): out[k]['min_dB']=min(out[k]['levels_m4_to_p4']); out[k]['blocks_below_-55']=sum(v<-55 for v in out[k]['levels_m4_to_p4'])
json.dump(out,open('logs/qa_joins.json','w'),indent=1,default=str); print(json.dumps(out,default=str))
