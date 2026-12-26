import bpy,json,sys
from mathutils import Vector
s=bpy.context.scene;O=bpy.data.objects
out={'file':bpy.data.filepath,'range':[s.frame_start,s.frame_end]}
t=O.get('B035 | Tether'); w=O.get('Word | speedboat'); p=O.get('Map pin | speedboat')
def keys(ob):
    ad=ob.animation_data;r={}
    if ad and ad.action:
        for c in ad.action.fcurves:
            fr=[kp.co[0] for kp in c.keyframe_points]; r[f"{c.data_path}[{c.array_index}]"]=[len(fr),min(fr),max(fr)]
    return r
out['tether_parent']=t.parent.name if t.parent else None
out['tether_keys']=keys(t); out['word_keys']=keys(w); out['pin_keys']=keys(p)
samp={}
for f in [2560,2589,2600,2700,3000,3500,3700,3760,3800,3900,4000,s.frame_end]:
    if f>s.frame_end: continue
    s.frame_set(f)
    cl=[c for c in t.children][0]
    samp[f]={'tether_w':list(t.matrix_world.translation),'tether_sx':t.scale.x,'word_w':list(w.matrix_world.translation),'word_rot':list(w.matrix_world.to_euler()),'word_sc':list(w.matrix_world.to_scale()),'pin_w':list(p.matrix_world.translation),
             'tether_end_w':list(t.matrix_world@Vector((1,0,0))) }
    # anchor in word local
    samp[f]['fix_in_word']=list(w.matrix_world.inverted()@t.matrix_world.translation) if w.matrix_world.determinant()!=0 else None
out['samp']=samp
# threads
out['threads']={o.name:[o.visible_shadow,list(o.matrix_world.translation)] for o in O if 'thread' in o.name.lower() or 'Copper' in o.name or 'Filament' in o.name}
# heads
hs={}
s.frame_set(s.frame_end)
for o in O:
    if o.type=='MESH' and (o.name.startswith('Arrowhead') or o.name.startswith('Cone') or 'head' in o.name.lower()) and not o.name.startswith('Clear'):
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        hs[o.name]={'par':o.parent.name if o.parent else None,'zmin':min(v.z for v in bb),'zmax':max(v.z for v in bb),'cen':list(sum(bb,Vector())/8),'dims':list(o.dimensions),'wsc':list(o.matrix_world.to_scale()),'vis':o.matrix_world.to_scale().length>1e-3}
out['heads']=hs
g=O.get('Grid • size and history'); out['grid']=list(g.matrix_world.translation) if g else None
out['grid_children']=len(g.children_recursive) if g else 0
json.dump(out,open(sys.argv[-1],'w'),indent=0);print('DONE')
