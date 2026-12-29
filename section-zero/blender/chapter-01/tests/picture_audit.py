"""Compare available scene renders with independent approved RGB and hold maps.
Use `--all` to require all 2,924 poses. Missing entries never count as passes.
A recovered cache or a playback movie is never read as a source picture.
"""
from pathlib import Path
import sys, argparse, hashlib, json
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import digest, valid, Production, load, runs, write

REFERENCE='11c31b75918a285315274615b7e9898f8055de135bbbbc2e50f5b8f64aa9586d'

def audit(p,reference):
    ref=Path(reference)
    if ref.is_dir():ref=ref/'poses.json'
    if digest(ref)!=REFERENCE:raise ValueError('Reference index changed')
    data=load(ref)
    report={'reference':REFERENCE,'revision':p.revision(),'units':{},'matched':0,'different':0,'missing':0}
    for i,n in [(3,1587),(4,1337)]:
        c=p.controls(i)
        index=data[str(i)]
        hashes=index['pose_to_rgb24_sha256']
        schedule=p.schedule(i,c)
        if schedule!=index['pose_for_local_frame'] or len(hashes)!=n or set(map(int,hashes))!=set(schedule):
            raise ValueError(f'Unapproved pose schedule for Unit {i}')
        missing=[];changed={};matched=[];invalid=[]
        for f in sorted(set(schedule)):
            file=p.pose(i,c,'picture',f)
            if not file.is_file():
                missing.append(f)
                continue
            if not valid(file):
                invalid.append(f)
                continue
            with Image.open(file) as im:
                if im.size!=(960,540):raise ValueError(f'Unexpected size in Unit {i} pose {f}')
                actual=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
            if actual!=hashes[str(f)]:
                changed[f]=dict(actual=actual,expected=hashes[str(f)])
            else:matched.append(f)
        diff=runs(p.offset[i]+j for j,f in enumerate(schedule,1) if f in changed)
        report['units'][str(i)]=dict(expected=n,matched=len(matched),checked_intervals=runs(matched+list(changed)),
            missing=len(missing),invalid=invalid,changed=changed,affected_joined=diff)
        report['matched']+=len(matched)
        report['different']+=len(changed)+len(invalid)
        report['missing']+=len(missing)
    report['complete']=report['matched']==2924
    report['passed_subset']=report['matched']>0 and report['different']==0
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,required=True)
    parser.add_argument('--json',type=Path)
    parser.add_argument('--all',action='store_true',help='Fail even on one missing pose')
    args=parser.parse_args()
    result=audit(Production(),args.reference)
    if args.json:
        if args.json.exists():raise FileExistsError(args.json)
        write(args.json,result)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['complete' if args.all else 'passed_subset'] else 2)
