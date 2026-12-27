# Proof stills for H215 photo restore: render frames 140 (Memory 01) and 660 (Memory 02)
# from the built+applied blend. Run inside Blender with blend open.
import bpy, os, sys
out = os.path.join(os.path.dirname(bpy.data.filepath), 'stills')
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
for name in ('Memory 01 • the tray', 'Memory 02 • speed'):
    hits = [o for o in bpy.data.objects if o.name == name]
    print('STILL-CHECK', name, [(o.name, o.library is None, [s.material.name if s.material else None for s in o.material_slots]) for o in hits])
    for o in hits:
        for s in o.material_slots:
            if s.material and s.material.node_tree:
                imgs = [n.image.name if n.image else None for n in s.material.node_tree.nodes
                        if n.bl_idname == 'ShaderNodeTexImage']
                print('STILL-CHECK material', s.material.name, 'images', imgs)
sc.render.resolution_percentage = 75
try:
    sc.cycles.samples = 4
    sc.cycles.use_denoising = False
except Exception as e:
    print('STILL-CHECK cycles set failed', e)
for f in (140, 660):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, 'u5-f%04d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('STILL-DONE', f, sc.render.filepath)
