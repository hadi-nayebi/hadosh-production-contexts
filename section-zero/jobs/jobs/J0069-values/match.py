"""Length-match Ravi takes of UNCHANGED lines to the Hadi takes' speech span (±3%), native TTS speed only (no stretch)."""
import json,glob,subprocess,os,sys,re
SC='base'
def load(f): return json.load(open(f))
exec('def speech'+open('retime.py').read().split('def speech')[1].split('IDS=')[0])
IDS={f'voice-{n}':f'B0{n}' for n in range(13,21)}; IDS.update({f'voice-0{n}':f'B0{n}' for n in range(21,32)}); IDS['take-30']='B030'
assets={}
frs=sorted(glob.glob(SC+'/section-zero/b0[1-3]*.json'))
for f in [SC+'/section-zero-b001-035.final.json']+frs: assets.update(load(f).get('assets',{}))
hadi={}
for f in frs:
  for run,clips in (load(f).get('audio_runs') or {}).items():
    for c in clips:
      if c['id'] in IDS:
        ss=c.get('sourceStart',0) or 0; on,off,_=speech('wt/system/scenes/'+assets[c['asset']]['src'],ss)
        off=min(off, ss+c['time'][1]-c['time'][0])
        hadi[IDS[c['id']]]=dict(src=assets[c['asset']]['src'],span=off-on)
json.dump(hadi,open('hadi_spans.json','w'),indent=1)
L=load('lines.json'); CH={'B015','B027','B030'}
for r in L:
  if r['beat'] in CH: continue
  tgt=hadi[r['beat']]['span']
  for it in range(5):
    on,off,d=speech('wav/'+r['file']); cur=off-on; err=cur/tgt-1
    r['span']=round(cur,3); r['target']=round(tgt,3); r['err']=round(err*100,1)
    if abs(err)<=0.025: break
    r['speed']=max(60,min(220,round(r['speed']*cur/tgt)))
    subprocess.run(['/opt/hatch/bin/tts','speak','--speed',str(r['speed']),'--text',r['text'],'--output',os.path.abspath(f"raw/{r['beat']}.mp3")],check=True,capture_output=True)
    subprocess.run([sys.executable,'process.py','--only',r['beat']],check=True,capture_output=True)
  print(r['beat'],r['speed'],r['span'],r['target'],r['err'],flush=True)
  json.dump(L,open('lines.json','w'),indent=1)
