#!/usr/bin/env python3
"""Narration-speed census: parse std.pacing running/voice bullets in context/B*.md."""
import glob,re,statistics,sys
wpm=[];syl=[]
for f in sorted(glob.glob('context/B[0-9]*.md')):
    beat=f.split('/')[-1][:-3]
    for line in open(f,errors='ignore'):
        m=re.search(r'std\.pacing\.running_(?:rate|wpm)\*\*: measured ([\d.]+) wpm',line)
        if m: wpm.append((beat,float(m.group(1))))
        m=re.search(r'std\.pacing\.voice_pace\*\*: measured ([\d.]+) syl/s',line)
        if m: syl.append((beat,float(m.group(1))))
for name,data,band in [('running_wpm',wpm,(110,140,170)),('voice_syl_s',syl,(4.8,5.4,5.5))]:
    vals=[v for _,v in data]
    if vals: print(name,'n=',len(vals),'median',statistics.median(vals),'min',min(vals),'max',max(vals),'over_flag',sum(v>band[2] for v in vals),data)
