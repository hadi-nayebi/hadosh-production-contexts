from space09 import *
import hubgrid
def inherited():
 g='02 • Inherited directions'
 ref=anchor('Language space | common origin',zero,g,hub)
 ref['stabilized_common_grid']=True
 bpy.context.view_layer.update()
 grid=hubgrid.occurrence(sc,ref,E['grid']['world_size'],dict(name='Language space',window=[-100,frame(86.7)],open=56,exit=43,level=.68,z_axis=True,reason='Continue R7 at the same true common origin'))
 fc=grid.animation_data.action.fcurves.find('["grid_alpha"]'); fc.keyframe_points.clear()
 ref.rotation_quaternion=Matrix(E['grid']['hub_world']).to_quaternion()
 for t,a in [(0,.68),(1.2,.68),(4.5,.39),(6.15,.36),(7.2,.27),(10.1,.32),(15.9,.31),(21.4,.23),(34.1,.33),(57,.33),(60,.22),(67,.22),(69,.25),(84,.25),(86.7,0)]:
  grid['grid_alpha']=float(a);grid.keyframe_insert(data_path='["grid_alpha"]',frame=frame(t))
 def recover(row,shape,par=hub):
  o=item(row['name'],shape,g,par,zero,row['rgba'])
  m=Matrix(row['world']);m.translation-=O;o.matrix_basis=m;return o
 for row in [E['distant_marker']]+E['glow']:recover(row,'Origin')
 for k,row in E['active'].items():
  p=loc(row['tip']);a=anchor('Tip | '+k,p,g)
  a['concept_id']=k
  # The tip owns the shape. Its tail remains pinned to the common origin.
  for role in ('shaft','head'):
   d=row['arrow'][role]
   o=item('Concept | '+k+' · '+role,'Shared '+role,g,a,zero,d['rgba'])
   m=Matrix(d['world']);m.translation-=V(row['tip']);o.matrix_basis=R0.transposed().to_4x4()@m
   gain(o,[(0,1),(1.5,1),(3.7,.56 if k=='boat' else .70),(6.1,.38 if k=='boat' else .52),(10,.62 if k=='boat' else .71),(13.9,.75),(15.35,1.80),(16.42,1.36),(19.1,1.44),(30,1.24),(34,.45),(55.85,.45),(59.62,.28),(72,.28),(76.33,1.42),(81.36,1.95),(84.45,2.32),(86.7,.84 if k=='boat' else 2.32),(89.97,1.14 if k=='boat' else 2.6)])
   exposed(o,[(0,1),(16.43,1),(19.14,.95),(32,.93),(34,.21),(56.85,.21),(59.22,.07),(73,.07),(75.8,.77),(80.14,.95),(82.6,1),(86.68,1),(91,1)])
 a=anchor('Arithmetic mean of 13',en,g)
 for role in ('shaft','head'):
  d=E['languages']['English'][role]
  o=item('English • mean · '+role,'Shared '+role,g,a,zero,d['rgba'])
  m=Matrix(d['world']);m.translation-=V(E['english_mean']);o.matrix_basis=R0.transposed().to_4x4()@m
  gain(o,[(0,1),(3.8,.91),(5.7,.96),(7.64,.53),(11.14,.86),(16.2,1),(21.2,1.17),(30,1.17),(36,1.42),(56.7,1.42),(61,1.13),(83.9,1.13),(86.8,.87),(90,.55)])
  for t,s in [(0,1),(4,1),(10,1.55),(16,1.55),(22,2.0),(31,2.0),(36,2.36),(57.4,2.36),(61,1.85),(84.2,1.85),(87,1),(90,.56)]:
   if t==0:orig=o.scale.copy();op=o.location.copy()
   # Keep the inherited head seated as it changes size. The origin and
   # the tip stay fixed and the original overlap scales with the head.
   length=orig.z*s if role=='head' else orig.z+(en.length-orig.z)*(1-s)
   o.scale=(orig.x*s,orig.y*s,length);o.keyframe_insert(data_path='scale',frame=frame(t))
   if role=='head':key(o,'location',t,op*s)
 label('English','English',a,(143,6),43,fade(-2,-1,16.59,17.57),E['label']['Text']['rgba'],g)
 r=E['labels']['common origin']
 label('common origin','common origin',hub,(191,-78),34,fade(-2,-1,1.95,3.26),r['Text']['rgba'],g)
 # R7 uses optical centering from the evaluated font bounding box. The
 # uncentered nominal offsets miss the inherited text by 3 to 4 pixels.
 for name in ('English','common origin'):
  ref=E['labels'][name]
  for kind in ('Text','Shade'):
   w=Matrix(ref[kind]['world'])
   bpy.data.objects[kind+' | '+name].location=R0.transposed()@(w.translation-V(ref['anchor']))/w.to_scale().x
   if name=='English':
    tag=bpy.data.objects[kind+' | '+name]
    start=tag.location.copy()
    step=V(((37-143)/43,(-79-6)/43,0))
    keys(tag,'location',[(3.92,start),(4.89,start+V((-.36,-1.58,0))),(5.92,start+step)])
