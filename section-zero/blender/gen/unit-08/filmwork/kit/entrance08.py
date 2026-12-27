"""The exact still from B079, carried as editable geometry, rays and type."""
from view08 import *
inbound=B.spec(str(S),'B079')['next_entrance']
assert inbound['camera']==E['camera'] and inbound['origin']==E['origin']
assert len(inbound['active'])==13 and len(inbound['labels'])==11 and len(inbound['seeds'])==28
def handoff(g):
 for row in inbound['glow']:
  a=row['color'];z=dot(row['name'],g,root,zero,a,row['scale'][0]/R)
  opacity(z,[(0,a[3]),(1.39,a[3]),(2.80,0)]);vis(z,[(0,2.81)])
 for k,row in enumerate(inbound['seeds']):
  c=row['color'];q=stick(row['name'],g,root,zero,(V(row['tip'])-O)/R,c,row['radius']/R)
  t=1.05+.017*k
  opacity(q,[(0,c[3]),(t,c[3]),(t+.62,.78),(4.37,.52),(7.26,0)])
  vis(q,[(0,7.28)])
# The inherited names keep their incoming transforms for the join, then
# move into the clear area just beyond the growing crown. Locations are
# measured in camera pixels at the original 1280 x 720 framing.
tracks={
 'boat':(300,300,6.42),'house':(324,492,5.86),'wood':(962,430,3.56),
 'brick':(408,568,2.43),'size':(568,72,4.56),'stone':(682,67,2.14),
 'patrol':(800,631,3.18),'sport':(912,173,5.28),'transport':(975,515,4.13),
 'speed':(804,99,3.06),'age':(956,250,2.62)}
def inherit_label(n,delay=None):
 row=inbound['labels'][n]
 d=bpy.data.curves.new('B079 | '+n,'FONT')
 d.body=row['text'];d.font=font;d.align_x=d.align_y='CENTER';d.resolution_u=8
 d.materials.append(profiles['Shared shaft'].materials[0])
 local=Matrix(inbound['camera']['world']).inverted()@Matrix(row['world'])
 o=obj('Inherit | '+n,d,'07 • Names',cam)
 o.matrix_basis=Matrix.Scale(1./R,4)@local
 o.color=row['color'];o['inherited_id']=n
 x,y,delay=tracks[n]
 a,b,c,d=row['bbox'];px,py=(a+c)*.5,(b+d)*.5
 old=o.location.copy();zs=o.scale.copy();f0=inbound['camera']['lens']
 xy=V((x-px,py-y,0))*(-old.z*36/(1280*f0))
 fc=cam.data.animation_data.action.fcurves.find('lens')
 for f in [1,5]+list(range(8,frame(delay+.7)+4,3)):
  ratio=f0/fc.evaluate(f);t=(f-1)/30
  loc=old+xy*ramp(t,.33,2.16)
  o.location=(loc.x*ratio,loc.y*ratio,old.z);o.scale=zs*ratio
  for k in ('location','scale'):o.keyframe_insert(data_path=k,frame=f)
 opacity(o,[(0,1.),(film(delay),1.),(film(delay+.66),0.)])
 vis(o,[(0,film(delay+.70))])
def populate(rays):
 # All newcomers have an actual tip in the first three waves. As the
 # camera moves, a word follows the optical size and position of its tip.
 for word,n,offset,t in [('water','water',(-120,61),.43),('glass','glass',(136,-6),.77)]:
  title('First '+word,word,bpy.data.objects['Tip | '+n],zero,
        *map(film,(t,t+.57,4.07+t*1.3,4.77+t*1.3)),offset,'07 • Names',lit(tones[n],.37),38)
 from math import cos,sin,radians
 sequence=[
  ('sky', 83,(7,39),2.86,6.51),('music',232,(-49,-27),3.20,6.05),
  ('king',18,(71,14),3.57,7.14),('story',293,(32,-43),4.05,7.55),
  ('man',135,(-71,15),5.60,8.40),('city',198,(-77,-18),6.61,8.77),
  ('river',344,(73,-24),5.46,8.40)]
 pool=[r for i,r in enumerate(rays) if i%12<3]
 for word,ang,offset,start,end in sequence:
  target=V((cos(radians(ang)),sin(radians(ang)),.19)).normalized()
  v,c,_=min(pool,key=lambda row:(A.transposed()@row[0]-target).length)
  hue=lit(color(spec['palette'][c]),.29)
  tag=title('First '+word,word,root,v,*map(film,(start,start+.64,end,end+.71)),offset,'07 • Names',hue,37)
  tag['registered_ray']=list(v)


