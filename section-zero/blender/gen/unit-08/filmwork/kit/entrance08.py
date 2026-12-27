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
def inherit_label(n,delay):
 row=inbound['labels'][n]
 d=bpy.data.curves.new('B079 | '+n,'FONT')
 d.body=row['text'];d.font=font;d.align_x=d.align_y='CENTER';d.resolution_u=8
 d.materials.append(profiles['Shared shaft'].materials[0])
 local=Matrix(inbound['camera']['world']).inverted()@Matrix(row['world'])
 o=obj('Inherit | '+n,d,'07 • Names',cam)
 o.matrix_basis=Matrix.Scale(1./R,4)@local
 o.color=row['color'];o['inherited_id']=n
 opacity(o,[(0,1.),(delay,1.),(delay+.45,0.)]);vis(o,[(0,delay+.46)])

