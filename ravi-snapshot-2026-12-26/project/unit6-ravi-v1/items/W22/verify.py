import bpy, sys, json, hashlib
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
OBJS = ['Use 1'] + ['Arc 1 %d' % i for i in range(12)]
out = sys.argv[sys.argv.index('--')+1]
d = {'sig_other': L.all_curves_signature(skip=OBJS), 'dump': L.dump(OBJS + ['Use 2','Arc 2 0','kayak | line','Head | canoe'], 1095, 1345)}
json.dump(d, open(out,'w'))
