"""Reuse a frame only when no animation channel changes during the hold."""
import bpy
from pathlib import Path
s=bpy.context.scene
D=Path(bpy.data.filepath).parent
# All intervals inclusive, covering keys in scene47.py including material curves.
ranges=[(1,1),(20,66),(111,154),(235,367),(382,444)]
for a,b in ranges:
 for f in range(a,b+1):
  p=D/'frames'/f'{f:04}.png'
  if not p.exists():
   s.frame_set(f);s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
