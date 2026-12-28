"""Derive frame markers without changing the source timing."""
import json,pathlib
p=pathlib.Path(__file__).resolve().parent
s=p/'unit7-build/spec'
speech=json.loads((p.parent/'audio-work/speech.json').read_text())
m=json.loads((s/'map.json').read_text());r=json.loads((s/'render.json').read_text())
t=speech['preroll'];times={}
for b in speech['beats']:
 times[b['id']]=round(t,6);t+=b['samples']/speech['rate']+b['after']
import math
m['frames']=math.ceil(t*30-.000001)
m['cues']=times
r.update(name='07 • Houseness and concept space',frame_end=m['frames'],markers=[[k+'  '+b['text'][:38],round(times[k]*48000)//1600+1] for b in speech['beats'] for k in [b['id']]])
for k,v in [('render',r),('map',m)]: (s/(k+'.json')).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
print(m['frames'],times)
