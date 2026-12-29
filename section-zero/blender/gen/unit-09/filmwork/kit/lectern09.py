"""Dimensioned, camera-side teaching objects in the same live perspective view."""
from space09 import *
chalk=(.9,1,.96,1)
teal=(.18,.77,.81,1)
paper=(.92,.835,.645,1)
navy=(.009,.042,.064,1)
ocean=(.008,.054,.079,1)
def sheet(n,g,x,y,dist=6):
 view=obj(n+' • optical mount',None,g,cam,(0,0,-dist));view.scale=(dist/F,)*3
 h=obj(n,None,g,view,(x-640,360-y,0))
 return h
def contour(x,y,w,h,r,z=0):
 r=min(w/2,h/2,r);points=[]
 for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for j in range(10):
   a=(i+j/9.)*math.pi/2
   points.append((x+u*(w/2-r)+r*cos(a),y+v*(h/2-r)+r*sin(a),z))
 return points
def plate(n,g,par,p,w,h,r,c,env,stroke=None,outline=None):
 ps=contour(p[0],p[1],w,h,r,p[2])
 if stroke:
  o=arc(n,g,par,ps+[ps[0]],c,stroke,*(outline or (None,None)))
 else:
  m=bpy.data.meshes.new(n);m.from_pydata(ps,[],[list(range(len(ps)))]);m.update()
  m.materials.append(ink);o=obj(n,m,g,par);o.color=c
 return exposed(o,env)
def caption(n,g,par,txt,position,px,c,env):
 d=bpy.data.curves.new(n,'FONT');d.body=txt;d.font=font;d.size=px;d.align_x=d.align_y='CENTER';d.resolution_u=10;d.materials.append(ink)
 o=obj(n,d,g,par,position);o.color=c
 return exposed(o,env)
def stroke(n,g,par,pts,c,w,env,draw=None):
 return exposed(arc(n,g,par,pts,c,w,*(draw or (None,None))),env)
def mark(n,g,par,p,r,c,env):return exposed(dot(n,g,par,p,c,r),env)
def orient(h,poses):
 quatkeys(h,[(t,(rot('Y',a)@rot('X',b)@rot('Z',c)).to_quaternion()) for t,a,b,c in poses])
