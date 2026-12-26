import numpy as np, soundfile as sf, json, os, sys
from scipy.signal import butter, sosfilt
H=os.path.expanduser('~/workspace/projects/section-zero-blender/'); A=H+'unit3-ravi-v2/work/audio/'
sys.path.insert(0,H+'kit'); import qa as KQ
R=48000; SPF=1600
rd=lambda p: sf.read(p,dtype='float64')[0]
mix=rd(A+'u3-v2.wav'); bed=rd(A+'u3-v2-music-bed.wav'); fx=rd(A+'shutter-x0346.wav'); L=json.load(open(A+'u3-v2.json'))
SH=L['shutter']['sample']
v=mix-bed; v[SH:SH+len(fx)]-=fx                          # voice only
v1m=rd(H+'unit3-ravi-v1/work/audio/u3-v1.wav'); v1b=rd(H+'unit3-ravi-v1/work/audio/u3-v1-music-bed.wav'); v1=v1m-v1b
out={}
out['voice_identical_to_v1_max_err']=float(np.abs(v-v1).max())
# shutter sample's own steepest step (the 'click' flag)
out['shutter_own_max_step']=float(np.abs(np.diff(fx.mean(1))).max())
out['clicks_flagged_s']=L['clicks']; out['clicks_inside_shutter']=all(SH/R<=t<=(SH+len(fx))/R for t in L['clicks'])
sos=butter(4,4000,'hp',fs=R,output='sos'); hf=sosfilt(sos,mix.mean(1))
fr=np.array([20*np.log10(np.sqrt((hf[i*SPF:(i+1)*SPF]**2).mean())+1e-12) for i in range(len(mix)//SPF)])
med=float(np.median(fr)); burst=[i+1 for i in range(len(fr)) if fr[i]>med+20]
out['hf_median_dB']=round(med,1); out['hf_burst_frames']=burst
# audible onset: first frame of the burst; flash start out 2964 -> Cut 13 relation onset = flash start + ~5.1..5.7 f
out['flash_start_out']=L['shutter']['flash_start_out']; out['onset_vs_flash_plus_5.7']=(burst[0]-(L['shutter']['flash_start_out']+5.7)) if burst else None
# old (v1/Cut16) wrong spot v1 frame ~2913 and Cut-15-position-mapped spot ~2955
for nm,f in [('v1_wrong_spot_2913',2913),('v1_flash_2950',2950)]:
    out['hf_dB_at_'+nm]=round(float(fr[f-4:f+6].max()),1)
# joins: 2->3 with Cut 16 film bed/voice before Unit 3 (film 4104 frames), 3->4 with Unit 4 clean bed (voice of U4 unknown: use cut16 voice shifted)
fb=sf.read(H+'cut16-build/work/film-bed.wav',dtype='float64',start=(4104-8*30)*SPF,stop=4104*SPF)[0]
fv=sf.read(H+'cut16-build/work/film-voice.wav',dtype='float64',start=(4104-8*30)*SPF,stop=4104*SPF)[0]
B=np.concatenate([fb,bed[:8*R]]); V=np.concatenate([fv,v[:8*R]])
j23=KQ.join_music(B,V,R,8.0); out['join_2_3']=j23 if not isinstance(j23,tuple) else list(j23)
b4=rd(H+'clean-music/units/u4-clean-bed.wav')
v4=sf.read(H+'cut16-build/work/film-voice.wav',dtype='float64',start=8249*SPF,stop=(8249+8*30)*SPF)[0]   # Cut 16 Unit 4 voice start (pause map starts at F318)
B=np.concatenate([bed[-8*R:],b4[:8*R]]); V=np.concatenate([v[-8*R:],v4])
j34=KQ.join_music(B,V,R,8.0); out['join_3_4']=j34 if not isinstance(j34,tuple) else list(j34)
# bed level every 0.5 s across whole unit: longest run below -55 dB
lv=[20*np.log10(np.sqrt((bed[i:i+R//2]**2).mean())+1e-12) for i in range(0,len(bed)-R//2+1,R//2)]
out['bed_min_dB_0.5s']=round(min(lv),1); out['bed_blocks_below_-55']=int(sum(x<-55 for x in lv))
json.dump(out,open(H+'unit3-ravi-v2/deliver/QA-audio.json','w'),indent=1,default=str)
print(json.dumps(out,default=str)[:3000])
# --- shutter on the music+effects track (voice removed: sibilants swamp a 4 kHz detector on the full mix)
me=bed.copy(); me[SH:SH+len(fx)]+=fx
def hfr(x): h=sosfilt(sos,x.mean(1)); return np.array([20*np.log10(np.sqrt((h[i*SPF:(i+1)*SPF]**2).mean())+1e-12) for i in range(len(x)//SPF)])
fm=hfr(me); fb_=hfr(bed); mm=float(np.median(fm)); bu=[i+1 for i in range(len(fm)) if fm[i]>mm+20]
s2=dict(hf_median_dB=round(mm,1),burst_frames=bu,onset_frame=bu[0] if bu else None,flash_start_out=2964,
  expected_onset=2964+5.7,onset_error_frames=(bu[0]-(2964+5.7)) if bu else None,
  bed_only_max_hf_dB_2900_3000=round(float(fb_[2899:3000].max()),1),bed_only_hf_at_v1_wrong_spot=round(float(fb_[2908:2920].max()),1),
  bed_bursts_anywhere=[i+1 for i in range(len(fb_)) if fb_[i]>float(np.median(fb_))+20])
out['shutter_check']=s2
for nm,j in [('join_2_3_rows',(np.concatenate([fb,bed[:8*R]]),np.concatenate([fv,v[:8*R]]))),('join_3_4_rows',(np.concatenate([bed[-8*R:],b4[:8*R]]),np.concatenate([v[-8*R:],v4])))]:
    b_,v_=j; out[nm]=[(round(t/R-8,1),round(20*np.log10(np.sqrt((b_[t:t+R//2]**2).mean())+1e-12),1),round(20*np.log10(np.sqrt((v_[t:t+R//2]**2).mean())+1e-12),1)) for t in range(0,16*R,R//2)]
json.dump(out,open(H+'unit3-ravi-v2/deliver/QA-audio.json','w'),indent=1,default=str)
print(json.dumps(s2)); print(out['join_2_3_rows']); print(out['join_3_4_rows'])
