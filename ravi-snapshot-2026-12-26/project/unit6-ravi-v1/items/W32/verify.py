import sys, os, bpy, json, subprocess
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
OBJS = ['Step • original • shaft', 'Step • original • head']
out = sys.argv[sys.argv.index('--') + 1]
d = {'sig': L.all_curves_signature(skip=OBJS), 'dump': L.dump(OBJS, 1530, 1570)}
json.dump(d, open(out, 'w'))
print('sig', d['sig'])
