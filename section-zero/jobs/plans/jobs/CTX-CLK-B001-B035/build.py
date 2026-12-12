import json
exec(open('align.py').read().split("fc=json.load")[0].replace("out=[]",""))
W=json.load(open('words.json'))
A={r['id']:r for r in json.load(open('align.json'))}
fc=json.load(open('/home/hatch/workspace/section-zero/assets-intake/review/final_clock.json'))
def onset0(t,th=-35):  # file start: first frame above th (no preceding-silence requirement possible at t≈0)
    for k in range(0,int((t+0.6)*100)):
        if rms[k]>th: return round(k/100,2)
SPECIAL={
 'B015':dict(s=72.64,e=80.22,w0='We',w1='line.',note='OPEN wording changed: cut 2nd sentence "The arithmetic relationship was there before we put a single word on the line." vs script "That \\"twice\\" belongs to the numbers, not to the words." — clock is for the cut predecessor wording; new wording times from its own take'),
 'B027':dict(s=166.04,e=168.26,w0='Now',w1='boat.',note='OPEN wording changed: cut says only "Now draw an arrow from the center to each boat." — script adds two sentences (P051 B027a split); new wording times from its own take'),
 'B030':dict(s=186.28,e=192.12,w0='With',w1='way.',note='OPEN wording changed: cut "With one number, we could compare size. With directions we can see when words are alike in more than one way." vs script canoe/kayak wording (P051 B030a split); new wording times from its own take'),
 'B033':dict(s=208.28,e=215.52,w0='Keep',w1='directions?',note='cut has no "Let\'s" ("Keep that picture for later."); shutter/print moment in this beat'),
}
rows=[];res={};era=[]
for i in range(1,36):
    bid='B%03d'%i; r=A[bid]; sp=SPECIAL.get(bid,{})
    s=sp.get('s',r.get('asr_s')); e=sp.get('e',r.get('asr_e')); w0=sp.get('w0',r.get('w0')); w1=sp.get('w1',r.get('w1'))
    rs=onset(s) if s>0.7 else onset0(s); re_=offset(e)
    chosen=rs if (rs is not None and abs(rs-s)>0.25) else s
    chend=re_ if (re_ is not None and abs(re_-e)>0.25) else e
    meth=f"\"{w0}\" ASR {s:.2f} → \"{w1}\" end {e:.2f}; 10 ms RMS (−35 dB) onset {'—' if rs is None else f'{rs:.2f}'} / offset {'—' if re_ is None else f'{re_:.2f}'}"
    if chosen!=s: meth+=f"; ASR−RMS start {s-rs:+.2f} >0.25 → RMS used"
    if chend!=e: meth+=f"; end ASR−RMS {e-re_:+.2f} >0.25 → RMS used"
    if bid=='B001': meth+='; file start: onset = first frame >−35 dB'
    f=fc[str(i)]; lead=chosen-f['start']
    cross=f"final_clock #{i} {f['start']:.3f}–{f['end']:.3f} (speech lead-in {lead:+.2f}, tail {f['end']-chend:+.2f})"
    note=sp.get('note','')
    if lead<-0.05 or chend>f['end']+0.05: note=(note+'; ' if note else '')+'OPEN: speech falls outside final_clock window'
    if 5<=i<=20: era.append((bid,round(lead,2)))
    rows.append(f"| {bid} | {chosen:.2f} | {chend:.2f} | {meth} | {cross} | {note} |")
    res[bid]=(chosen,chend)
json.dump({'rows':res,'era':era},open('clock_rows.json','w'),indent=1)
open('rows.md','w').write('\n'.join(rows)+'\n'); print('\n'.join(rows)); print(era)
