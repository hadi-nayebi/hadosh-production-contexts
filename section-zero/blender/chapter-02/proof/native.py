"""Native proof renderer. Run on the saved chapter in Blender. Supply a scratch directory and frames."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import light
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(exist_ok=True,parents=True)
for f in map(int,args[1:]):
    path=out/f'{f:05}.png'
    if path.exists():raise FileExistsError(path)
    s.frame_set(f)
    scale,n=light.profile(s)
    s.cycles.samples=n
    s.render.resolution_percentage=100*scale
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True,scene=s.name)
    print('PROOF',f,scale,n,flush=True)
