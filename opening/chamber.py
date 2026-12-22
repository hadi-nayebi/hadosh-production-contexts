"""Evaluate the animated terminal behind the 3D graph."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage,move,portal
s=stage.workshop()
move.volume(s)
portal.build(s,1788,1908)
out=Path(os.environ.get("CACHE","/tmp/opening"))/"u4"
out.mkdir(exist_ok=True,parents=True)
for f in range(1788,1909):stage.render(s,f,out/f'full{f:04}.png')
