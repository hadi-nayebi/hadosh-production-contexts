"""Decode and compare all 2,346 picture frames against their actual timed inputs."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from review06 import REVISED, RANGES, LENGTH, WIDTH, HEIGHT, PICTURE, decoded, packet, sequence


def compare(picture):
    groups={key:dict(count=0,mae=0.,worst_y=[0.,None],worst_uv=[0.,None]) for key in ('R6','R7','R8')}
    starts={a for a,b in RANGES}|{b+1 for a,b in RANGES}|{2086}
    boundary={}
    hashes={k:hashlib.sha256() for k in groups}
    y_size=WIDTH*HEIGHT
    previous=None
    with decoded(['-i',str(picture)]) as actual:
        for f,expected in sequence():
            kind='R8' if f>2085 else 'R7' if f in REVISED else 'R6'
            hashes[kind].update(expected)
            a=np.frombuffer(packet(actual,f),dtype=np.uint8)
            b=np.frombuffer(expected,dtype=np.uint8)
            err=np.abs(a.astype(np.int16)-b)
            row=groups[kind]
            row['count']+=1
            row['mae']+=float(err.mean())
            for label,part in [('worst_y',err[:y_size]),('worst_uv',err[y_size:])]:
                value=float(part.mean())
                if value>row[label][0]:
                    row[label]=[value,f]
                if value>1.3:
                    raise ValueError(f'Frame {f} differs from its intended source on {label}. Mean error {value}.')
            if f in starts and previous is not None:
                pa,pb=previous
                y_change=float(np.abs(a[:y_size].astype(np.int16)-pa[:y_size]).mean())
                source_change=float(np.abs(b[:y_size].astype(np.int16)-pb[:y_size]).mean())
                boundary[f]=dict(encoded_luma_change=y_change,source_luma_change=source_change)
                if abs(y_change-source_change)>1.:
                    raise ValueError(f'Unexplained cut at frame {f}')
            previous=(a,b)
            if f%400==0:print('Compared',f,flush=True)
    for key,part in groups.items():
        part['mae']/=part['count']
        part['input_yuv420p_sha256']=hashes[key].hexdigest()
    assert groups['R7']['count']==785 and groups['R8']['count']==261 and groups['R6']['count']==LENGTH-len(REVISED)
    return dict(frames=LENGTH,fps=30,native_ranges=RANGES,planes=groups,transitions=boundary)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--picture',type=Path,default=PICTURE)
    cli.add_argument('--report',type=Path)
    args=cli.parse_args()
    report=json.dumps(compare(args.picture),indent=2)+'\n'
    print(report)
    if args.report:args.report.write_text(report)
