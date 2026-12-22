import bpy,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage
s=bpy.context.scene
s.render.use_persistent_data=True;s.render.use_sequencer=False
out=Path(os.environ.get("CACHE","/tmp/opening"))/'u4'
for f in range(int(os.environ.get("FIRST",1745)),int(os.environ.get("LAST",1908))+1):
 stage.render(s,f,out/f'full{f:04}.png')
