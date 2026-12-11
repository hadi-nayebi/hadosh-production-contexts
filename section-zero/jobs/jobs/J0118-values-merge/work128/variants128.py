"""J0128: voice variants for B013-B031 per compiler/v2/VOICE_MODES.md.
Unchanged wording: asset/time = Hadi take (default mode 'mixed' picks it), voices {hadi: <asset>, ravi: {Ravi take fields}}.
Changed wording (B015/B027/B030): asset = Ravi take, voices {hadi: null, ravi: <asset>}.
Hadi clip times are old-timeline; shifted by the P051 inserts (+7.70 s at 170.9, +2.79 s at 202.4 new-timeline)."""
import json,glob,sys
SC=sys.argv[1]; V={v['clip']:v for v in json.load(open(sys.argv[2]))}
def sh(t):
    t+=7.7 if t>=170.9-1e-9 else 0
    t+=2.79 if t>=202.4-1e-9 else 0
    return round(t,6)
n=0
for f in sorted(glob.glob(SC+'/section-zero/b0[1-3]*.json')):
    d=json.load(open(f)); ch=False
    for run,cl in (d.get('audio_runs') or {}).items():
        for c in cl:
            v=V.get(c['id'])
            if not v or 'voices' in c: continue
            if v['mode']=='ravi-only':
                c['voices']={'hadi':None,'ravi':c['asset'],'previous':None}
                c['why']+=' Voices (J0128): wording changed, Ravi take only until a clone of this wording exists.'
            else:
                h=v['hadi_clip']; rv={k:c[k] for k in ('asset','time','gain','fadeIn','fadeOut','fadeCurve','sourceStart') if k in c}
                for k in ('fadeIn','fadeOut','fadeCurve','sourceStart','gain'): c.pop(k,None)
                c['asset']=h['asset']; c['time']=[sh(h['time'][0]),sh(h['time'][1])]
                for k in ('gain','fadeIn','fadeOut','fadeCurve','sourceStart'):
                    if k in h: c[k]=h[k]
                c['voices']={'hadi':h['asset'],'ravi':rv,'previous':None}
                c['why']='Voices (J0128): Hadi take of unchanged wording (default, mixed mode); Ravi take length-matched ±3% for Ravi-only mode. '+c['why']
            n+=1; ch=True
    if ch: open(f,'w').write(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
print('clips',n)
