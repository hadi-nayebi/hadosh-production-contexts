"""Token tile sprites (alpha): amber (token) and cream (human text), seen from above at 25 deg."""
import sys; sys.path.insert(0,'/home/claude/q4/blender')
from world_city import *
from mathutils import Vector
import bpy, math
for name,kw in [('tile_amber',dict(glow=1.3, edge=4.0, body=(0.75,0.24,0.02))),('tile_cream',dict(glow=0.5, edge=1.5, body=(0.90,0.84,0.72), edge_col=(1.0,0.95,0.85)))]:
    reset()
    m=token_resin(name, **kw)
    o=box(0,0,1.0,1.0,0.3,m,bevel=0.08,name='t')
    sun(elev=40, azim=-58, energy=3.0, angle=3, col=(1.0,0.86,0.70))
    sky(top=(0.2,0.2,0.25),horizon=(0.3,0.28,0.28),strength=0.6)
    camera(Vector((0,-2.2,5.0)),Vector((0,0,0.15)),lens=125)
    render(f'/home/claude/q4/render/sprites/{name}.png',256,256,samples=64,transparent=True)
