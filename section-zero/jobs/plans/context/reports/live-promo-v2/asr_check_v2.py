import json,subprocess,re,sys,os,numpy as np
from faster_whisper import WhisperModel
base='cand2/system/scenes/'
r=json.load(open(base+'section-zero-b001-035.final.json'))
assets=dict(r['assets'])
beats={};runs=[]
for inc in r['beats']:
    f,_,_=inc['$include'].partition('#'); fr=json.load(open(base+f))
    for b in fr['beats']: beats[b['id']]=b
    for k,v in fr.get('audio_runs',{}).items(): runs+=v
    assets.update({k:v for k,v in fr.get('assets',{}).items()})
want=sys.argv[1:]
m=WhisperModel('small.en',device='cpu',compute_type='int8')
def syl(w):
    w=w.lower(); w=re.sub(r'[^a-z]','',w)
    if not w: return 0
    v=re.findall(r'[aeiouy]+',w); n=len(v)
    if w.endswith('e') and not w.endswith(('le','ee')) and n>1: n-=1
    return max(1,n)
def norm(s): return re.sub(r"[^a-z0-9 ]","",s.lower().replace('’',"'").replace("'",'').replace('-',' ')).split()
out=[]
for bid in want:
    b=beats[bid]; nar=b['written']['narration']
    clips=[c for c in runs if bid.lower().replace('.','-') in c['id'].lower() or c['id'].lower().endswith(bid[1:].lower()) ]
    clips=[c for c in runs if b['start']-0.01<=c['time'][0]<b['end']-0.01 and 'voice' in c['id']]
    text='';speech=0;files=[]
    for c in clips:
        aid=(c.get('voices') or {}).get('ravi') or c['asset']
        src=assets[aid]['src']; files.append(src)
        p=base+src
        pcm=subprocess.run(['ffmpeg','-v','quiet','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout
        a=np.frombuffer(pcm,np.float32)
        segs,_=m.transcribe(a,beam_size=5,language='en',vad_filter=False)
        segs=list(segs); text+=' '+' '.join(s.text.strip() for s in segs)
        # speech-only duration via silencedetect
        sd=subprocess.run(['ffmpeg','-v','info','-i',p,'-af','silencedetect=noise=-35dB:d=0.05','-f','null','-'],capture_output=True,text=True).stderr
        dur=len(a)/16000; sil=sum(float(x) for x in re.findall(r'silence_duration: ([0-9.]+)',sd)); speech+=dur-sil
    W=norm(nar); A=norm(text)
    exact=W==A
    nsyl=sum(syl(w) for w in nar.split())
    out.append({'beat':bid,'files':files,'narration':nar,'asr':text.strip(),'exact':exact,'diff':[w for w in W if w not in A]+['+'+w for w in A if w not in W],'speech_s':round(speech,2),'syl':nsyl,'pace':round(nsyl/speech,2) if speech else None})
    print(json.dumps(out[-1]),flush=True)
json.dump(out,open('asr_results_v2.json','w'),indent=1)
