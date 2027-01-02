"""Evaluate a private revision against the approved source, capture a camera edit or request a cache range."""
import bpy,sys,time,json,os,hashlib,argparse,subprocess as sp,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import camera,edits,project
s=bpy.context.scene
parser=argparse.ArgumentParser()
parser.add_argument('--change',type=Path,help='A JSON object of typed overrides')
parser.add_argument('--capture-camera',type=Path)
parser.add_argument('--cache',type=Path,default=ROOT.parent/'chapter2-cache')
parser.add_argument('--frames',nargs='+',type=int)
parser.add_argument('--range',nargs=2,type=int)
parser.add_argument('--out',type=Path)
parser.add_argument('--plan',action='store_true')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
if args.capture_camera:
    if args.capture_camera.exists():raise FileExistsError(args.capture_camera)
    records=camera.capture(s.camera)
    edits.atomic(args.capture_camera,json.dumps(dict(rail=records),indent=2).encode())
    print('Captured optical channels only. Other scene changes remain in the working copy.')
    raise SystemExit(0)
cfg=edits.read('chapter.json')
delta=json.loads(args.change.read_text())if args.change else {}
if set(delta)-{'rail','profile','caption','grid_width','hold','copy_scale','markers','retract'}:
    raise ValueError('Unknown controls. Edit typed source and rebuild in a fresh folder.')
cfg.update(delta)
edits.validate(cfg)
original=Path(bpy.data.filepath)
if original.resolve()!=(ROOT/'Chapter-2.blend').resolve():raise ValueError('Load the approved scene from this same packet.')
filehash=edits.sha(original)
if (ROOT/'release.json').exists():
    lock=edits.read('release.json')
    if filehash!=lock['scene'] or edits.picture_source()!=lock['picture']:
        raise ValueError('Scene or source changed. Rebuild, test and freeze this revision in a new folder.')
bounds=edits.update(s,cfg)
plan=edits.plan(cfg,bounds)
print('FORECAST',json.dumps(plan,sort_keys=True),flush=True)
if args.plan:raise SystemExit(0)
if args.frames:frames=args.frames
elif args.range:frames=list(range(args.range[0],args.range[1]+1))
else:raise ValueError('Specify --frames or --range')
if not frames or min(frames)<1 or max(frames)>11608:raise ValueError('Outside chapter')
if not args.out:raise ValueError('Supply a fresh --out folder')
if args.out.exists():raise FileExistsError(args.out)
args.out.mkdir(parents=True)
cache=edits.Cache(args.cache,edits.digest([edits.picture_source(),filehash]))
renderer=None
def raster(f):
    global renderer
    if renderer is None:renderer=project.Projector()
    return renderer.raster(f)
start=time.monotonic()
results={}
for f in frames:
    rec=cache.obtain(cfg,plan,f,raster)
    results[f]=rec
    shutil.copyfile(cache.root/(rec['key']+'.png'),args.out/f'{f:05d}.png')
report=dict(source_sha256=filehash,revision=delta,forecast=plan,seconds=round(time.monotonic()-start,5),
            renders=cache.renders,hits=cache.hits,frames=results)
edits.atomic(args.out/'receipt.json',json.dumps(report,indent=1).encode())
print('Frames',len(frames),'Rendered',cache.renders,'Reused',cache.hits,'Time',report['seconds'],flush=True)
