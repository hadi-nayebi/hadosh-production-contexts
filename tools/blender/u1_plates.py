"""U1 plates at the A1 end camera, rendered 10% overscan (2112x1188) so the player can drift/push.
Outputs: base.png (month cube only), rise_2024/####.png + rise_pub/####.png (border crops),
all3.png, slabs.png, anchors.json. Usage: u1_plates.py [only=name,name] [spp=N]"""
import sys, os, json, math; sys.path.insert(0,'/home/claude/q4/blender')
from scene_u1 import *
OS=1.1; W,Hh=2112,1188; OUT='/home/claude/q4/render/u1/'
args=dict(a.split('=') for a in sys.argv[1:] if '=' in a)
ONLY=args.get('only','').split(',') if 'only' in args else None
SPP=int(args.get('spp','24'))
def want(k): return ONLY is None or k in ONLY
build(carve=True)
c26=box(cx,cy,s,s,s,resin('c26'),bevel=0.004,name='c26')
c24=box(C2024.x,C2024.y,SIDES['2024'],SIDES['2024'],SIDES['2024'],resin('c24'),bevel=0.004,name='c24')
PAPER=dict(body=(0.80,0.72,0.58),glow=0.03,edge=1.2,edge_col=(1.0,0.93,0.80))
cp=box(CPUB.x,CPUB.y,SIDES['pub'],SIDES['pub'],SIDES['pub'],resin('cp',**PAPER),bevel=0.004,name='cp')
light(); apply_haze(3500, 8000, col=H, amount=1.0, power=1.1)
end_camera(OS)
sc=bpy.context.scene
d24=bpy.data.objects.get('doomed0'); dpb=bpy.data.objects.get('doomed1')
def setv(o,v):
    if o: o.hide_render=not v
def rise(o,doom,u):
    k=1-(1-min(1,max(0,u)))**5                       # ease-out-quint
    o.scale=(1,1,max(k,1e-3)); o.hide_render=(u<=0)
    if doom:
        kd=min(1,max(0,u/0.6)); doom.scale=(1,1,max(1e-3,1-kd*kd*kd)); doom.hide_render=(kd>=1)
# anchors (film pixel coords = overscan coords minus margin)
mx,my=(W-1920)/2,(Hh-1080)/2
pts={}
for nm,c in [('2026',C2026),('2024',C2024),('pub',CPUB)]:
    a=SIDES[nm]/2
    pts[nm+'_top']=(c.x,c.y,2*a); pts[nm+'_base']=(c.x,c.y,0)
    for sx in(-1,1):
        for sy in(-1,1):
            for zz in(0,1): pts[f'{nm}_c{sx}{sy}{zz}']=(c.x+sx*a,c.y+sy*a,zz*2*a)
sc.render.resolution_x=W; sc.render.resolution_y=Hh
pr=project(pts,W,Hh)
anch={k:[round(v[0]-mx,1),round(v[1]-my,1)] for k,v in pr.items()}
bb={}
for nm in ['2026','2024','pub']:
    xs=[v[0] for k,v in pr.items() if k.startswith(nm+'_c')]; ys=[v[1] for k,v in pr.items() if k.startswith(nm+'_c')]
    bb[nm]=[min(xs),min(ys),max(xs),max(ys)]
# shadow tips: top corners pushed along the sun direction to the ground
sunobj=[o for o in bpy.data.objects if o.type=='LIGHT'][0]
sd=(sunobj.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
tips={}
for nm,c in [('2024',C2024),('pub',CPUB)]:
    a=SIDES[nm]/2; hh=2*a
    for sx in(-1,1):
        for sy in(-1,1):
            p=Vector((c.x+sx*a,c.y+sy*a,hh)); tt=-p.z/sd.z; tips[f'{nm}{sx}{sy}']=tuple(p+sd*tt)
prt=project(tips,W,Hh)
for nm in ['2024','pub']:
    xs=[v[0] for k,v in prt.items() if k.startswith(nm)]+[bb[nm][0],bb[nm][2]]
    ys=[v[1] for k,v in prt.items() if k.startswith(nm)]+[bb[nm][1],bb[nm][3]]
    bb[nm+'_region']=[max(0,int(min(xs))-60),max(0,int(min(ys))-60),min(W,int(max(xs))+60),min(Hh,int(max(ys))+60)]
json.dump({"frame":[1920,1080],"overscan":[W,Hh],"anchors":anch,"bbox_overscan":bb},open(OUT+'anchors.json','w'),indent=1)
print('regions',bb.get('2024_region'),bb.get('pub_region'))
def still(name,spp=SPP):
    sc.render.use_border=False; render(OUT+name+'.png',W,Hh,samples=spp)
if want('base'):
    rise(c24,d24,0); rise(cp,dpb,0); still('base')
for nm,o,doom in [('2024',c24,d24),('pub',cp,dpb)]:
    if not want('rise_'+nm): continue
    os.makedirs(OUT+'rise_'+nm,exist_ok=True)
    x0,y0,x1,y1=bb[nm+'_region']
    sc.render.use_border=True; sc.render.use_crop_to_border=True
    sc.render.border_min_x=x0/W; sc.render.border_max_x=x1/W; sc.render.border_min_y=1-y1/Hh; sc.render.border_max_y=1-y0/Hh
    other=(cp,dpb) if nm=='2024' else (c24,d24)
    rise(*other, 0 if nm=='2024' else 1)
    for f in range(0,31):
        rise(o,doom,f/30); p=OUT+f'rise_{nm}/{f:04d}.png'
        if not os.path.exists(p): render(p,W,Hh,samples=SPP)
    sc.render.use_border=False
if want('all3'):
    rise(c24,d24,1); rise(cp,dpb,1); still('all3')
if want('slabs'):
    rise(c24,d24,1); rise(cp,dpb,1)
    # 10.7 equal-volume slabs: lines every s/10.7 metres; the lowest slab glows cream (= all public text)
    sl=s/ (3.2e15/3.0e14)
    m=bpy.data.materials['c26']; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sp.inputs[0])
    dv=nt.nodes.new('ShaderNodeMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=sl; nt.links.new(sp.outputs['Z'],dv.inputs[0])
    fr=nt.nodes.new('ShaderNodeMath'); fr.operation='FRACT'; nt.links.new(dv.outputs[0],fr.inputs[0])
    ln=nt.nodes.new('ShaderNodeMath'); ln.operation='LESS_THAN'; ln.inputs[1].default_value=0.035; nt.links.new(fr.outputs[0],ln.inputs[0])
    low=nt.nodes.new('ShaderNodeMath'); low.operation='LESS_THAN'; low.inputs[1].default_value=sl; nt.links.new(sp.outputs['Z'],low.inputs[0])
    col=nt.nodes.new('ShaderNodeMix'); col.data_type='RGBA'; col.inputs['A'].default_value=(0.45,0.10,0.005,1); col.inputs['B'].default_value=(0.85,0.78,0.64,1)
    nt.links.new(low.outputs[0],col.inputs['Factor'])
    col2=nt.nodes.new('ShaderNodeMix'); col2.data_type='RGBA'; col2.inputs['B'].default_value=(0.03,0.01,0.004,1)
    nt.links.new(col.outputs['Result'],col2.inputs['A']); nt.links.new(ln.outputs[0],col2.inputs['Factor'])
    nt.links.new(col2.outputs['Result'],b.inputs['Base Color'])
    # dark cut lines carry no glow; the cream slab glows cream, not amber
    src=b.inputs['Emission Strength'].links[0].from_socket
    inv=nt.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.0; nt.links.new(ln.outputs[0],inv.inputs[1])
    es=nt.nodes.new('ShaderNodeMath'); es.operation='MULTIPLY'; nt.links.new(src,es.inputs[0]); nt.links.new(inv.outputs[0],es.inputs[1])
    nt.links.new(es.outputs[0],b.inputs['Emission Strength'])
    ec=nt.nodes.new('ShaderNodeMix'); ec.data_type='RGBA'; ec.inputs['A'].default_value=tuple(b.inputs['Emission Color'].default_value); ec.inputs['B'].default_value=(1.0,0.93,0.80,1)
    nt.links.new(low.outputs[0],ec.inputs['Factor']); nt.links.new(ec.outputs['Result'],b.inputs['Emission Color'])
    still('slabs')
