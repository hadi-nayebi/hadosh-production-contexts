"""Regenerate bracketing pictures and representatives of each edit from a saved scene."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from direction8 import *
d=Path(sys.argv[sys.argv.index('--')+1]).resolve()
g=[178,316,820,915,2395,2471,2981,3087]
if 'Direction R6' in s:g.extend([224,844,2446,3030])
d.mkdir(exist_ok=True,parents=True)
stamp=d/'source'
signature=sha(bpy.data.filepath)
if not stamp.exists():stamp.write_text(signature)
assert stamp.read_text()==signature
def done(f):
 p=d/('%05d.png'%f)
 return p.exists() and p.read_bytes()[-8:-4]==b'IEND'
render(d,[f for f in sorted(g) if not done(f)])
