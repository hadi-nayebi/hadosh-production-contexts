# one-frame test for item 17: render frame F with the camera taken from frame TAU (nothing saved)
import bpy, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(bpy.data.filepath)), 'unit-05'))
import light
a = sys.argv[sys.argv.index('--') + 1:]
out, F = a[0], int(a[1]); taus = [int(x) for x in a[2:]]
s = bpy.context.scene; c = s.camera
os.makedirs(out, exist_ok=True)
for tau in taus:
    s.frame_set(tau); m = c.matrix_world.copy()
    c.animation_data_clear() if False else None
    act = c.animation_data.action; c.animation_data.action = None
    s.frame_set(F); c.matrix_world = m; bpy.context.view_layer.update()
    r = light.Renderer(s); r.render(os.path.join(out, 'f%04d_cam%04d.png' % (F, tau))); r.close()
    c.animation_data.action = act
print('OK')
