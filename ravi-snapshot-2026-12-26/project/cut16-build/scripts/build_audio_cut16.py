"""Cut 16 film audio (Hadi Dec 23 02:55: music must not drop at the Unit 1->2 join).
Each unit's music bed = ONE untouched run of its own score (volume only). Joins:
 1->2: Unit 2 score enters at film 42.0 s (96 frames before the join); 1.0 s equal-power crossfade
       (Unit 1 score x cos, Unit 2 score x sin) over 42.0-43.0 s, where Unit 1's own baked-in fade has already reached ~-60 dB.
 2->3: Unit 2 score now plays to its natural end (92.733 s) at film 134.733 s; Unit 3 score starts there
       (the authored Cut 13 score-to-score handoff), i.e. 62 frames before the picture join.
 3->4, 4->5, 5->6: unchanged handoffs, all shifted 62 frames earlier with the cascade.
 Film end: Unit 6 score (with its authored fade-out) ends 62 frames before the last frame.
Reason: all six scores together (518.0 s) are 1.07 s shorter than the film (519.07 s); without repeating
music some music-free time must exist. It is placed after Unit 6's authored fade-out at the film end.
Voice is identical: U1/U2 from their exact stems; U3-U6 = Cut 15 decoded mix minus the measured score contribution."""
import numpy as np, soundfile as sf, json, os, sys
P=os.path.expanduser('~/workspace/projects/section-zero-blender/'); os.chdir(P)
R=48000; SPF=1600
B=[0,1356,4104,8249,10157,13232,15572]          # unit start frames (0-based) and end
N=B[-1]*SPF
SC={1:'unit1-final/work/snd/01/score.wav',**{u:f'unit1-final/work/snd/0{u}/u{u}-score.wav' for u in range(2,7)}}
def rd(p):
    a,r=sf.read(p,dtype='float64'); assert r==R; return a if a.ndim==2 else a[:,None].repeat(2,1)
G=json.load(open('cut16-build/logs/music_gain.json')); g={1:1.0,2:1.0,**{int(k):v['g_med'] for k,v in G.items()}}
# ---- voice ----
voice=np.zeros((N,2))
v1=rd('unit1-final/work/u1-final-mix.wav')-rd('unit1-final/work/u1-final-mix-music-bed.wav'); voice[0:len(v1)]+=v1
v2=rd('unit2-ravi-v1/work/audio/u2-v1.wav')-rd('unit2-ravi-v1/work/audio/u2-v1-music-bed.wav'); voice[B[1]*SPF:B[1]*SPF+len(v2)]+=v2
A='work/cut15/Audio/'; groups={3:[4,5,6],4:[7,8],5:[9,10,11],6:[12,13]}
for u,ix in groups.items():
    m=np.concatenate([sf.read(f'{A}Mix-{i:02}.flac',dtype='float64')[0] for i in ix]); s=rd(SC[u])[:len(m)]
    voice[B[u-1]*SPF:B[u-1]*SPF+len(m)]+=m-g[u]*s
# ---- music ----
bed=np.zeros((N,2)); runs={}
xf0=int(42.0*R); xf=R    # crossfade start, length
th=np.linspace(0,np.pi/2,xf)
s1=rd(SC[1])*g[1]; e1=np.ones(len(s1)); e1[xf0:xf0+xf]=np.cos(th); e1[xf0+xf:]=0
bed[:len(s1)]+=s1*e1[:,None]; runs[1]=dict(start_s=0.0,offset=0,len_s=len(s1)/R,gain=g[1],env='cos fade 42.0-43.0 s (crossfade)')
SHIFT=62
start={2:xf0, **{u:(B[u-1]-SHIFT)*SPF for u in range(3,7)}}
for u in range(2,7):
    s=rd(SC[u])*g[u]; a=start[u]; n=min(len(s),N-a); env=np.ones(n)
    if u==2: env[:xf]=np.sin(th)
    bed[a:a+n]+=s[:n]*env[:,None]
    runs[u]=dict(start_s=a/R,start_frame_film=a/SPF+1,offset=0,len_s=len(s)/R,used_s=n/R,gain=g[u],env='sin fade-in first 1.0 s' if u==2 else 'none',ends_s=(a+n)/R)
mix=bed+voice
os.makedirs('cut16-build/work',exist_ok=True)
sf.write('cut16-build/work/film-mix.wav',mix,R,subtype='FLOAT'); sf.write('cut16-build/work/film-bed.wav',bed,R,subtype='FLOAT'); sf.write('cut16-build/work/film-voice.wav',voice,R,subtype='FLOAT')
json.dump(dict(runs=runs,peak=float(np.abs(mix).max()),samples=N),open('cut16-build/logs/audio_build.json','w'),indent=1)
print(json.dumps(runs,indent=1)); print('peak',np.abs(mix).max())
