"""U5-GEN-INPUTS retime map: v7A (3236 f, the Unit 5 Hadi watched) -> GEN basis.
Voice only moves (room tone inserted inside measured silences); picture keys remap with
kit/timing.remap (RD-U5-TIME), never re-baked. Music stays one continuous run (only its end extends).
Reads pauses.json (measured on the voice stem), writes retime.json + chunks-gen.json. Read-only.
Run from PROJ: python3 work/u5-gen-inputs/retime.py > work/u5-gen-inputs/retime.log"""
import json, math
P='/home/hatch/workspace/projects/section-zero-blender/'
R=json.load(open(P+'work/u5-gen-inputs/pauses.json'))
FR=30
KEEP={ (240,350):'B049.1 silent lift, transcript beat (Cut 16 inventory U5-07): intentional',
       (1086,1177):'"Look closer." 3 s beat specified in the locked transcript (U5-28): intentional',
       (1594,1621):'sentence gap before the A/B/C line slot (aligner swallowed the line into "or"): 0.933 s IN',
       (1715,1742):'sentence gap after the A/B/C line slot: 0.933 s IN',
       (2088,2129):'section shift local->shared ("when we need it." -> "On the tray"): idea 1.10-1.50, 1.400 s IN',
       (2952,2984):'section turn ("come back to that." -> "Now look back"): idea 1.10-1.50, 1.100 s IN'}
TARGET={'sentence':21,'rhetorical':48}
edits=[]; rows=[]
for r in R:
    key=(r['first'],r['last']); f=r['frames']
    if key in KEEP:
        rows.append(dict(r,decision='keep',reason=KEEP[key],delta=0)); continue
    if r['kind'] in TARGET and r['verdict']=='UNDER':
        d=TARGET[r['kind']]-f
        at=(r['first']+r['last'])//2
        edits.append([at,d]); rows.append(dict(r,decision=f'+{d} f to {TARGET[r["kind"]]} f',reason='below researched floor; voice moves only',delta=d,edit_at=at))
    elif r['verdict']=='OVER':
        raise SystemExit(f'UNHANDLED OVER pause {key}: name a decision')
    else:
        rows.append(dict(r,decision='keep',reason='in range or mid-sentence/edge',delta=0))
assert all(isinstance(d,int) and d>0 for _,d in edits)
def new(f):
    return f+sum(d for at,d in edits if at<f)
total_old=3236; total_new=new(total_old)
print('edits',len(edits),'sum',f'+{sum(d for _,d in edits)}','old',total_old,'new',total_new,'seconds',round(total_new/FR,3))
for at,d in edits: print(f'  edit at v7 f{at} +{d}')
for r in rows: print(f"{r['first']:5d}-{r['last']:5d} {r['seconds']:.3f} s {r['kind']:10s} {r['verdict']:5s} {r['decision']:<16s} {r['before']!r}->{r['after']!r}")
# chunks: CHUNKS.json U5 (v7 basis) mapped, then parity snapped: odd start / even end
C=json.load(open(P+'draft/CHUNKS.json'))
u5=[u for u in C['units'] if u['unit']==5][0]
assert u5['frames']==total_old
out=[]; prev_end=0
# Re-plan of the tail: CHUNKS gave C5 = B054+B055 (27.6 s, 31.1 s after retime) and C6 = B056 alone (9.3 s,
# flagged). Split at the real scene break inside B055, "Let's make up a word" (v7 2537: wire boats exit,
# word card enters, old U5-44/45), and give B056 to the word-study chunk: C5 = B054 + B055a, C6 = B055b + B056.
src=[dict(c) for c in u5['chunks'][:5]]
src[4]['beats']=['B054','B055']; src[4]['frame_end']=2536
src.append(dict(chunk='U5-C6',frame_start=2537,frame_end=3236,beats=['B055','B056'],words_at_start="Let's make up a word for it."))
src[4]['split_note']='B055 split across C5/C6 at "Let\'s make up a word" (scene break)'
for c in src:
    if c['frame_start']>1:
        # boundary = middle of the measured voice silence at/just before the CHUNKS onset
        # (CHUNKS onsets came from the aligner and can sit inside a word, e.g. U5-C3 1067 vs "Look" 1065)
        sil=[r for r in R if r['first']<=c['frame_start']+3 and r['kind'] not in ('head','tail')]
        r=max(sil,key=lambda r:r['first'])
        assert c['frame_start']-r['last']<40, (c['chunk'],r)
        a,b=new(r['first']),new(r['last']); s=(a+b)//2
        if s%2==0: s+=1 if s+1<=b else -1
        c['silence_v7']=[r['first'],r['last']]
    else: s=1
    out.append(dict(chunk=c['chunk'],beats=c['beats'],v7=[c['frame_start'],c['frame_end']],gen_start=s,words_at_start=c['words_at_start'],boundary_silence_v7=c.get('silence_v7'),note=c.get('split_note','')))
for i,c in enumerate(out):
    c['gen_end']=(out[i+1]['gen_start']-1) if i+1<len(out) else total_new
    if c['gen_end']%2: raise SystemExit(f"parity: {c['chunk']} ends odd {c['gen_end']}")
    c['frames']=c['gen_end']-c['gen_start']+1; c['seconds']=round(c['frames']/FR,2)
    print(f"{c['chunk']} v7 {c['v7'][0]}-{c['v7'][1]} -> GEN {c['gen_start']}–{c['gen_end']} {c['frames']} f {c['seconds']} s beats {c['beats']}")
assert out[0]['gen_start']==1 and out[-1]['gen_end']==total_new
assert all(out[i]['gen_end']+1==out[i+1]['gen_start'] for i in range(len(out)-1))
long=[c['chunk'] for c in out if not (9<=c['seconds']<=31)]
print('chunks',len(out),'outside 9-31 s',long)
# old plan lengths on the GEN basis (why the tail was re-planned)
oc5=(new(2956)-new(2129)+1)/FR; oc6=(3236-2957+1)/FR
print('old_plan C5 B054+B055 GEN seconds',round(oc5,1),'old C6 B056 alone v7 seconds',round(oc6,1))
json.dump(dict(basis='v7A 3236 f',edits=edits,total_new=total_new,pauses=rows),open(P+'work/u5-gen-inputs/retime.json','w'),indent=1)
json.dump(out,open(P+'work/u5-gen-inputs/chunks-gen.json','w'),indent=1)
