#!/usr/bin/env python3
"""J0196: simulate audio.js voice pick per mode over every voice clip in the included scene.
usage: sim_modes.py SYSTEM_DIR [--table out.md]"""
import json,sys,pathlib
S=pathlib.Path(sys.argv[1]); sys.path.insert(0,str(S/'capture')); import scene_include
spec=scene_include.load(S/'scenes/section-zero-b001-035.final.json')
A=spec['assets']; vm=spec['voice_modes']
clips=[]
def walk(o):
    if isinstance(o,dict):
        if 'asset' in o and 'time' in o and isinstance(o.get('asset'),str): clips.append(o)
        for k,v in o.items():
            if k!='voices': walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(spec.get('audio',{})); walk(spec.get('audio_runs',{}))
def src(aid): return str(A.get(aid,{}).get('src',aid))
def speaker(path):
    p=path.lower()
    if 'ravi' in p: return 'ravi'
    if 'voice' in p or 'line' in p: return 'hadi'
    return None
rows=[];bad={m:[] for m in vm['modes']}
for c in clips:
    base=src(c['asset'])
    if speaker(base) is None and not c.get('voices'): continue   # music/sfx
    r={'id':c.get('id'),'t':c['time'][0]}
    for m,M in vm['modes'].items():
        if c.get('voices'):
            k=next((k for k in M['order'] if c['voices'].get(k)),None)
            v=c['voices'].get(k) if k else None; a=v if isinstance(v,str) else (v or {}).get('asset')
            p=src(a) if a else '(silent)'
        else: p=base
        sp=speaker(p) or '?'; r[m]=(sp,p.split('/')[-1])
        if m=='ravi' and sp!='ravi': bad[m].append((c.get('id'),round(c['time'][0],2),p.split('/')[-1]))
    rows.append(r)
rows.sort(key=lambda r:r['t'])
print('voice clips',len(rows))
for m in vm['modes']: print(m,'counts',{s:sum(1 for r in rows if r[m][0]==s) for s in ('hadi','ravi','?')})
print('RAVI-MODE NON-RAVI:',bad['ravi'])
if '--table' in sys.argv:
    out=open(sys.argv[sys.argv.index('--table')+1],'w'); out.write('| clip | start s | mixed | ravi |\n|---|---|---|---|\n')
    for r in rows: out.write(f"| {r['id']} | {r['t']:.2f} | {r['mixed'][0]} ({r['mixed'][1]}) | {r['ravi'][0]} ({r['ravi'][1]}) |\n")
