"""Timed geometry in the map and at the shared origin. All marks remain native Blender objects."""
def filament(n,points,c,r,coll='03 • Coordinate guide',cyclic=False):
 data=bpy.data.curves.new(n,'CURVE');data.dimensions='3D';data.resolution_u=2
 data.bevel_depth=r;data.bevel_resolution=1
 sp=data.splines.new('POLY');sp.points.add(len(points)-1)
 for a,p in zip(sp.points,points):a.co=(*p,1)
 sp.use_cyclic_u=cyclic
 data.materials.append(ob('Mean • shaft').active_material)
 o=add(bpy.data.objects.new(n,data),coll)
 solid(o,(*c[:3],1));return o

def outline(n,p,c,r,a,b,duration=.6):
 ring=filament(n,[(cos(j*pi/36),sin(j*pi/36),0)for j in range(72)],c,.044,cyclic=True)
 ring.parent=p;ring.rotation_mode='QUATERNION';ring.rotation_quaternion=Q
 size(ring,[(a,r*.28),(a+duration*.80,r*1.06),(a+duration,r),(b-.4,r),(b,r*.42)])
 fade(ring,[(a,0),(a+.18,.88),(a+duration,.54),(b-.41,.43),(b,0)])
 return ring

def aura(n,source,col,rad,a,b,level):
 for j,amp in enumerate([.06,.095,.17,.285]):
  q=rad*(1-.19*j)
  dot(n+' '+str(j),source,col,[(a,q*.45),(a+.45,q),(b-.31,q),(b,q*.64)],[(a,0),(a+.32,amp*level),(b-.35,amp*level*.77),(b,0)])
def flash(n,source,col,r,a,span=1):
 dot(n,source,col,[(a-.22,r*.1),(a,r),(a+.35*span,r*.65),(a+span,r*.54)],[(a-.22,0),(a,.96),(a+.5*span,.41),(a+span,0)])
 aura(n+' shine',source,col,3.8*r,a-.34,a+span,1.)
