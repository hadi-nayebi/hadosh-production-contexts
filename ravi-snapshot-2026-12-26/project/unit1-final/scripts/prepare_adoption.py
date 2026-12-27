"""Prepare (locally, never pushed) the repo files that change if Unit 1 FINAL (1356 frames) replaces Cut 13 Unit 1 (1290).
Frame map: inserted pause frames come after Cut 13 frames 492 (+13), 531 (+13), 776 (+27), 1212 (+13); everything after 1290 moves +66."""
import csv, json, re, io, os, shutil
SRC=os.path.expanduser('~/workspace/projects/section-zero-blender/work/cut13'); OUT='adopt'
ADDS=[(492,13),(531,13),(776,27),(1212,13)]
def sh(f): return sum(n for k,n in ADDS if f>k)
def first(f): return f+sh(f)
def last(f): return f+1+sh(f+1)-1
def ts(fr):  # frame (1-based) -> mm:ss.mmm of its start
    s=(fr-1)/30; return f'{int(s//60):02d}:{s%60:06.3f}'
def tparse(t): m,s=t.split(':'); return int(m)*60+float(s)
def tframe(t): return round(tparse(t)*30)+1
def remap_csv(path, firsts, lasts, unit1_local_first=(), unit1_local_last=(), starts=(), ends=(), local_starts=(), local_ends=()):
    raw=open(path,encoding='utf-8-sig').read(); rows=list(csv.DictReader(io.StringIO(raw))); fields=list(rows[0].keys())
    for r in rows:
        u1=r['Unit']=='1'
        for c in firsts:
            if r[c]: r[c]=str(first(int(r[c])))
        for c in lasts:
            if r[c]: r[c]=str((first if c.startswith('Voice') else last)(int(r[c])))
        if u1:
            for c in unit1_local_first:
                if r[c]: r[c]=str(first(int(r[c])))
            for c in unit1_local_last:
                if r[c]: r[c]=str((first if c.startswith('Voice') else last)(int(r[c])))
            for c in local_starts: r[c]=ts(first(tframe(r[c])))
            for c in local_ends: r[c]=ts(last(tframe(r[c])-1)+1)
        for c in starts: r[c]=ts(first(tframe(r[c])))
        for c in ends: r[c]=ts(last(tframe(r[c])-1)+1)
    o=io.StringIO(); w=csv.DictWriter(o,fieldnames=fields,lineterminator='\r\n' if '\r\n' in raw else '\n'); w.writeheader(); w.writerows(rows)
    open(os.path.join(OUT,os.path.basename(path)),'w',encoding='utf-8-sig').write(o.getvalue()); return len(rows)
n1=remap_csv(f'{SRC}/Guide/Words.csv',['Master frame'],[],['Local frame'],[],['Start'],[],['Local start'])
n2=remap_csv(f'{SRC}/Guide/Cues.csv',['Master first','Voice master first'],['Master last','Voice master last'],['Local first','Voice local first'],['Local last','Voice local last'],['Start'],['End'],['Local start'],['Local end'])
n3=remap_csv(f'{SRC}/Direction-Cues-01-06.csv',['Master first'],['Master last'],['Local first'],['Local last'],['Start'])
# SRT: shift each time by the frame map
def srt_t(t):
    h,m,rest=t.split(':'); s,ms=rest.split(','); return int(h)*3600+int(m)*60+int(s)+int(ms)/1000
def srt_f(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}'
txt=open(f'{SRC}/Guide/Direction-Cut-13.srt',encoding='utf-8').read()
def ms(t):
    h,m,rest=t.split(':'); s_,x=rest.split(','); return ((int(h)*60+int(m))*60+int(s_))*1000+int(x)
def fmt(v): return f'{v//3600000:02d}:{v//60000%60:02d}:{v//1000%60:02d},{v%1000:03d}'
def rep(mo):
    out=[]
    for g in (mo.group(1),mo.group(2)):
        v=ms(g); f=round(v*30/1000)+1; out.append(fmt(v+round(sh(f)*1000/30)))
    return out[0]+' --> '+out[1]
open(f'{OUT}/Direction-Unit-01-FINAL-film.srt','w',encoding='utf-8').write(re.sub(r'(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)',rep,txt))
p=json.load(open(f'{SRC}/production.json'))
p['units'][0]['frames']=1356; p['mix_frames'][0]=1356
p['units'][0]['stem']='Direction-01-FINAL'
for k in ('pcm_sha256','film_sha256','prefix_sha256'): p[k]='RECOMPUTE after the new film is assembled'
p['edition']=p['edition'].replace('Cut 13','Cut 14 (candidate)')
json.dump(p,open(f'{OUT}/production.json','w'),indent=1,ensure_ascii=False)
print('Words',n1,'Cues',n2,'Direction-Cues',n3,'film frames',sum(u['frames'] for u in p['units']))
