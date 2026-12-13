#!/usr/bin/env python3
"""Check the public shared story pack (plans/shared/TRANSCRIPT_LOCKED_ALL.md): every beat line must be
a verbatim substring of its unit's locked source. Exit 1 on any difference. (SHARED-PACK, Hadi 2026-12-13 15:49)"""
import os
import re,json,sys
U='/home/hatch/workspace/section-zero/polish/plans/context/units/'
def src(u):
    if u==1: return U+'unit-01/groundtruth/captions.json'
    if u==2: return U+'unit-02/TRANSCRIPT_v1.md'
    return U+'unit-%02d/TRANSCRIPT_LOCKED.md'%u
def parse(u):
    p=src(u)
    if u==1:
        d=json.load(open(p)); return [(l['beat'] if l['beat']!='B009' else 'B009s1', l['text'] if l['beat']!='B009' else l['text']) for l in d['lines']]
    out=[]
    for line in open(p):
        line=line.rstrip('\n')
        m=re.match(r'^(B\d[\w.]*(?: s\d)?)\s{2,}(.*)$',line)
        if m:
            t=re.sub(r'\s+\[restored line, LOCKED 19:19\]$','',m.group(2)); out.append((m.group(1),t)); continue
        m=re.match(r'^\|\s*(\**B\d[^|]*?)\s*\|\s*([^|]*?)\s*\|',line)
        if m: out.append((m.group(1).strip('* '),m.group(2)))
    return out

import re,sys,json
def rawof(u):
    if u==1: return '\n'.join(l['text'] for l in json.load(open(src(1)))['lines'])
    return open(src(u)).read()
cur=None; n=0; bad=[]; per={}
for line in open(sys.argv[1] if len(sys.argv)>1 else os.path.expanduser('~/workspace/section-zero/polish/plans/shared/TRANSCRIPT_LOCKED_ALL.md')).read().splitlines():
    m=re.match(r'^## Unit (\d+):',line)
    if m:
        cur=int(m.group(1)); raw=rawof(cur); continue
    m=re.match(r'^- \*\*([^*]+)\*\*(?: \[[^\]]+\])?: (.*)$',line)
    if m:
        n+=1; per[cur]=per.get(cur,0)+1
        if m.group(2) not in raw: bad.append((cur,m.group(1)))
print('lines',n,'per-unit',per,'not-verbatim',len(bad),bad)
sys.exit(1 if bad else 0)
