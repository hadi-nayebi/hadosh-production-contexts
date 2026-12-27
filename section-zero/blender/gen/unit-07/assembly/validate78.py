"""Verify a retimed Unit 7 against its predecessor and the registered Unit 8 R2 entrance.

Use Python 3.11+, NumPy and FFmpeg/FFprobe. The optional --scene7 flag also
opens the outgoing scene read-only in Blender and samples all 12 camera frames.

python validate78.py --seven revision/filmwork/unit7-build/continuity.json \
  --reference prior/filmwork/unit7-build/continuity.json \
  --eight next/filmwork/unit8-build/spec --picture7 review.mp4 \
  --picture8 u8-open.mp4 --report seam.json

Picture arguments accept a movie or a single PNG. Use the final frame for Unit 7
and the first frame for Unit 8. A 960 x 540 source PNG is normalized to 720p.
The incoming camera and geometry are invariant. The timing, lead-out movement
and editorial note can vary. Full pixel identity is reported separately from
the image check because Cycles sampling and movie compression affect fine edges.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from fractions import Fraction
import subprocess as sp
import sys

import numpy as np

CONCEPTS = set('boat house wood brick stone patrol sport transport size age speed glass water'.split())
NAMED = CONCEPTS - {'glass', 'water'}
LIGHTS = {'One common origin'} | {f'Origin light {i}' for i in range(5)}
SEEDS = {f'Seed {i:02d}' for i in range(28)}
VARY = {'frame', 'last_voice_end_s', 'motion', 'last_cameras'}
FF = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '2', '-filter_threads', '1']


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def lookup(records, field, expected):
    mapping = {x[field]:x for x in records}
    check(len(mapping) == len(records) and set(mapping) == expected, f'Unexpected or duplicate {field} entries')
    return mapping


def pose(path):
    data = read(path)['next_entrance']
    n = data['frame']
    check(isinstance(n, int) and n >= 12 and data['hold_frames'] == 12, 'Expected a 12-frame camera hold')
    check(data['fps'] == 30 and data['sample_rate'] == 48000 and data['resolution'] == [1280,720], 'Unexpected production clock or resolution')
    check(data['final_cue'] == 'B079' and 0 < data['last_voice_end_s'] <= n/30, 'Inconsistent audio clock')
    check(set(data['active']) == CONCEPTS and set(data['labels']) == NAMED, 'Incorrect concept or label set')
    data['glow'] = lookup(data['glow'],'name',LIGHTS)
    data['seeds'] = lookup(data['seeds'],'name',SEEDS)
    for name,row in data['active'].items():
        check(row['visible'] is True and all(row[k]>0 for k in ['head_length','head_radius','shaft_radius']), 'Invalid arrow '+name)
        check(abs(math.dist(row['tip'],data['origin'])-data['radius']) <= 0.000005, 'Arrow missed the shared radius '+name)
        if name in NAMED:
            check(row['label'] == data['labels'][name]['text'] == ('boats' if name=='boat' else name), 'Incorrect label '+name)
        else:
            check(row['label'] is None, 'Unexpected extra label on '+name)
    for name,row in data['seeds'].items():
        check(row['radius']>0 and abs(math.dist(row['tip'],data['origin'])-data['radius']) <= 0.00001, 'Incomplete fine ray '+name)
    track = data['last_cameras']
    ids = [row['frame'] for row in track]
    check(ids == sorted(set(ids)) and 0<ids[0] and ids[-1]==n and {n-11,n-2,n-1,n}<=set(ids), 'Missing camera samples at the hold')
    for row in track:
        if row['frame']>=n-11:
            check(row['camera']==data['camera'], 'Camera moves during the 12-frame hold')
    return data


def compare(a,b,label,allow_roundoff=False):
    """Reject differences other than optional float roundoff. Always report exactness."""
    stats = dict(exact=True,max_world_or_color_error=0.,max_pixel_error=0.,numbers=0)
    def walk(x,y,p):
        if isinstance(x,dict):
            check(isinstance(y,dict) and x.keys()==y.keys(), 'Fields differ at '+p)
            for k,v in x.items():
                walk(v,y[k],p+'.'+k)
        elif isinstance(x,list):
            check(isinstance(y,list) and len(x)==len(y), 'Dimensions differ at '+p)
            for i,(u,v) in enumerate(zip(x,y)):
                walk(u,v,p+'['+str(i)+']')
        elif type(x) in (float,int):
            check(type(y) in (float,int) and math.isfinite(x) and math.isfinite(y), 'Invalid number at '+p)
            d=abs(x-y)
            screen=('.pixel[' in p or '.bbox[' in p)
            key='max_pixel_error' if screen else 'max_world_or_color_error'
            stats[key]=max(stats[key],d)
            stats['numbers']+=1
            if d:
                stats['exact']=False
            limit=(0.01 if screen else 0.000002) if allow_roundoff else 0
            check(d<=limit, f'{p} differs by {d:.8g} ({x} vs {y})')
        else:
            check(type(x)==type(y) and x==y, 'Identifier mismatch at '+p)
    walk(a,b,label)
    return stats


def read_picture(path,expected_frames=None):
    raw = sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(path)])
    v, = json.loads(raw)['streams']
    shape=(v['width'],v['height'])
    check(shape in [(1280,720),(960,540)],'Expected a 16:9 720p or 540p render')
    still=v['codec_name']=='png'
    seek=[]
    if not still:
        n=int(v['nb_frames'])
        check(Fraction(v['avg_frame_rate'])==30 and int(v['start_pts'])==0 and n>1, 'Video clock mismatch')
        if expected_frames is not None:
            check(n==expected_frames, 'The outgoing movie and the evaluated exit have different lengths')
            seek=['-ss',f'{(n-1-.05)/30:.10f}']
    filt=[] if shape==(1280,720) else ['-vf','scale=1280:720:flags=lanczos']
    data=sp.check_output(FF+seek+['-i',str(path),'-map','0:v:0','-frames:v','1',*filt,'-pix_fmt','rgb24','-threads','1','-f','rawvideo','-'])
    check(len(data)==720*1280*3,'Missing source frame')
    return np.frombuffer(data,dtype=np.uint8).reshape((720,1280,3)).astype(np.int16)


def image_errors(last,first):
    diff=np.abs(last-first)
    # Test registration on the central 900 x 680 area, covering all tips and labels.
    def shift_cost(dx,dy):
        return float(np.abs(first[20:700,190:1090]-last[20+dy:700+dy,190+dx:1090+dx]).mean())
    costs=[(shift_cost(x,y),x,y) for x,y in [(0,0),(0,-1),(1,0),(0,1),(-1,0)]]
    _,x,y=min(costs)
    result=dict(mean_abs_rgb=float(diff.mean()),peak_abs_rgb=int(diff.max()),identical=bool(not diff.any()),
                channel_fraction_over_20=float((diff>20).mean()),channel_fraction_over_60=float((diff>60).mean()),
                best_one_pixel_offset_xy=[x,y],centered_cost=costs[0][0],lowest_shifted_cost=min(costs[1:])[0])
    # The 540p R1 film versus the original 720p R2 PNG reads 2.721 / 255.
    # Compare registered shots, not their encoder noise or distant corner pixels.
    result['ok']=bool(result['mean_abs_rgb']<=3.5 and result['channel_fraction_over_60']<.012
                      and x==y==0 and result['lowest_shifted_cost']>result['centered_cost']+.15)
    return result


CAMERA_CODE="""
import bpy,json
s=bpy.context.scene
result=[]
for f in range(s.frame_end-11,s.frame_end+1):
    s.frame_set(f)
    c=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
    result.append(dict(frame=f,camera=dict(world=[list(v)for v in c.matrix_world],lens=c.data.lens,
        sensor_width=c.data.sensor_width,shift=[c.data.shift_x,c.data.shift_y],sensor_fit=c.data.sensor_fit)))
print('VIEW78 '+json.dumps(result))
"""


def check_camera(scene,record):
    out=sp.check_output(['blender','-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-t','2',
                        str(scene),'--python-expr',CAMERA_CODE],text=True)
    frames,=[json.loads(line[7:]) for line in out.splitlines() if line.startswith('VIEW78 ')]
    check(len(frames)==12 and frames[-1]['frame']==record['frame'], 'Blender scene length differs from exit')
    for f in frames:
        compare(record['camera'],f['camera'],'camera at '+str(f['frame']))
    return [f['frame'] for f in frames]


def audit(opt,r):
    b079=opt.eight/'B079.json'
    entry=opt.eight/'entrance.json'
    current,prior,expected=map(pose,(opt.seven,opt.reference,b079))
    incoming=read(entry)
    check(incoming['provisional'] is False,'Unit 8 is using a provisional entrance')
    n=current['frame']
    r.update(frames=n,cut_sample=n*1600,cut_seconds=n/30,first_unit8_frame=n+1,
             last_voice_end_s=current['last_voice_end_s'],prior_frames=prior['frame'],
             counts={k:len(current[k]) for k in ('active','labels','seeds','glow')},
             sampled_hold_frames=[p['frame'] for p in current['last_cameras'] if p['frame']>=n-11])
    spec=opt.seven.parent/'spec'/'map.json'
    if spec.is_file():
        check(read(spec)['frames']==n,'Stale continuity.json compared with spec/map.json. Export the current scene.')
    def fixed(d):return {k:v for k,v in d.items() if k not in VARY}
    r['vs_unit7_original']=compare(fixed(prior),fixed(current),'Unit7',opt.allow_roundoff)
    r['vs_unit8_B079']=compare(fixed(expected),fixed(current),'B079',opt.allow_roundoff)
    rays=lookup(incoming['rays'],'id',CONCEPTS)
    outgoing={k:current[k] for k in ('camera','origin','radius','active')}
    received={k:incoming[k] for k in ('camera','origin','radius')}
    received['active']={k:{j:row[j] for j in outgoing['active'][k]} for k,row in rays.items()}
    r['vs_unit8_entrance']=compare(received,outgoing,'Unit8',opt.allow_roundoff)
    if opt.scene7:
        r['evaluated_hold_frames']=check_camera(opt.scene7,current)
    r['sha256']={key:digest(p) for key,p in [('seven',opt.seven),('original',opt.reference),('registered',b079),
                      ('entrance',entry),('outgoing',opt.picture7),('incoming',opt.picture8)]}
    r['pixels']=image_errors(read_picture(opt.picture7,n),read_picture(opt.picture8))
    check(r['pixels']['ok'],'The cut does not register. Inspect the RGB metrics.')
    r['ok']=True


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('seven','reference','eight','picture7','picture8'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--scene7',type=Path,help='Also verify all twelve camera frames directly in Blender')
    p.add_argument('--allow-roundoff',action='store_true',help='Allow 2e-6 world units or 0.01 pixel. Report inexact fields.')
    p.add_argument('--report',type=Path)
    opt=p.parse_args()
    if opt.report and (opt.report.exists() or opt.report.suffix!='.json'):
        p.error('Choose a new JSON report path')
    result={'ok':False}
    try:
        audit(opt,result)
    except Exception as exc:
        result['error']=str(exc)
    output=json.dumps(result,indent=2,allow_nan=False)
    if opt.report:opt.report.write_text(output+'\n',encoding='utf-8')
    print(output)
    return 0 if result['ok'] else 1


if __name__=='__main__':
    sys.exit(main())
