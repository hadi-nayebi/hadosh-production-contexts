#!/usr/bin/env python3
"""fix_md.py [--dry] [BEAT...] — FIX-MD (12:20 audit). Rewrites ONLY the ## PROPOSED section of
plans/context/B*.md: bullets json2md.py split into sub-fields (field[i].path / .what / .pass,
clock.*, cut_range.*) with 'src: MISSING — pass: ?' are merged into ONE bullet per item with the
real src (item src / path / file / source sub-field / a path:line, cut@t or chat HH:MM inside the
text) and the real pass (item's .pass). Bullets that already have a src, notes (reviewed/WRONG)
and every other section are kept byte-for-byte. Backups in .bak-fixmd/. Skips files modified
< 3 min ago. Never touches JSON."""
import sys, os, re, glob, time, shutil
D=os.path.dirname(os.path.abspath(__file__)); BK=os.path.join(D,'.bak-fixmd'); os.makedirs(BK,exist_ok=True)
DRY='--dry' in sys.argv; args=[a for a in sys.argv[1:] if not a.startswith('--')]
BUL=re.compile(r'^- \*\*(?P<f>[^*]+)\*\*: (?P<v>.*) — src: (?P<s>.*?) — pass: (?P<p>[^—]*?) — maturity: (?P<m>\w+)(?P<rest>.*)$')
SRC_RE=[re.compile(r'(?:assets-intake/)?[\w./-]+/[\w.-]+\.(?:py|json|md|wav|mp3|png|jpg|blend|npz|txt|csv|oga)(?::\d+(?:[-–]\d+)?|\s+(?:L|lines?\s*)\d+(?:[-–]\d+)?)?'),
        re.compile(r'cut@\s?\d+(?:\.\d+)?'), re.compile(r'\bcut\s+\d{3}(?:\.\d+)?(?:[-–]\d{3}(?:\.\d+)?)?'),
        re.compile(r'chat \d{1,2}:\d{2}'), re.compile(r'(?:final_clock|spec)\.json[^;,)]*')]
RANK={'raw':0,'checked':1,'ready':2}
def find_src(text):
    hits=[]
    for r in SRC_RE:
        for m in r.finditer(text):
            h=m.group(0).strip()
            if h not in hits and not any(h in x for x in hits): hits.append(h)
    return '; '.join(hits[:3])
def key(f):
    m=re.match(r'^([A-Za-z_]+(?:\[\d+\])?)\.(.+)$',f)
    return (m.group(1),m.group(2)) if m else (f,None)
def fix_section(lines):
    out=[]; i=0; stats=dict(merged=0,dropped=0,found=0,none=0)
    while i<len(lines):
        m=BUL.match(lines[i])
        if not m or m['s']!='MISSING':
            out.append(lines[i]); i+=1; continue
        k,sub=key(m['f']); grp=[m]; j=i+1
        if sub is not None:
            while j<len(lines):
                n=BUL.match(lines[j])
                if not n or n['s']!='MISSING' or key(n['f'])[0]!=k or key(n['f'])[1] is None: break
                grp.append(n); j+=1
        subs={}; mat='raw'; rest=''
        for g in grp:
            if RANK.get(g['m'],0)>RANK.get(mat,0): mat=g['m']
            rest=rest or g['rest']
            if sub is not None: subs[key(g['f'])[1]]=g['v'].strip()
        if sub is None:
            val=m['v'].strip(); passv=m['p'].strip()
        else:
            passv=subs.pop('pass','').strip() or m['p'].strip()
            srcsub=next((subs[a] for a in ('src','source') if subs.get(a)),'')
            val='; '.join(f'{a}: {b}' for a,b in subs.items() if a not in ('src','source') and b not in ('','null','None','[]','{}'))
        if val in ('','null','None','[]','{}','""'):
            stats['dropped']+=len(grp); i=j; continue
        src=''
        if sub is not None:
            src=srcsub or subs.get('path','') or subs.get('file','')
        if not src: src=find_src(val)
        if src: stats['found']+=1
        else: src='none'; stats['none']+=1
        if passv in ('','?'): passv='?'
        stats['merged']+=len(grp)-1
        out.append(f'- **{k}**: {val} — src: {src} — pass: {passv} — maturity: {mat}{rest}')
        i=j
    return out,stats
tot=dict(before=0,after=0,files=0,skipped=[],merged=0,dropped=0,found=0,none=0)
files=[os.path.join(D,b+'.md') for b in args] if args else sorted(glob.glob(os.path.join(D,'B*.md')))
for p in files:
    s=open(p).read(); b=s.count('src: MISSING'); tot['before']+=b
    if b==0: continue
    if time.time()-os.path.getmtime(p)<180: tot['skipped'].append(os.path.basename(p)); tot['after']+=b; continue
    L=s.split('\n'); a=next((i for i,l in enumerate(L) if l.startswith('## PROPOSED')),None)
    if a is None: tot['after']+=b; continue
    e=next((i for i in range(a+1,len(L)) if L[i].startswith('## ')),len(L))
    new,st=fix_section(L[a+1:e]); ns='\n'.join(L[:a+1]+new+L[e:])
    for x in ('merged','dropped','found','none'): tot[x]+=st[x]
    tot['after']+=ns.count('src: MISSING'); tot['files']+=1
    if not DRY:
        shutil.copy2(p,os.path.join(BK,os.path.basename(p))); open(p,'w').write(ns)
print(tot)
