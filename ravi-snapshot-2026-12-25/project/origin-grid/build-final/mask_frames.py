import sys, bpy, numpy as np
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import grid_prep as gp
out = sys.argv[sys.argv.index('--') + 1]; frames = [int(x) for x in sys.argv[sys.argv.index('--') + 2:]]
sc = bpy.context.scene; s = gp.Shots(sc); G = gp.grid_objs()
for f in frames:
    gp.set_hidden(G, False); a = s.img(f, '%s/mask-f%04d-grid.png' % (out, f))
    gp.set_hidden(G, True); b = s.img(f, '%s/mask-f%04d-nogrid.png' % (out, f))
gp.set_hidden(G, False); s.close(); print('MASKFRAMES DONE')
