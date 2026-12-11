import json,glob,subprocess,re
W='wt/system/scenes/'
files=[W+'section-zero-b001-035.final.json']+sorted(glob.glob(W+'section-zero/b0[1-3]*.json'))
assets={}
for f in files: assets.update(json.load(open(f)).get('assets',{}))
def speech(path):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','silencedetect=n=-45dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path],capture_output=True,text=True).stdout)
    st=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    on=en[0] if st and st[0]<=0.01 and en else 0.0
    off=st[-1] if st and (len(st)>len(en) or (en and abs(en[-1]-d)<0.02)) else d
    return on,off,d
out={}
ids={f'voice-{n}':f'B0{n}' for n in range(13,21)}
ids.update({f'voice-0{n}':f'B0{n}' for n in range(21,32)}); ids['take-30']='B030'
for f in files:
    d=json.load(open(f))
    for k,v in (d.get('audio_runs') or {}).items():
        for c in v:
            if c['id'] in ids:
                src=W+assets[c['asset']]['src']
                on,off,dur=speech(src); t0=c['time'][0]
                trim=c.get('trim',0) or c.get('offset',0) or 0
                out[ids[c['id']]]=dict(clip=c['id'],file=f.split('/')[-1],time=c['time'],src=src,trim=trim,s=round(t0+on-trim,3),e=round(t0+off-trim,3),keys=[k for k in c if k not in('why',)])
for b in sorted(out): print(b,out[b]['clip'],out[b]['time'],out[b]['s'],out[b]['e'],out[b]['keys'])
json.dump(out,open('old_speech.json','w'),indent=1)
new={}
for r in json.load(open('lines.json')):
    on,off,dur=speech('wav/'+r['file']); new[r['beat']]=dict(file=r['file'],on=on,off=off,dur=dur)
json.dump(new,open('new_speech.json','w'),indent=1)
for b in sorted(new): print(b,'new',new[b], 'old speech',round(out[b]['e']-out[b]['s'],2),'need',round((new[b]['off']-new[b]['on'])-(out[b]['e']-out[b]['s']),2))
