import bpy, time, sys
print(bpy.app.version_string)
print([a for a in dir(bpy.data) if 'grease' in a])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
gp = bpy.data.grease_pencils.new("T")
ob = bpy.data.objects.new("T", gp); sc.collection.objects.link(ob)
m = bpy.data.materials.new("ink"); bpy.data.materials.create_gpencil_data(m)
m.grease_pencil.color = (0.2,0.1,0.05,1); m.grease_pencil.show_fill = True;  print("mat", [a for a in dir(m.grease_pencil) if not a.startswith("_")]); m.grease_pencil.fill_color=(0.9,0.6,0.2,1)
gp.materials.append(m)
L = gp.layers.new("L"); fr = L.frames.new(1); d = fr.drawing
d.add_strokes([4])
s = d.strokes[0]
pts = [(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)]
for i,p in enumerate(pts):
    s.points[i].position = p; s.points[i].radius = 0.05
s.cyclic = True
s.fill_opacity = 1.0
print("drawing", [a for a in dir(d) if not a.startswith("_")])
print("isfill", m.grease_pencil.is_fill_visible)
d.tag_positions_changed() if hasattr(d,"tag_positions_changed") else None
sc.view_settings.view_transform = "Standard"
print("fill_opacity", s.fill_opacity, "fill_color", tuple(s.fill_color))
print("stroke attrs", [a for a in dir(s) if not a.startswith('_')])
print("point attrs", [a for a in dir(s.points[0]) if not a.startswith('_')])
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0,-6,0); cam.rotation_euler = (1.5708,0,0)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
w = bpy.data.worlds.new("W"); sc.world = w; w.color = (0.8,0.8,0.8)
print("engines", [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items])
for eng in sys.argv[1:]:
    sc.render.engine = eng
    if eng == 'CYCLES': sc.cycles.samples = 4
    sc.render.filepath = f"/tmp/gp_{eng}.png"
    t=time.time(); bpy.ops.render.render(write_still=True); print(eng, "render", round(time.time()-t,2), "s")
