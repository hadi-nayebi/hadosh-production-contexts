import bpy, sys, mathutils, re, collections
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
import origin_grid as og
s=bpy.context.scene
print('SCENE',s.frame_end,[ (m.name,m.frame) for m in s.timeline_markers])
for t in bpy.data.texts:
    for line in t.as_string().splitlines():
        if 'dimensions' in line or 'axes?' in line: print('TXT',t.name,line[:600])
names=[o.name for o in s.objects]
pre=collections.Counter(re.split(r' \| | \d|\s[+−-]',n)[0] for n in names)
print('PRE',sorted(pre.items(),key=lambda x:-x[1])[:60])
for f in (318,330,365,400,470,505,540,547,560,565,575,590,600):
    s.frame_set(f); a=[s.objects.get('Axis %d 0'%j) for j in range(3)]
    print('AX',f,[round(o.color[3],3) if o else None for o in a])
s.frame_set(547); cf=og._cam_frame(s.camera,s)
for o in s.objects:
    if o.color[3]>.05 and o.type in('MESH','FONT') and re.search(r'(?i)head|pin|drum|ray|shaft',o.name):
        c=sum((o.matrix_world@mathutils.Vector(b) for b in o.bound_box),mathutils.Vector())/8; p=og._project(c,cf)
        if p and -50<p[0]<1330 and -50<p[1]<770: print('OBJ',o.name,[round(x) for x in p[:2]],round(o.color[3],2))
o=s.objects.get('Axis 0 0'); print('AXOBJ', o.matrix_world.translation if o else None, s.camera.matrix_world.translation)
