#!/usr/bin/env python3
"""J0069: replace B013-B031 voice clips with Ravi takes and insert time per beat so speech fits (old inter-line gaps kept).
Runs IN PLACE on scenes dir given (root + fragments). Re-runnable on a fresh head."""
import json,glob,subprocess,re,sys,os,shutil
SC=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=f'{SC}/section-zero-b001-035.final.json'
TI=f'{HERE}/time_insert.py'
def load(f): return json.load(open(f))
def save(f,d): open(f,'w').write(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
def speech(path,ss=0.0):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','silencedetect=n=-45dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path],capture_output=True,text=True).stdout)
    st=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    segs=[];cur=0.0  # speech segments = complement of silences
    for i,s in enumerate(st):
        if s>cur+0.01: segs.append((cur,s))
        cur=en[i] if i<len(en) else d
    if cur<d-0.01: segs.append((cur,d))
    segs=[(a,b) for a,b in segs if b>ss]
    return segs[0][0] if segs[0][0]>ss else ss, segs[-1][1], d
IDS={f'voice-{n}':f'B0{n}' for n in range(13,21)}; IDS.update({f'voice-0{n}':f'B0{n}' for n in range(21,32)}); IDS['take-30']='B030'
lines={r['beat']:r for r in load(f'{HERE}/lines.json')}
frags=sorted(glob.glob(f'{SC}/section-zero/b0[1-3]*.json'))
assets={}
for f in [ROOT]+frags: assets.update(load(f).get('assets',{}))
# 1. old speech positions + remove old clips (remember slot: file, run, index)
old={}
for f in frags:
    d=load(f); ch=False
    for run,clips in (d.get('audio_runs') or {}).items():
        keep=[]
        for c in clips:
            if c['id'] in IDS:
                b=IDS[c['id']]; ss=c.get('sourceStart',0) or 0
                on,off,_=speech(SC+'/'+assets[c['asset']]['src'],ss)
                old[b]=dict(file=f,run=run,clip=c,s=c['time'][0]+on-ss,e=min(c['time'][1],c['time'][0]+off-ss))
                ch=True
            else: keep.append(c)
        d['audio_runs'][run]=keep
    if ch: save(f,d)
order=sorted(old)
CH={'B015','B027','B030'}
FS={x['id']:x['text'] for x in load(f'{HERE}/../P062-full-video/final_script.json') if isinstance(x,dict) and 'id' in x} if isinstance(load(f'{HERE}/../P062-full-video/final_script.json'),list) else {x['id']:x['text'] for x in (load(f'{HERE}/../P062-full-video/final_script.json').get('beats') or load(f'{HERE}/../P062-full-video/final_script.json').get('lines'))}
new={}
for b in order:
    on,off,dur=speech(f'{HERE}/wav/'+lines[b]['file']); new[b]=dict(on=on,off=off,dur=dur)
# 2. inserts
inserts=[]
def shift(t0,delta):
    for b in order:
        for k in('s','e'):
            if old[b][k]>=t0-1e-6: old[b][k]+=delta
for i,b in enumerate(order):
    need=(new[b]['off']-new[b]['on'])-(old[b]['e']-old[b]['s'])
    if b not in CH or need<=0.04: continue  # unchanged lines are length-matched (±3%) to the Hadi take: no time change
    need=round(need+0.005,2)
    lo=old[b]['s']+0.2; hi=(old[order[i+1]]['s']-0.15) if i+1<len(order) else old[b]['e']+1.0
    e=old[b]['e']; cands=sorted({round(round(e/0.05)*0.05+k*0.05,2) for k in range(-200,200)},key=lambda t:(abs(t-e-0.15)))
    cands=[t for t in cands if lo<=t<=hi]
    chosen=None
    for T in cands[:160]:
        if os.path.exists('/tmp/j69_ti.json'): os.remove('/tmp/j69_ti.json')
        r=subprocess.run([sys.executable,TI,ROOT,'--at',str(T),'--delta',str(need),'--extend-audio','^score-','--dry-run','--report','/tmp/j69_ti.json'],capture_output=True,text=True)
        try: rep=load('/tmp/j69_ti.json')
        except Exception: print('TI error',T,r.stdout[-300:],r.stderr[-300:],file=sys.stderr); continue
        if not rep['flags']: chosen=T; break
    if chosen is None:
        print('NO SAFE POINT',b,need,lo,hi,file=sys.stderr); sys.exit(2)
    subprocess.run([sys.executable,TI,ROOT,'--at',str(chosen),'--delta',str(need),'--extend-audio','^score-','--report',f'/tmp/j69_ti_{b}.json'],check=True,capture_output=True)
    rep=load(f'/tmp/j69_ti_{b}.json')
    inserts.append(dict(beat=b,at=chosen,delta=need,warnings=rep['warnings']))
    shift(chosen,need)
    print(b,'insert',need,'at',chosen,'warn',len(rep['warnings']),flush=True)
# 3. place new clips
SRC='assets/voice/lines/placeholder-ravi/'
VAR=[]
for b in order:
    o=old[b]; d=load(o['file']); L=lines[b]; aid='ravi-'+b.lower()
    note=("RAVI-ONLY: wording changed (Hadi 02:41-02:43, P062 final_script); Hadi clone take pending. Ravi TTS placeholder, never ships." if b in CH else
          f"RAVI variant of an unchanged line, length-matched to the Hadi take within 3% (speech span {L.get('span')} s vs {L.get('target')} s); HADI variant = asset '{o['clip']['asset']}' ({assets[o['clip']['asset']]['src']}), clip window {o['clip']['time']}. P063 voice modes convert this to variants.")
    d.setdefault('assets',{})[aid]={'src':SRC+L['file'],'note':note}
    VAR.append(dict(beat=b,clip=o['clip']['id'],ravi=SRC+L['file'],hadi=None if b in CH else assets[o['clip']['asset']]['src'],hadi_asset=None if b in CH else o['clip']['asset'],hadi_clip_time=None if b in CH else o['clip']['time'],hadi_clip=None if b in CH else {k:v for k,v in o['clip'].items() if k not in('id',)},mode='ravi-only' if b in CH else 'both'))
    t0=round(o['s']-new[b]['on'],4); c={'id':o['clip']['id'],'asset':aid,'time':[t0,round(t0+new[b]['dur'],4)],'gain':0.871,'fadeIn':0.01,'fadeOut':0.02,'fadeCurve':'linear',
      'why':f"{b} Ravi placeholder take (tts speed {L['speed']}, {L['pace']} syl/s), speech onset {o['s']:.3f} (old onset kept, later lines shifted by inserts). Gain -1.2 dB so the mix peaks below -1 dBFS."}
    d['audio_runs'][o['run']].append(c); d['audio_runs'][o['run']].sort(key=lambda c:c['time'][0] if isinstance(c['time'][0],(int,float)) else 0)
    for bt in d.get('beats',[]):
        if bt['id']==b and b in FS: bt['written']['narration']=FS[b]
    save(o['file'],d)
json.dump(VAR,open(f'{HERE}/voice_variants.json','w'),indent=1)
json.dump(dict(inserts=inserts,old={b:{k:v for k,v in old[b].items() if k!='clip'} for b in order},new=new),open(f'{HERE}/retime_report.json','w'),indent=1)
print('total inserted',round(sum(x['delta'] for x in inserts),2))
