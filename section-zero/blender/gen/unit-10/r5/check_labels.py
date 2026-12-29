"""Measure every exported word against all neighbours and screen edges.

Pure Python. Projection and glyph coverage gates follow FAST render.cpp at 1280×720.
Use python check_labels.py BAKE --frames 7578 --json inspection.json.
"""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from math import sqrt
import argparse,struct,json,sys

def inspect(bake,frames,report):
    names=json.loads((bake/'names.json').read_text())
    sky=(bake/'sky.bin').stat().st_size
    assert sky==frames*76,(sky,frames*76)
    views=[[] for _ in range(frames+1)]
    fonts={};flags=defaultdict(list);margin=None;spacing=None
    labels=[];hrs=0;small=None
    with (bake/'scene.bin').open('rb') as reader:
        while header:=reader.read(20):
            idx,k,a,b,n=struct.unpack('5i',header)
            label=names[str(idx)][0]
            if k!=6 or label.startswith('Shade | '):
                reader.seek((n+18*(b-a+1))*4,1)
                continue
            l=label.removeprefix('Text | ')
            xy=struct.unpack(f'{n}f',reader.read(n*4))
            left,right,bottom,top=min(xy[::2]),max(xy[::2]),min(xy[1::2]),max(xy[1::2])
            fonts[l]=xy
            count=0
            for f,row in enumerate(struct.iter_unpack('18f',reader.read(72*(b-a+1))),a):
                if f<1 or f>frames:continue
                alpha=row[15]
                if alpha<=.0001:continue
                count+=1
                z=-row[11]
                mag=(1280*35/36)/max(1.e-15,z)
                sz=mag*sqrt(row[0]*row[0]+row[4]*row[4]+row[8]*row[8])
                if z<=0 or not (1<=sz<=160):
                    flags[('invisible',l)].append((f,0,alpha,[sz]))
                    continue
                x=640+row[3]*mag;y=360-row[7]*mag
                x1,y1,x2,y2=x+left*sz,y-top*sz,x+right*sz,y-bottom*sz
                h=y2-y1
                v=(l,x1,y1,x2,y2,sz,alpha,x,y)
                views[f].append(v)
                edge=min(x1,y1,1280-x2,720-y2)
                if alpha>.06:
                    hrs+=1
                    margin=min(margin or (1e12,), (edge,f,l))
                    small=min(small or (1e12,), (h,f,l,sz))
                if edge<24:flags[('margin',l)].append((f,edge,alpha,[v]))
                if h<11:flags[('height',l)].append((f,h,alpha,[v]))
            labels.append((l,count))
    for f,items in enumerate(views):
        for v,w in combinations(items,2):
            n,l,t,r,b,sz,alpha,*_=v
            m,L,T,R,B,S,A,*_=w
            dx=max(l-R,L-r);dy=max(t-B,T-b);gap=max(dx,dy)
            if min(alpha,A)>.06:spacing=min(spacing or (1.e12,), (gap,f,n,m))
            if gap<8:flags[('gap',n,m)].append((f,gap,min(alpha,A),[v,w]))
    events=[]
    for kind,entries in flags.items():
        batches=[]
        for e in entries:
            if not batches or e[0]!=batches[-1][-1][0]+1:batches.append([])
            batches[-1].append(e)
        for seq in batches:
            ref=min((e for e in seq if e[2]>.06),default=min(seq,key=lambda e:e[1]),key=lambda e:e[1])
            f,worst,alpha,word=ref
            events.append(dict(kind=kind[0],names=kind[1:],start=seq[0][0],end=seq[-1][0],frame=f,
                worst=round(worst,2),alpha=round(alpha,3),maximum_opacity=round(max(s[2] for s in seq),3),
                detail=word,all_opacities_minimum=round(min(e[1] for e in seq),2)))
    events.sort(key=lambda e:(e['start'],e['kind']))
    result=dict(frames=frames,labels=labels,active_over_six_percent=hrs,minimum_margin=margin,minimum_gap=spacing,
        shortest_ink=small,events=events)
    if report:report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(frames,'frames',len(labels),'words',sum(k for l,k in labels),'active samples',hrs,'above .06 alpha')
    print('Minimum margin',margin,'minimum gap',spacing,'shortest ink',small)
    print('Issues in threshold bands',len(events))
    for e in events:
        f=e['frame'];q=e['kind'];names=', '.join(e['names'])
        a=e['alpha'];density=e['worst']
        print(f"{q:<10} {e['start']:4d}–{e['end']:4d} at {f:4d} ({(f-1)/30:6.2f}s) {density:6.1f}px α={a:4.2f} {names}")
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bake',type=Path)
    p.add_argument('--frames',type=int,default=7578)
    p.add_argument('--json',type=Path)
    args=p.parse_args()
    inspect(args.bake,args.frames,args.json)
