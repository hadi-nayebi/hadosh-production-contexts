import json
exec(open('align.py').read().split("fc=json.load")[0].replace("out=[]",""))  # reuse loaders + onset/offset
W=json.load(open('words.json'))
A={r['id']:r for r in json.load(open('align.json'))}
fc=json.load(open('/home/hatch/workspace/section-zero/assets-intake/review/final_clock.json'))
ct={c[0]:c for c in json.load(open(B+'observe/cut_times.json'))}
fcs=[(int(k),v['start']) for k,v in fc.items()]
def wt(word,a,b):
    for w in W:
        if a<=w['s']<b and w['w'].strip('.,?').lower()==word.lower(): return w
across=wt('Across',655,663)
SPECIAL={
 'B055':dict(e=361.62,w1='boatness.',note='cut wording ends at "boatness." — script adds "a word you rarely hear" (kind changed); cut also says "its direction stands for"'),
 'B058':dict(e=383.28,w1='axis?',note='ASR hears "axis?" for "axes?"'),
 'B084':dict(e=550.14,w1='land.',note='ASR hears "land." for "lands."'),
 'B086':dict(note='kind trimmed: matched span = the kept words only'),
 'B094':dict(s=620.58,e=626.38,w0='We',w1='change.',note='cut PREDECESSOR wording "We can think of this as a text calculator. Change what goes in and the direction that comes out can change." (script kind changed)'),
 'B099':dict(s=across['s'],e=666.88,w0='Across',w1='about.',note='OPEN: mapped by MEANING, not words — cut "Across all three journeys, somebody has to find the way home. That\'s what the book is about." vs script "In one line, the book is about somebody finding the way home…" (kind changed); reviewer confirms mapping'),
 'B105':dict(s=713.38,e=718.9,w0='Imagine',w1='too?',note='cut predecessor wording "Imagine hearing the same word twice…" (script "Hear the same word twice…", kind changed)'),
}
NOTIN={'B108':'OPEN: final_script src says "cut" but status new-ending-attention; cut audio ends 736.03 with B107 last word "go?" 734.12 — no B108 speech in the cut',
       'B109':'OPEN: final_script src says "cut" but status new-ending-attention; cut audio ends 736.03 with B107 last word "go?" 734.12 — no B109 speech in the cut',
       'B086e':'cut has a different tokens line at 585.46–601.92 ("A language model works with pieces of text called tokens…") that no current beat carries word-for-word — not this line',
       'B092b':'cut has a related dimensions line at ~698–709 ("The largest GPT-3 used 12,288 dimensions…") — different wording/meaning scope, not this line'}
rows=[];res={}
for bid,r in A.items():
    sp=SPECIAL.get(bid,{})
    if r.get('asr_s') is None and 's' not in sp:
        note=NOTIN.get(bid,'')
        rows.append(f"| {bid} | not in cut — no cut clock | — | no ASR match in cut 318–736.03 s (best word-match {r.get('match')}) | final_script kind `{r['kind']}`, src `{r['src']}` | {note} |")
        res[bid]=None; continue
    s=sp.get('s',r.get('asr_s')); e=sp.get('e',r.get('asr_e')); w0=sp.get('w0',r.get('w0')); w1=sp.get('w1',r.get('w1'))
    rs=onset(s); re_=offset(e)
    chosen=rs if (rs is not None and abs(rs-s)>0.25) else s
    meth=f"\"{w0}\" ASR {s:.2f} → \"{w1}\" end {e:.2f}; 10 ms RMS (−35 dB) onset {rs if rs is None else f'{rs:.2f}'} / offset {re_ if re_ is None else f'{re_:.2f}'}"
    if chosen!=s: meth+=f"; ASR−RMS {s-rs:+.2f} >0.25 → RMS used"
    nf=min(fcs,key=lambda x:abs(x[1]-chosen)); c=ct.get(int(bid[1:4])) if bid[1:4].isdigit() and len(bid)==4 else None
    cross=f"final_clock #{nf[0]} {nf[1]:.3f} (Δ {nf[1]-chosen:+.2f})"
    if c: cross+=f"; cut_times [{c[0]},{c[1]},{c[2]}] (Δ {c[1]-chosen:+.2f})"
    note=sp.get('note','')
    if abs(nf[1]-chosen)>0.5 and not (c and abs(c[1]-chosen)<=0.5): note=(note+'; ' if note else '')+'final_clock nearest window only (ChatGPT numbering diverges after B068) — Δ informational, no cut_times row'
    rows.append(f"| {bid} | {chosen:.2f} | {e:.2f} | {meth} | {cross} | {note} |")
    res[bid]=(chosen,e,note)
json.dump(res,open('clock_rows.json','w'),indent=1)
open('rows.md','w').write('\n'.join(rows)+'\n')
print('\n'.join(rows))
