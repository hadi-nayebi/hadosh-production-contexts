import sys,os,json
import numpy as np, soundfile as sf
H=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0,H+'/kit'); import audio as KA
from timing import remap_fn
PAUSES=[(318,10),(655,-27),(760,8),(1160,9),(1272,-9),(1272,-8),(1514,17),(1785,20)]
FR=1928; total=FR*1600
bed,r=sf.read(H+'/clean-music/units/u4-clean-bed.wav',dtype='float64'); assert r==48000 and len(bed)==total, (r,len(bed))
fx,r=sf.read(H+'/clean-music/units/u4-effects.wav',dtype='float64'); assert r==48000 and len(fx)==total
mix=bed+fx
strips=json.load(open(H+'/work/cut16/opening/sound/u4-strips.json'))['strips']
W=remap_fn(PAUSES); placed=[]
for st in strips:
    t,rr=sf.read(H+'/unit1-final/work/snd/04/'+st['id']+'.wav',dtype='float64'); assert rr==48000
    if t.ndim==2: t=t.mean(1)
    a=(W(st['start'])-1)*1600; t=t[:total-a]; mix[a:a+len(t)]+=t[:,None]
    placed.append(dict(id=st['id'],old=st['start'],new=W(st['start'])))
out=H+'/unit4-ravi-v1/work/audio/u4-v1.wav'
sf.write(out,mix,48000,subtype='PCM_24')
sf.write(out.replace('.wav','-music-bed.wav'),bed,48000,subtype='PCM_24')
log=dict(frames=FR,pauses=PAUSES,takes=placed,peak=float(abs(mix).max()),
 bed='clean-music/units/u4-clean-bed.wav (J9 plan P2, recording 178.640-242.907s, seamless from Unit3)',
 effects='clean-music/units/u4-effects.wav shutter sample 1104043 gain 0.346',
 loudness=KA.loudness(out),clicks=KA.clicks(out))
json.dump(log,open(out.replace('.wav','.json'),'w'),indent=1)
print(json.dumps(log,indent=1))
