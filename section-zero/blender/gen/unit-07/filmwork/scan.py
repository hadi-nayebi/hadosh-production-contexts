#!/usr/bin/env python3
"""Inspect 16:9 Direction review frames. No changes to the inspected source.
One-based frames for videos. For a PNG folder we recover the frame numbers from
the filenames. Missing numbers indicate unused frames or incomplete rendering.
Use --fps 30 to override the source clock if the container is only a pose list.
"""
import argparse
import csv
import json
import os
import re
import subprocess as sp
import tempfile
from fractions import Fraction
from pathlib import Path
import numpy as np

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("source",type=Path)
parser.add_argument("-o","--out",type=Path,required=True)
parser.add_argument("--expect",type=int,help="Expected video frames or existing PNG files")
parser.add_argument("--fps",type=float)
parser.add_argument("--gap",type=float,default=.45,help="Flag near stationary runs at least this long, seconds")
parser.add_argument("--sheet",type=int,default=24,help="Evenly distributed shots for the overview, 0 to skip all sheets")
parser.add_argument("--frames",type=str,help="Exact comma separated frame numbers for a separate sheet")
parser.add_argument("--cols",type=int,default=4)
parser.add_argument("--width",type=int,default=384)
parser.add_argument("--reference",type=Path,help="Compare the opening picture to an existing exit image")
args=parser.parse_args()
src=args.source.resolve()
out=args.out.resolve()
out.mkdir(exist_ok=True,parents=True)
assert out!=src
W,H=512,288
ff=['ffmpeg','-nostdin','-y','-v','error','-xerror','-threads','1','-filter_threads','1']
vf=f'scale={W}:{H}:flags=area,format=gray,settb=1/30,setpts=N'
env=dict(os.environ, MAGICK_THREAD_LIMIT='1')
def readnums(src):
    m=re.search(r'(\d+)$',src.stem)
    return int(m.group(1)) if m else None

def bounds(times):
    if not times: return []
    ranges=[[times[0],times[0]]]
    for n in times[1:]:
        if n==ranges[-1][1]+1: ranges[-1][1]=n
        else: ranges.append([n,n])
    return ranges

def stamp(num): return f'{num:05d}    {(num-1)/fps:.2f}s'

def sheet(nums,name):
    indexes=sorted(set(index[n] for n in nums if n in index))
    if not indexes: return
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        if not src.is_dir():
            select='select='+'+'.join(f'eq(n\\,{i})' for i in indexes)
            sp.run(ff+inputs+['-map','0:v:0','-an','-vf',select+f',scale={args.width}:-2:flags=area','-fps_mode','passthrough','-threads','1',tmp+'/%04d.png'],check=True)
            images=sorted(Path(tmp).glob('*.png'))
        else: images=[files[i] for i in indexes]
        if len(images)!=len(indexes): raise ValueError("Incomplete sheet")
        call=['montage','-limit','thread','1','-font','DejaVu-Sans-Mono','-background','#14191e','-fill','white','-pointsize','13']
        for i,f in zip(indexes,images):
            call.extend(['-label',stamp(nums_all[i]),str(f)])
        call.extend(['-geometry',f'{args.width}x{round(args.width*9/16)}+3+4','-tile',f'{min(len(images),args.cols)}x','-quality','92',str(out/f'{name}.jpg')])
        sp.run(call,env=env,check=True)

with tempfile.TemporaryDirectory(dir=out) as work:
    if src.is_dir():
        fps=args.fps or 30.
        files=sorted([x for x in src.glob('*.png') if readnums(x) is not None],key=readnums)
        if not files: raise ValueError("No PNG files with numeric frame suffix")
        ids=[readnums(x) for x in files]
        if len(set(ids))!=len(ids): raise ValueError("Ambiguous duplicate PNG suffixes")
        listfile=Path(work)/'poses.ffconcat'
        listfile.write_text("ffconcat version 1.0\n"+''.join("file '"+str(f).replace("'","'\\''")+"'\n" for f in files))
        inputs=['-f','concat','-safe','0','-i',str(listfile)]
        declared=len(ids)
    else:
        info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(src)]))['streams'][0]
        fps=args.fps or float(Fraction(info['avg_frame_rate']))
        declared=int(info.get('nb_frames',0)) or None
        inputs=['-i',str(src)]
    if args.reference:
        ref=sp.check_output(ff+['-i',str(args.reference),'-vf',vf,'-frames:v','1','-f','rawvideo','pipe:1'])
        ref=np.frombuffer(ref,np.uint8).astype(np.int16).reshape(H,W)
    rows=[]; opening=None; prev=None; nums_all=[]
    with sp.Popen(ff+inputs+['-map','0:v:0','-an','-vf',vf,'-threads','1','-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=sp.PIPE) as stream:
        while True:
            raw=stream.stdout.read(W*H)
            if not raw: break
            if len(raw)!=W*H: raise ValueError('Partial last picture')
            n=ids[len(nums_all)] if src.is_dir() else len(nums_all)+1
            nums_all.append(n)
            a=np.frombuffer(raw,np.uint8).astype(np.int16).reshape(H,W)
            if prev is None and args.reference:
                diff=np.abs(a-ref)
                opening={'mean_abs_luma':float(diff.mean()),'max_abs_luma':int(diff.max()),'fraction_over_20':float((diff>20).mean())}
            samples=(a>95)
            edge_px=(int(samples[:3,:].sum()),int(samples[-3:,:].sum()),int(samples[:,:3].sum()),int(samples[:,-3:].sum()))
            d=np.abs(a-prev) if prev is not None else np.zeros_like(a)
            md=float(d.mean())
            changed=int(np.count_nonzero(d>12))
            rows.append([n,round((n-1)/fps,5),round(md,5),changed,int(a.max()),int(samples.sum()),*edge_px,int(a.min())])
            prev=a
        if stream.wait(): raise RuntimeError('Decode failed')
    if not rows: raise ValueError('No images decoded')
    for wanted in [args.expect,declared]:
        if wanted is not None and len(rows)!=wanted:
            raise ValueError(f'Expected {wanted}, decoded {len(rows)}')
    index={n:i for i,n in enumerate(nums_all)}
    with (out/'frames.csv').open('w') as csvfile:
        writer=csv.writer(csvfile)
        writer.writerow(['frame','seconds','mean_delta','pixels_delta_gt12','max_luma','lit_gt95','top','bottom','left','right','min_luma'])
        writer.writerows(rows)
    holds=[]
    first=rows[0][0]
    active=[]
    for n,_,delta,changed,*_ in rows[1:]:
        if changed>5 or delta>.03:
            if (n-first)/fps>=args.gap: holds.append([first,n-1])
            first=n
            active.append([n,delta,changed])
    if (rows[-1][0]-first+1)/fps>=args.gap: holds.append([first,rows[-1][0]])
    jumps=[]
    for i,(n,md,changed) in enumerate(active):
        prevnext=active[max(0,i-7):i]+active[i+1:i+8]
        nearby=float(np.median([r[1] for r in prevnext])) if prevnext else 0.
        if md>10 or md>max(0.20,nearby*3.8): jumps.append([n,md,round(nearby,4)])
    edges=[r[0] for r in rows if max(r[6:10])>=2]
    blanks=[r[0] for r in rows if r[4]<60 or r[5]<=5 or r[4]-r[10]<4]
    top=sorted(active,key=lambda r:-r[1])[:12]
    result={'file':src.name,'frames':len(rows),'fps':fps,'first_frame':nums_all[0],'last_frame':nums_all[-1],
            'missing_frame_count':nums_all[-1]-nums_all[0]+1-len(rows),
            'sparse_frame_warning':'Missing frame numbers cannot be distinguished from intended holds here. Check the final encoded film.' if nums_all[-1]-nums_all[0]+1!=len(rows) else None,
            'opening_luma_comparison':opening,'possible_blanks':bounds(blanks),'bright_near_edge':bounds(edges),'near_holds':holds,'suspect_changes_frame_mean_neighbor_median':jumps,
            'largest_changes_frame_mean_pixels':top,'analysis_resolution':[W,H]}
    (out/'scan.json').write_text(json.dumps(result,indent=1)+'\n')
    print(json.dumps({k:v[:12] if type(v)==list else v for k,v in result.items()},indent=1),flush=True)
    if args.sheet:
        sheet([nums_all[i] for i in np.linspace(0,len(rows)-1,min(args.sheet,len(rows)),dtype=int)],'overview')
        targets=sorted(set([x[0] for x in jumps[:8]] + [x[0] for x in top[:4]] + [a for a,b in bounds(blanks)[:2]] + [a for a,b in bounds(edges)[:2]]))
        if targets:
            picks={nums_all[j] for n in targets for j in [index[n]-1,index[n],index[n]+1] if 0<=j<len(rows)}
            sheet(picks,'transitions')
        if args.frames: sheet([int(n) for n in args.frames.split(',')],'specific')
