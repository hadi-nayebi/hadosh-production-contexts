"""Unit 4 music: bed level every 0.5 s across 3->4 and 4->5 joins (kit join_music) + bed level over the whole unit + shutter transient location. Read-only. Source: Cut 16 separated bed/voice (cut16-build/work)."""
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'kit'); import qa
R=48000; T0=8249/30; T1=10157/30
def sl(p,a,b):
    with sf.SoundFile(p) as f: f.seek(int(a*R)); return f.read(int((b-a)*R),dtype='float64')
res={}
for k,t in (('3-4',T0),('4-5',T1)):
    bed=sl('cut16-build/work/film-bed.wav',t-5,t+5); v=sl('cut16-build/work/film-voice.wav',t-5,t+5)
    res[k]=dict(join_s=round(t,3),kit=qa.join_music(bed,v,R,5.0))
    b=bed.mean(1); res[k]['steps']=[[round(t-4+i*0.5,1),round(20*np.log10(np.sqrt((b[int((1+i*0.5)*R):int((1.5+i*0.5)*R)]**2).mean())+1e-12),1)] for i in range(16)]
bed=sl('cut16-build/work/film-bed.wav',T0,T1).mean(1); v=sl('cut16-build/work/film-voice.wav',T0,T1).mean(1)
w=R//2; n=len(bed)//w
bdb=20*np.log10(np.sqrt((bed[:n*w].reshape(n,w)**2).mean(1))+1e-12); vdb=20*np.log10(np.sqrt((v[:n*w].reshape(n,w)**2).mean(1))+1e-12)
res['unit_bed_db']=dict(min=round(bdb.min(),1),median=round(float(np.median(bdb)),1),max=round(bdb.max(),1),low_steps=[[round(i*0.5,1),round(bdb[i],1),round(vdb[i],1)] for i in range(n) if bdb[i]<-55])
# shutter: high-frequency burst in bed (diff energy) per frame
d=np.diff(bed); fr=1600; m=len(d)//fr; e=20*np.log10(np.sqrt((d[:m*fr].reshape(m,fr)**2).mean(1))+1e-12)
med=np.median(e); top=[(int(i)+1,round(float(e[i]-med),1)) for i in np.argsort(e)[::-1][:6]]
res['bed_hf_transients_local_frame_vs_median_db']=top
json.dump(res,open('unit4-inventory/logs/music_u4.json','w'),indent=1); print(json.dumps(res)[:2500])
