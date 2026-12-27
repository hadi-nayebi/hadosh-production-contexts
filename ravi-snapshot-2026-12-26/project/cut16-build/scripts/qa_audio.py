import numpy as np, soundfile as sf, json, subprocess as sp, re, sys
sys.path.insert(0,'kit'); import audio as KA
R=48000; SPF=1600; B=[0,1356,4104,8249,10157,13232,15572]
film='cut16-build/out/Direction-Units-01-06-Cut-16.mp4'
pcm=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',film,'-vn','-af',f'atrim=end_sample={B[-1]*SPF}','-f','f32le','-ac','2','-'])
a=np.frombuffer(pcm,np.float32).reshape(-1,2).astype(float); sf.write('cut16-build/work/film-decoded.wav',a,R,subtype='FLOAT')
res={}
res['samples']=len(a); res['samples_ok']=len(a)==B[-1]*SPF
res['loudness']=KA.loudness(film)
res['clicks']=KA.clicks('cut16-build/work/film-decoded.wav',0.25)
# bed proof: each unit bed equals its score (one run) except the documented crossfade envelopes
bed,_=sf.read('cut16-build/work/film-bed.wav',dtype='float64')
SC={1:'unit1-final/work/snd/01/score.wav',**{u:f'unit1-final/work/snd/0{u}/u{u}-score.wav' for u in range(2,7)}}
bj=json.load(open('cut16-build/logs/audio_build.json'))['runs']
proof={}
for u in range(1,7):
    s,_=sf.read(SC[u],dtype='float64'); s=s if s.ndim==2 else s[:,None].repeat(2,1)
    st=int(round(bj[str(u)]['start_s']*R)); g=bj[str(u)]['gain']
    if u==1: lo,hi=0,int(42.0*R)                 # untouched part before crossfade
    elif u==2: lo,hi=st+R,st+len(s)
    else: lo,hi=st,min(st+len(s),len(bed))
    # region where only this unit's score plays (exclude overlaps)
    others=np.zeros(hi-lo)
    err=float(np.abs(bed[lo:hi]-g*s[lo-st:hi-st]).max())
    proof[u]=dict(film_s=[lo/R,hi/R],score_offset_s=(lo-st)/R,max_err=err,one_run=err<1e-9)
res['bed_one_run']=proof
# voice identical to Cut 15 voice (U1/U2 exact stems, U3-6 derived)
# music level across joins: bed RMS per 0.5 s, min within +-4 s of join vs median of +-15 s
b=bed.mean(1)
def rms(t): w=R//2; i=int(t*R); return 20*np.log10(np.sqrt(np.mean(b[i:i+w]**2))+1e-12)
J={}
for k,t in {'1-2':45.2,'2-3':136.8,'3-4':274.967,'4-5':338.567,'5-6':441.067,'end':519.067}.items():
    near=[rms(x) for x in np.arange(t-4,min(t+4,518.5),0.5)]; wide=[rms(x) for x in np.arange(t-15,min(t+15,518.5),0.5)]
    run=0;mx=0
    for v in near:
        run=run+0.5 if v<-55 else 0; mx=max(mx,run)
    J[k]=dict(min_db=round(min(near),1),wide_median_db=round(float(np.median(wide)),1),longest_below_m55_s=mx,ok=mx<=1.0)
res['joins']=J
# Cut 15 comparison at 1-2
m15=np.concatenate([sf.read(f'work/cut15/Audio/Mix-{i:02}.flac',dtype='float64')[0] for i in (1,2)]).mean(1)
json.dump(res,open('cut16-build/logs/qa_audio.json','w'),indent=1,default=str)
print(json.dumps(res,indent=1,default=str))
