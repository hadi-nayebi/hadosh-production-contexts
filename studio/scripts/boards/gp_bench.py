import bpy, sys, time, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
gp = bpy.data.grease_pencils.new("T"); ob = bpy.data.objects.new("T", gp); sc.collection.objects.link(ob)
cols = [(0.9,0.6,0.2,1),(0.2,0.3,0.6,1),(0.95,0.9,0.78,1)]
for i,c in enumerate(cols):
    for fill in (False, True):
        m = bpy.data.materials.new(f"m{i}{fill}"); bpy.data.materials.create_gpencil_data(m)
        g = m.grease_pencil; g.color=c; g.fill_color=c; g.show_stroke = not fill; g.show_fill = fill
        gp.materials.append(m)
d = gp.layers.new("L").frames.new(1).drawing
N = int(sys.argv[2]); k=0
t=time.time()
sizes=[24]*N
d.add_strokes(sizes)
import numpy as np
pos = np.zeros((N*24,3)); 
for j in range(N):
    cx, cz = (j%200)/200*16-8, (j//200)/(N/200)*9-4.5
    a = np.linspace(0,2*math.pi,24,endpoint=False)
    pos[j*24:(j+1)*24,0]=cx+0.03*np.cos(a); pos[j*24:(j+1)*24,2]=cz+0.03*np.sin(a)
d.attributes['position'].data.foreach_set('vector', pos.ravel())
def A(name, typ, dom):
    a = d.attributes.get(name)
    return a if a is not None else d.attributes.new(name, typ, dom)
A('radius','FLOAT','POINT').data.foreach_set('value', np.full(N*24,0.004))
A('opacity','FLOAT','POINT').data.foreach_set('value', np.ones(N*24))
A('cyclic','BOOLEAN','CURVE').data.foreach_set('value', np.ones(N,bool))
A('material_index','INT','CURVE').data.foreach_set('value', (np.arange(N)%3)*2+1)
A('fill_id','INT','CURVE').data.foreach_set('value', np.arange(N)+1)
for name,val in (('cyclic',True),):
    pass
st = d.strokes

print("build", round(time.time()-t,2), [a.name for a in d.attributes])
w=bpy.data.worlds.new('W'); sc.world=w; w.color=(0.5,0.5,0.5)
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0,-12,0); cam.rotation_euler = (1.5708,0,0)
sc.render.engine=sys.argv[1]; sc.view_settings.view_transform='Standard'
if sys.argv[1]=='BLENDER_EEVEE': sc.eevee.taa_render_samples = int(sys.argv[3])
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.filepath = f"/tmp/bench_{sys.argv[1]}.png"
t=time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time()-t,2))
t=time.time(); bpy.ops.render.render(write_still=True); print("render2", round(time.time()-t,2))
