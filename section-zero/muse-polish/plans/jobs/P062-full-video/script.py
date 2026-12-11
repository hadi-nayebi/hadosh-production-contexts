import json,re
src='/home/hatch/workspace/section-zero/polish/plans/jobs/J0057-wording-context/order.json'
d=json.load(open(src))
OV={
'B007':"Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built.",
'B015':"We could give anything twice yacht's number by putting its name over eight. That \"twice\" belongs to the numbers, not to the words.",
'B027':"Now draw an arrow from the center to each word. Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings better than a single value.",
'B030':"With one number, we could only say bigger or smaller. With a direction, we can see that the canoe and kayak are alike in more than one way: in size and in history.",
'B036':"You guessed it again. We need a third number, and its direction, straight up from the tray, perpendicular to the last two.",
'B075a':"So even inside one category, like boats, smaller directions sort them into kinds.",
'B099':"In one line, the book is about somebody finding the way home. Each sentence adds a direction, and together they carry the whole journey.",
}
def syl(w):
    w=w.lower(); w=re.sub(r'[^a-z]','',w)
    if not w: return 0
    n=len(re.findall(r'[aeiouy]+',w))
    if w.endswith('e') and not w.endswith(('le','ee')) and n>1: n-=1
    return max(1,n)
def est(t):
    words=re.findall(r"[A-Za-z']+|\d+",t)
    s=sum(syl(x) if not x.isdigit() else 2*len(x) for x in words)
    breaks=len(re.findall(r'[.?!:;]\s',t))
    return s, s/5.0+0.5*breaks
GAP=0.8
rows=[];T=0.0
for b in d:
    if b['kind'] in('removed','archived'): continue
    t=OV.get(b['id']) or b['new'] or b['old']
    s,sp=est(t)
    if b['id'] in OV or b['kind'] in('new','changed'):
        dur=round(sp+GAP,2); src_='est'
    else:
        dur=round(max(b['dur'],sp+GAP),2); src_='cut' if b['dur']>=sp+GAP else 'est>cut'
    kind='changed' if b['id'] in OV and b['kind'] not in('new',) else b['kind']
    rows.append(dict(id=b['id'],kind=kind,text=t,syl=s,speech=round(sp,2),dur=dur,start=round(T,2),src=src_))
    T+=dur
json.dump(rows,open('final_script.json','w'),indent=1)
def tc(x): return f"{int(x//60)}:{x%60:04.1f}"
out=["| # | Beat | Kind | Start | Len s | Line |","|---|---|---|---|---|---|"]
for i,r in enumerate(rows,1):
    out.append(f"| {i} | {r['id']} | {r['kind']} | {tc(r['start'])} | {r['dur']} ({r['src']}) | {r['text']} |")
out.append(f"\n**Total ≈ {tc(T)}** ({len(rows)} beats)")
open('final_script.md','w').write("\n".join(out))
print(tc(T),len(rows))
