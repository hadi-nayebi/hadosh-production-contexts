"""Analytic review from JSON: voice clips B013-B031 order, gaps, overlaps, narration vs final script; builds a voice-only mix with ffmpeg for ASR."""
import json,glob,sys,subprocess
SC=sys.argv[1]; R=json.load(open('retime_report.json'))
fs={x['id']:x['text'] for x in json.load(open('../P062-full-video/final_script.json')) if isinstance(x,dict)}
clips=[];beats={}
assets={}
for f in [SC+'/section-zero-b001-035.final.json']+sorted(glob.glob(SC+'/section-zero/*.json')):
    d=json.load(open(f)); assets.update(d.get('assets',{}))
    for r,c in (d.get('audio_runs') or {}).items():
        for x in c:
            if isinstance(x.get('time',[None])[0],(int,float)) and 55<x['time'][0]<215 and not x['id'].startswith('score'): clips.append((x['time'][0],x['time'][1],x['id'],x['asset'],x.get('gain',1)))
    for b in d.get('beats',[]):
        if isinstance(b,dict) and 'id' in b: beats[b['id']]=(b.get('written') or {}).get('narration')
clips.sort()
bad=[b for b in fs if b in beats and 'B013'<=b<='B031' and beats[b]!=fs[b]]
print('narration mismatches',bad)
for a,b in zip(clips,clips[1:]):
    print(f"{a[2]:14s} {a[0]:8.3f}-{a[1]:8.3f} {a[3]:22s} next gap {b[0]-a[1]:+.2f}")
# voice-only mix
inp=[];flt=[]
for i,(t0,t1,cid,aid,g) in enumerate(clips):
    inp+=['-i',SC+'/'+assets[aid]['src']]; flt.append(f"[{i}:a]atrim=0:{t1-t0:.4f},volume={g},adelay={int((t0-55)*1000)}:all=1[a{i}]")
flt.append(''.join(f'[a{i}]' for i in range(len(clips)))+f'amix=inputs={len(clips)}:normalize=0[o]')
subprocess.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(flt),'-map','[o]','-ac','1','-ar','16000','check/voice_55.wav'],check=True)
print('wrote check/voice_55.wav')
