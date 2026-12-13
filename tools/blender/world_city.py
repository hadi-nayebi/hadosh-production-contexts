"""The maquette city at literal scale (1 token = 1 cm tile). Units: metres."""
import bpy, bmesh, math, random, sys
sys.path.insert(0,'/home/claude/q4/blender')
from maquette import *
from mathutils import Vector

FONT='/home/claude/tools/fonts/ttf/IBMPlexSans-Medium.ttf'
SIDE={'2024':(9.7e12/1e6)**(1/3), '300T':(3.0e14/1e6)**(1/3), '2026':(3.2e15/1e6)**(1/3)}
# side lengths in metres: 1 token = 1 cm^3 = 1e-6 m^3

def instanced_boxes(name, specs, m, bevel=0.0):
    """Build one mesh holding many boxes: specs=[(x,y,w,d,h)] (fast, from_pydata)."""
    verts=[]; faces=[]
    cube=[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),(-.5,-.5,1),(.5,-.5,1),(.5,.5,1),(-.5,.5,1)]
    cf=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    for (x,y,w,d,h) in specs:
        o=len(verts)
        verts+= [(x+cx*w, y+cy*d, cz*h) for (cx,cy,cz) in cube]
        faces+= [tuple(o+i for i in f) for f in cf]
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if bevel:
        bv=o.modifiers.new('bev','BEVEL'); bv.width=bevel; bv.segments=1; bv.limit_method='ANGLE'
    return o

def _noise(x,y,seed=0):
    # smooth value noise from summed sines (deterministic, no deps)
    return (math.sin(x*0.0011+seed)*math.cos(y*0.0013-seed*0.7)+0.6*math.sin((x+y)*0.0023+seed*1.3)+0.35*math.cos((x-y)*0.0041+seed*2.1))/1.95

def city(seed=4, extent=6200, clear=(0,0,0), river=True, core=(0,0), core_r=2600, carve=()):
    """Designed model city. Avenues every 5 blocks, varied blocks, a river, parks,
    towers rising toward the core. clear=(x,y,r) leaves a plaza."""
    random.seed(seed)
    W=plaster("plaster",(0.80,0.785,0.75),0.82); P=plaster("park",(0.50,0.54,0.44),0.95)
    G=board("board",(0.16,0.155,0.15)); WAT=plaster("water",(0.10,0.12,0.15),0.15)
    box(0,0,extent*4,extent*4,2,G,z=-2.05,bevel=0)
    specs=[]; parks=[]
    def river_y(x): return -1100+320*math.sin(x/1100.0)
    # irregular grid lines
    xs=[-extent]; 
    while xs[-1]<extent: xs.append(xs[-1]+random.choice([120,130,150,170]) + (55 if len(xs)%5==0 else 24))
    ys=[-extent]
    while ys[-1]<extent: ys.append(ys[-1]+random.choice([110,120,140,160]) + (55 if len(ys)%6==0 else 24))
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            gx=24 if i%5 else 55; gy=24 if j%6 else 55
            x0,x1=xs[i]+gx/2, xs[i+1]-gx/2; y0,y1=ys[j]+gy/2, ys[j+1]-gy/2
            cx,cy=(x0+x1)/2,(y0+y1)/2; bw,bd=x1-x0,y1-y0
            if math.hypot(cx-clear[0],cy-clear[1])<clear[2]: continue
            if river and abs(cy-river_y(cx))<150: continue
            if _noise(cx,cy,seed)>0.78: parks.append((cx,cy,bw,bd)); continue
            r=math.hypot(cx-core[0],cy-core[1]); c=max(0.0,1-r/core_r)
            # split into lots
            nx=random.choice([1,2,2,3]); ny=random.choice([1,2,2])
            for a_ in range(nx):
                for b_ in range(ny):
                    lw=bw/nx; ld=bd/ny
                    lx=x0+lw*(a_+0.5); ly=y0+ld*(b_+0.5)
                    h=random.uniform(10,24)*(1+0.6*_noise(lx,ly,seed+3))
                    h+= (c**1.6)*random.choice([20,40,70,110,160,230,320])*random.uniform(0.75,1.15)
                    fw=lw*random.uniform(0.78,0.94); fd=ld*random.uniform(0.78,0.94)
                    specs.append((lx,ly,fw,fd,max(6,h)))
                    if h>70 and random.random()<0.55:
                        specs.append((lx,ly,fw*random.uniform(0.45,0.65),fd*random.uniform(0.45,0.65),h*random.uniform(1.2,1.5)))
    doomed={}
    if carve:
        keep=[]
        for sp in specs:
            hit=None
            for k,(qx,qy,hf) in enumerate(carve):
                if abs(sp[0]-qx)<hf+sp[2]/2 and abs(sp[1]-qy)<hf+sp[3]/2: hit=k; break
            (keep if hit is None else doomed.setdefault(hit,[])).append(sp)
        specs=keep
    instanced_boxes("city",specs,W)
    for k,v in doomed.items(): instanced_boxes("doomed%d"%k,v,W)
    instanced_boxes("parks",[(x,y,w,d,1.5) for (x,y,w,d) in parks],P)
    if river:
        verts=[];faces=[]
        X=list(range(-int(extent*1.5), int(extent*1.5), 60))
        for k,x in enumerate(X):
            cy=river_y(x); verts+= [(x,cy-130,0.4),(x,cy+130,0.4)]
            if k: faces.append((2*k-2,2*k,2*k+1,2*k-1))
        me=bpy.data.meshes.new('river'); me.from_pydata(verts,[],faces); o=bpy.data.objects.new('river',me)
        bpy.context.collection.objects.link(o); me.materials.append(WAT)
    return specs

def tile_top_material(pitch=0.012):
    """Top of a token cube: amber glass with a 1.2 cm tile grid that fades with view distance."""
    m=amber_glass("cube_top", glow=0.45, col=(1.0,0.38,0.04))
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"],sep.inputs[0])
    def gridline(axis):
        d=nt.nodes.new("ShaderNodeMath"); d.operation='DIVIDE'; d.inputs[1].default_value=pitch
        nt.links.new(sep.outputs[axis],d.inputs[0])
        f=nt.nodes.new("ShaderNodeMath"); f.operation='FRACT'; nt.links.new(d.outputs[0],f.inputs[0])
        s=nt.nodes.new("ShaderNodeMath"); s.operation='SUBTRACT'; s.inputs[1].default_value=0.5; nt.links.new(f.outputs[0],s.inputs[0])
        a=nt.nodes.new("ShaderNodeMath"); a.operation='ABSOLUTE'; nt.links.new(s.outputs[0],a.inputs[0])
        g=nt.nodes.new("ShaderNodeMath"); g.operation='GREATER_THAN'; g.inputs[1].default_value=0.45; nt.links.new(a.outputs[0],g.inputs[0])
        return g
    gx=gridline("X"); gy=gridline("Y")
    mx=nt.nodes.new("ShaderNodeMath"); mx.operation='MAXIMUM'; nt.links.new(gx.outputs[0],mx.inputs[0]); nt.links.new(gy.outputs[0],mx.inputs[1])
    cam=nt.nodes.new("ShaderNodeCameraData")
    fade=nt.nodes.new("ShaderNodeMapRange"); fade.inputs[1].default_value=0.6; fade.inputs[2].default_value=4.0
    fade.inputs[3].default_value=1.0; fade.inputs[4].default_value=0.0
    nt.links.new(cam.outputs["View Distance"],fade.inputs[0])
    k=nt.nodes.new("ShaderNodeMath"); k.operation='MULTIPLY'; nt.links.new(mx.outputs[0],k.inputs[0]); nt.links.new(fade.outputs[0],k.inputs[1])
    inv=nt.nodes.new("ShaderNodeMath"); inv.operation='MULTIPLY_ADD'; inv.inputs[1].default_value=-0.85; inv.inputs[2].default_value=1.0
    nt.links.new(k.outputs[0],inv.inputs[0])
    em=nt.nodes.new("ShaderNodeMath"); em.operation='MULTIPLY'; em.inputs[1].default_value=0.45
    nt.links.new(inv.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],b.inputs["Emission Strength"])
    rg=nt.nodes.new("ShaderNodeMath"); rg.operation='MULTIPLY_ADD'; rg.inputs[1].default_value=0.5; rg.inputs[2].default_value=0.1
    nt.links.new(k.outputs[0],rg.inputs[0]); nt.links.new(rg.outputs[0],b.inputs["Roughness"])
    return m

def token_cube(side, x, y, name, top_tiles=False, z=0.0):
    side_m=amber_glass(name+"_side", grain=max(side/120,0.5), glow=0.45, col=(1.0,0.38,0.04))
    o=box(x,y,side,side,side,side_m,z=z,bevel=0.002,name=name)
    if top_tiles:
        tm=tile_top_material()
        o.data.materials.append(tm)
        for p in o.data.polygons:
            if p.normal.z>0.9: p.material_index=1
    return o

TOKENS=["the"," of","ing"," to","tok","en","lang","uage"," and"," a","ed"," in","s"," is"," word","pre","dict"," next"," that"," it"]
def tile_patch(cx, cy, cz, n=21, pitch=0.012, size=0.0102, thick=0.004, hero_text="token", texts=True):
    """Real tile objects around the hero at (cx,cy) on a surface at height cz."""
    A=amber_glass("tile", glow=0.55, col=(1.0,0.40,0.05))
    INK=plaster("ink",(0.98,0.93,0.84),0.4)
    INK.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value=(1.0,0.92,0.78,1)
    INK.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=0.6
    specs=[]; random.seed(3)
    h=n//2
    for i in range(-h,h+1):
        for j in range(-h,h+1):
            jit=random.uniform(-0.0004,0.0004)
            specs.append((cx+i*pitch+jit, cy+j*pitch+random.uniform(-0.0004,0.0004), size, size, thick*random.uniform(0.9,1.1)))
    me=bpy.data.meshes.new('tiles'); bm=bmesh.new()
    for (x,y,w,d,hh) in specs:
        r=bmesh.ops.create_cube(bm,size=1.0)
        for v in r['verts']: v.co=Vector((x+v.co.x*w, y+v.co.y*d, cz+v.co.z*hh+hh/2))
    bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new('tiles',me); bpy.context.collection.objects.link(o); me.materials.append(A)
    bv=o.modifiers.new('bev','BEVEL'); bv.width=0.0009; bv.segments=3
    if texts:
        k=0
        for i in range(-4,5):
            for j in range(-4,5):
                t = hero_text if (i==0 and j==0) else TOKENS[k%len(TOKENS)]; k+=1
                cu=bpy.data.curves.new('t','FONT'); cu.body=t.strip(); cu.font=bpy.data.fonts.load(FONT,check_existing=True)
                cu.size=0.0042 if (i==0 and j==0) else 0.0030; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=0.00008
                to=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(to)
                to.location=(cx+i*pitch, cy+j*pitch, cz+thick+0.00002); to.data.materials.append(INK)
    return o
