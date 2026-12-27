"""FA-J13: Unit 6's one grid = the common origin's grid (prefix 'Common grid'), FILM_FRAME axes, origin =
Hub | common exactly. Narration reasons (Hadi Dec 24 21:54-56, case by case):
- Event A f1-1348: the fleet arrows all start at the common origin and the words are about the three
  axes they share ("put that difference on our three axes" f326-363, "three dimensions" f541-568, then a
  different three f634-1304) -> grid on for the whole subject window, constant contrast, no fade-out
  while the arrows are the subject (Hadi #28: it left at f672).
- No grid f1349-1629: "Look at the houseboat... that little step from the tip of boatness" is one step
  from a tip, not a coordinate space the words open.
- Event B f1630-2346: "take a copy back to the common origin" f1630, house fan from the same hub to the
  end ("the direction we followed was its average" f2220-2290).
- Removed: old local #14 (at O, 1.023 u off the arrows' hub) and house-fit #17 (0.500 u off, Z 83.2 deg
  off world): a shown grid sits exactly on its arrows' hub and shares the one Z/XY.
Alpha floor: one world constant 0.45 (cap='event'), so median segment alpha ~0.24 > gate floor 0.20 with
constant contrast; the old 0.10796 floor is what read as dimming/gone (FRAME-AUDIT-U6 row 4).
Dashed Axis rods: alpha re-keyed to the same two windows (on f326-1348, off after; they name the axes)."""
import bpy, sys, os, json, time, statistics
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
from mathutils import Vector
import u5geom as g
from kit import origin_grid as og
t0=time.time()
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]
sc=bpy.context.scene
hub=bpy.data.objects['Hub | common']; FAR=Vector(hub.location)
L=statistics.median((Vector(g.tips[k])*g.S).length for k in g.names)
words=json.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/timing/words-u6.json'))
WORDS=[(w['f0'],w['f1']) for w in words]
old=[o for o in bpy.data.objects if o.name.startswith('Origin grid')]
for o in old: bpy.data.objects.remove(o,do_unlink=True)
c=bpy.data.collections.get('Origin grid')
if c: bpy.data.collections.remove(c)
axes=(Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
sA=og.Spec(FAR,axes,L,appear=-60,pulse_word=558,leave=1390,z_axis=False,words=WORDS,
           name='U6 common fleet',role='common',cap='event',quiet=[(358,428)])
sB=og.Spec(FAR,axes,L,appear=1630,pulse_word=None,leave=sc.frame_end+45,z_axis=False,words=WORDS,
           name='U6 common house',role='common',cap='event')
LABELS=tuple(p for p in og.LABEL_PATTERNS if 'drum' not in p.lower())+('housing',)
rep=[]
og.bake_objects(sc,[sA,sB],prefix='Common grid',
                rects=lambda f,cf: og.scene_label_rects(sc,cf,patterns=LABELS),
                shaft_floor=lambda f: 0.45,report=rep,fast=True,progress_every=200)
# dashed axes alpha: on with event A from the axes words, off with it; constant 0.36 while on
for j in range(3):
    for i in range(-10,10):
        o=bpy.data.objects['Axis %d %d'%(j,i)]
        act=o.animation_data.action
        for fc in list(act.fcurves):
            if fc.data_path=='color': act.fcurves.remove(fc)
        col=list(o.color)
        for f,a in ((1,0.),(318,0.),(340,.36),(1348,.36),(1372,0.),(2346,0.)):
            o.color=(col[0],col[1],col[2],a); o.keyframe_insert('color',frame=f)
        for fc in act.fcurves:
            for k in fc.keyframe_points: k.interpolation='LINEAR'
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J13 DONE removed',len(old),'L',round(L,4),'rep',json.dumps(rep,default=str)[:600],'secs',round(time.time()-t0,1))
