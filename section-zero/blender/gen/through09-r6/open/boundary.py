"""Limit primary rays to the regions that need invalidating in the Cycles cache."""
import bpy,math
from mathutils import Vector
def blind(scene):
 m=bpy.data.meshes.new('Render regions')
 o=bpy.data.objects.new('Render mask',m)
 scene.collection.objects.link(o)
 for k in ('visible_shadow','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter'):setattr(o,k,False)
 mat=bpy.data.materials.new('Zero radiance')
 mat.use_nodes=True
 tree=mat.node_tree
 tree.nodes.clear()
 t=tree.nodes.new("ShaderNodeEmission")
 t.inputs[1].default_value=0
 tree.links.new(t.outputs[0],tree.nodes.new("ShaderNodeOutputMaterial").inputs['Surface'])
 m.materials.append(mat)
 return o
def restrict(scene,pts,w,h,o):
 cam=scene.camera
 # Camera only. No effect on shadows, bounced rays or material emission.
 depth=max(cam.data.clip_start*1.15,3.10)
 bounds=cam.data.view_frame(scene=scene)
 x0=min(p.x/-p.z for p in bounds)*depth;x1=max(p.x/-p.z for p in bounds)*depth
 y0=min(p.y/-p.z for p in bounds)*depth;y1=max(p.y/-p.z for p in bounds)*depth
 def px(x,y):return (x0+(x1-x0)*x/w,y1+(y0-y1)*y/h,-depth)
 vv=[];ff=[]
 rects=[(x-r,y-r,x+r,y+r) for x,y,r in pts]
 def quad(a,b,c,d):
  if c-a<.00001 or d-b<.00001:return
  j=len(vv);ff.append((j,j+1,j+2,j+3));vv.extend([px(a,b),px(a,d),px(c,d),px(c,b)])
 ys=sorted(set([-h,2*h]+[x[j] for x in rects for j in (1,3)]))
 for b,d in zip(ys,ys[1:]):
  a=-w
  for l,u,r,v in sorted(rects):
   if v<=b or d<=u:continue
   quad(a,b,l,d);a=max(a,r)
  quad(a,b,w*2,d)
 o.data.clear_geometry()
 o.data.from_pydata(vv,[],ff)
 o.data.update()
 o.matrix_world=cam.matrix_world.normalized()
