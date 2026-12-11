"""J0128 pre-step: a cue used both directly in node (local/film) tracks AND as the base of scene-time cues cannot be moved
by time_insert (flag cue-used-in-two-time-domains). Give the scene-time derived cues their own copy '<cue>-g' (same value),
so the local uses stay on the film clock (hold) and the scene uses shift. Generic over fragments; frames unchanged."""
import json,glob,sys
SC=sys.argv[1]; names=sys.argv[2].split(',')
for f in sorted(glob.glob(SC+'/section-zero/*.json')):
    t=open(f).read(); d=json.loads(t); cues=d.get('cues') or {}; ch=0
    for n in names:
        if n not in cues: continue
        for k,v in list(cues.items()):
            if isinstance(v,list) and v and v[0]==n: v[0]=n+'-g'; ch+=1
            elif v==n: cues[k]=n+'-g'; ch+=1
        if ch: cues[n+'-g']=cues[n]
    if ch:
        d['cues']=dict(sorted(cues.items())); open(f,'w').write(json.dumps(d,ensure_ascii=False,indent=1)+'\n'); print('presplit',f.split('/')[-1],ch,'derived cues')
