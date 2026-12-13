"""A1: Powers-of-ten pull-back from one 1-cm token tile on top of the 2026 month cube
to the dusk model city. Camera distance is log-interpolated (constant zoom rate),
eased with smootherstep. Usage: a1_pull.py test | a1_pull.py frames START END"""
import sys,time,math; sys.path.insert(0,'/home/claude/q4/blender')
from world_city import *
from mathutils import Vector
import bpy
FPS=30; T0=0.4; T1=6.6; NF=int(8.0*FPS)          # frames 0..239 cover film 0-8 s
s=SIDE['2026']; cx,cy=-300,350
S=reset()
city(clear=(cx,cy,s*0.72+60), extent=8000, core=(cx,cy), core_r=3200)
side=token_resin("cube", grain=6.0, glow=0.08, edge=6.0, body=(0.45,0.10,0.005))
# top face: same resin with a 1.2 cm tile grid of dark gaps fading with view distance
top=token_resin("cube_top", glow=0.24, edge=3.0, body=(0.50,0.12,0.006))
nt=top.node_tree; b=nt.nodes["Principled BSDF"]
tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
def gl(ax):
    d=nt.nodes.new("ShaderNodeMath"); d.operation='DIVIDE'; d.inputs[1].default_value=0.012; nt.links.new(sep.outputs[ax],d.inputs[0])
    f=nt.nodes.new("ShaderNodeMath"); f.operation='FRACT'; nt.links.new(d.outputs[0],f.inputs[0])
    a=nt.nodes.new("ShaderNodeMath"); a.operation='SUBTRACT'; a.inputs[1].default_value=0.5; nt.links.new(f.outputs[0],a.inputs[0])
    ab=nt.nodes.new("ShaderNodeMath"); ab.operation='ABSOLUTE'; nt.links.new(a.outputs[0],ab.inputs[0])
    g=nt.nodes.new("ShaderNodeMath"); g.operation='GREATER_THAN'; g.inputs[1].default_value=0.42; nt.links.new(ab.outputs[0],g.inputs[0]); return g
gx,gy=gl("X"),gl("Y")
mx=nt.nodes.new("ShaderNodeMath"); mx.operation='MAXIMUM'; nt.links.new(gx.outputs[0],mx.inputs[0]); nt.links.new(gy.outputs[0],mx.inputs[1])
cam=nt.nodes.new("ShaderNodeCameraData"); fd=nt.nodes.new("ShaderNodeMapRange")
fd.inputs[1].default_value=0.8; fd.inputs[2].default_value=6.0; fd.inputs[3].default_value=1.0; fd.inputs[4].default_value=0.0
nt.links.new(cam.outputs["View Distance"],fd.inputs[0])
k=nt.nodes.new("ShaderNodeMath"); k.operation='MULTIPLY'; nt.links.new(mx.outputs[0],k.inputs[0]); nt.links.new(fd.outputs[0],k.inputs[1])
mix=nt.nodes.new("ShaderNodeMix"); mix.data_type='RGBA'
nt.links.new(k.outputs[0],mix.inputs["Factor"]); mix.inputs["A"].default_value=(0.50,0.12,0.006,1); mix.inputs["B"].default_value=(0.02,0.01,0.005,1)
nt.links.new(mix.outputs["Result"],b.inputs["Base Color"])
o=box(cx,cy,s,s,s,side,bevel=0.004,name="cube2026"); o.data.materials.append(top)
for p in o.data.polygons:
    if p.normal.z>0.9: p.material_index=1
# real tiles around the hero tile
def snap(c,o): k=round((o-c)/0.012-0.5); return c+(k+0.5)*0.012
hx,hy,hz=snap(cx,cx-s/2+30),snap(cy,cy-s/2+30),s
tiles=tile_patch(hx,hy,hz,n=31,size=0.0102,thick=0.001)
tiles.data.materials[0]=token_resin("tile", glow=0.24, edge=3.0, body=(0.50,0.12,0.006))
H=(0.085,0.08,0.09)
sun(elev=12, azim=-58, energy=1.6, angle=1.5, col=(1.0,0.82,0.62))
sky(top=(0.02,0.025,0.04),horizon=H,strength=1.0)
apply_haze(3500, 8000, col=H, amount=1.0, power=1.1)
TILE=Vector((hx,hy,hz+0.0011)); CEN=Vector((cx,cy,s*0.60))
D0,D1=0.055,5600.0
DIR0=Vector((-0.30,-0.42,0.86)).normalized(); DIR1=Vector((-0.55,-0.75,0.30)).normalized()
def sst(x): x=min(1,max(0,x)); return x*x*x*(x*(x*6-15)+10)
def cam_at(t):
    u=sst((t-T0)/(T1-T0))
    d=D0*(D1/D0)**u
    lf=math.log(d/D0)/math.log(D1/D0)                # 0..1 in log space
    w=sst((lf-0.80)/0.20)                           # target drifts to cube centre late
    tgt=TILE.lerp(CEN,w)
    dv=DIR0.lerp(DIR1,sst((lf-0.45)/0.55)).normalized()
    return tgt+dv*d, tgt, d
def place(t):
    loc,tgt,d=cam_at(t)
    fst = 5.6 if d<0.5 else (None if d>50 else 5.6+ (d-0.5)*2)
    camera(loc,tgt,lens=38,fstop=fst,focus=(loc-tgt).length,clip=max(d*60,200))
    bpy.context.scene.camera.data.clip_start=max(d/200,0.0002)
def inside(p): return abs(p.x-cx)<s/2+5 and abs(p.y-cy)<s/2+5 and p.z<s+0.0005
bad=[round(f/FPS,2) for f in range(NF) if inside(cam_at(f/FPS)[0])]
print('inside frames:',bad[:5],len(bad))
if sys.argv[-1]=='test':
    for t in [0.0,2.6,3.6]:
        place(t); render(f'/tmp/a1_{t:.1f}.png',480,270,samples=12)
else:
    a,bb=int(sys.argv[-2]),int(sys.argv[-1])
    for f in range(a,bb):
        out=f'/home/claude/q4/render/a1/{f:04d}.png'
        import os
        if os.path.exists(out): continue
        t0=time.time(); place(f/FPS); render(out,1920,1080,samples=int(os.environ.get("SPP","14"))); print(f, round(time.time()-t0,1), flush=True)
