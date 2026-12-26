"""Register the workshop exposures, lift the arrows and separate the two origins."""
from fleet import *
C=B.spec(str(S),'camera')
A=spec['opening'];P=C['approach']
K=1280*35/36
R0,R1,R2,R3,R4=P['radii'];E0,E1=A['reference_elevation']
T0,T1=spec['handoff'][:2]
START,HINT,FINISH=A['reveal']
D=spec['distance']
def ease(f,a,b):
 t=min(1.,max(0.,(f-a)/(b-a)))
 return t*t*t*(10+t*(-15+6*t))
def mix(a,b,t):return a+(b-a)*t
def tail_at(f):
 # Logarithmic depth keeps the first millimetres of travel gradual.
 return .032*math.expm1(math.log1p(D/.032)*ease(f,T0,T1))
def flat(k):
 uv=A['flat_tips']
 x,y=uv[k];u,v=uv['tray'];p=(v-y)*A['plate_scale']/K
 Y=p*R0/(sin(radians(E0))-p*cos(radians(E0)))
 X=(x-u)*A['plate_scale']/K*(R0+Y*cos(radians(E0)))
 return V((X,Y,0))
def raised(k):
 # Solve the workshop Y cross-section at the recorded pin's depth.
 uv=A['raised_pins'];x,y=uv[k];u,v=uv['tray']
 Y=A['reference_depth'][k]*R1*.775/6.28
 h=(v-y)*A['plate_scale']/K
 s,c=sin(radians(E1)),cos(radians(E1))
 Z=(h*(R1+Y*c)-Y*s)/(c+h*s)
 X=(x-u)*A['plate_scale']/K*(R1+Y*c-Z*s)
 return V((X,Y,Z))
def axes(n):
 x=V((0,0,1)).cross(n).normalized();return x,n.cross(x)
def first_pose(f):
 q=ease(f,247,346);twist=ease(f,*A['align'])
 n=orbit(-45*twist,mix(E0,E1,q)+(35.26438968-E1)*twist,1.)
 if f>=A['align'][1]:n=d4.copy()
 r=mix(R0,R1,q)+(R2-R1)*ease(f,769,956)+(R3-R2)*ease(f,957,START)
 return n,r,0.
W=orbit(*C['orbit'][0][1:3],1.)
last_rad,last_h=C['orbit'][0][3:]
total=math.acos(d4.dot(W));lateral=(W-d4*W.dot(d4)).normalized()
def width(theta,r,h):
 co=math.cos(theta)
 return K*r*D*math.sin(theta)/((r-h*co)*(r+(D-h)*co))
def shot(f):
 if f<=START:return first_pose(f)
 # The first move separates the origin from the center by a short measured distance.
 # The second continues that travel and releases the full scale on "farther away".
 t=max(0.,min(1.,(f-HINT)/(FINISH-HINT)))
 slow=smooth((f-START)/(HINT-START));fast=t*t*(3-2*t)
 dolly=fast**1.42
 blend=.0125*slow+.9875*dolly
 r=mix(R3,R4,slow)+(last_rad-R4)*dolly
 h=last_h*blend
 goal=P['peek_pixels']*slow+(width(total,last_rad,last_h)-P['peek_pixels'])*fast
 lo=0.;hi=total
 for _ in range(28):
  a=(lo+hi)/2
  if width(a,r,h)<goal:lo=a
  else:hi=a
 return d4*math.cos(a)+lateral*math.sin(a),r,h
def take(cam):
 first=[]
 for f in range(1,32,5):
  sc.frame_set(f);m=cam.matrix_world.copy();n=m.col[2].xyz
  first.append((f,m.translation.copy(),m.translation-n*(m.translation-O).dot(n)))
 points=first
 for f in sorted(set(range(106,FINISH,3))|{106,246,247,346,585,769,941,950,1085,HINT,1350}):
  n,r,h=shot(f);t=O-d4*h;points.append((f,t+n*r,t))
 for f,a,e,r,h in C['orbit']:
  t=O-d4*h;points.append((f,t+orbit(a,e,r),t))
 aim=camera(cam,points)
 for o in (cam,aim):
  for i in range(3):
   for key in curve(o,'location',i).keyframe_points:
    if 1085<=key.co.x<1351 or key.co.x==spec['handoff'][2]:key.interpolation='LINEAR'
 return aim
def positions(k,tip):
 a=flat(k if k!='cutter' else 'houseboat')
 b=raised(k);z=b.z;b.z=0
 start=118+names.index(k)*2
 seq=[]
 # Twelve arrows first. The cutter separates from the houseboat at the speed lift.
 for f in range(start,531,3):
  q=ease(f,240,344)
  v=a.lerp(b,q)
  v.z=z*ease(f,*(A['rise'] if z>=0 else A['drop']))
  v*=.128+.872*ease(f,start,start+64)
  seq.append((f,O+v))
 v=raised(k)
 seq.extend([(531,O+v),(769,O+v)])
 # Only after the grid is fully gone, preserve the silhouette of the second picture through the change of basis.
 # Positions are true XYZ points before and after the handover. The grid stays level.
 for f in range(772,941,3):
  t=ease(f,*A['align'])
  n,r,_=shot(f);x,y=axes(n)
  p=A['raised_pins'];u,v=p[k];cx,cy=p['tray']
  depth=mix(raised(k).dot(orbit(0,E1,1)),(tip-O).dot(d4),t)
  mag=mix(A['plate_scale'],spec['photograph_layout']['magnification'],ease(f,769,941))
  pt=O+n*depth+((u-cx)*x+(cy-v)*y)*((r-depth)*mag/K)
  seq.append((f,pt))
 seq.extend([(941,tip),(end,tip)])
 return seq
def print_mount(cam,num,group):
 # Capture the actual six film-strip elements at full size. The transform is one
 # camera-space group. Both prints sit behind the arrows and retain their perforations.
 root=empty('Photographic plate '+num);root.parent=cam;root.matrix_parent_inverse.identity()
 first=num=='01'
 if first:
  a,b=A['first_growth'];height=(A['flat_tips']['tray'][1]-225)*A['plate_scale']
  fade=[(1,0),(a,0),(a+16,1),(A['first_release'][0],1),(A['first_release'][1],0)]
  win=[(a+1,A['first_release'][1]-1)]
  # Once the ink is covered the paper recedes a little under the fixed tips.
  scale=[(f,.014+.986*smooth((f-a)/(b-a))) for f in range(a,b+1)]
  scale.extend((f,1.-.105*ease(f,205,237)) for f in range(205,238))
  vec(root,'scale',[(f,(q,q,1)) for f,q in scale],'LINEAR')
 else:
  height=0.;a,b,c,d=A['second_flash'];fade=[(a,0),(b,A['second_opacity']),(c,A['second_opacity']),(d,0)];win=[(a+1,d-1)]
 for o,mat in group:
  o.animation_data_clear();o.constraints.clear();o.parent=root;o.matrix_parent_inverse.identity()
  o.delta_location=(0,0,0);o.delta_scale=(1,1,1);o.rotation_mode='QUATERNION'
  mat.translation=V((0.,-mat.translation.z*height/K,mat.translation.z))
  o.matrix_basis=mat
  alpha(o,fade);visible(o,win)
def light_axes():
 # These are the only guides in the computer shot. The third axis grows from zero.
 for i,(word,a,b) in enumerate([('size',592,632),('history',635,669),('speed',670,708)]):
  for sign,suf in [(1,'+'),(-1,'−')]:
   tag=word+' '+suf;axis=ob('Map axis | '+tag);pt=ob('Map axis end | '+tag)
   first,last=A['speed_growth'] if i==2 else (209,255)
   level=.78 if i==2 else .51
   alpha(axis,[(first,0),(last,level),(526,level),(553,.05),(569,.05),(592,level),(a,level),((a+b)//2,1),(b,level),(710,level),(763,0)])
   visible(axis,[(first+1,762)])
   keys(axis,'hide_viewport',0,[(0,1),(first+1,0),(763,1)],'CONSTANT')
   if i==2:
    keys(pt,'location',2,[(first,sign*.00001),(last,sign*.049)])
   colors=[(.40,.88,.86),(.40,.88,.86),(1,.62,.15)][i]
   for j,tint in enumerate(colors):
    keys(axis,'color',j,[(a,tint),((a+b)//2,1.28*tint),(b,tint)])
def head_scale(k,tip,seq,beam,legacy):
 # As the shafts point away from the eye their heads foreshorten. Choose the
 # physical cone length from the projected neck, keeping its attachment exact.
 out=[]
 for f in range(945,1351,3):
  n,r,h=shot(f);cam=O+n*r-d4*h
  tail=O-d4*tail_at(f)
  p=tip-cam;q=tail-cam
  zp=-n.dot(p);zq=-n.dot(q)
  du=K*(p/zp-q/zq).length
  dx=min(du*.27,16.)
  fraction=dx*zp/max(.00001,(zq*(du-dx)+zp*dx))
  neck=mix(zp,zq,fraction)
  taper=ease(f,1202,1348)
  radius=mix(min(.0043,6.96*neck/K),.00102*3.65,taper)
  length=mix(min(.123,(tip-tail).length*fraction),.0102,taper)
  out.append((f,radius,length))
 # Guard the first close cone from inverting while drawing it outward.
 start=118+names.index(k)*2
 return [(start,.00023,.00054),(start+54,.00116,.0032),(941,.00104,.00284)]+out+[v for v in legacy if v[0]>=1350]
def tail_keys():
 return [(1,0),(T0,0)]+[(f,tail_at(f)/D) for f in range(T0+1,T1,3)]+[(T1,1),(3135,1),(3169,0)]
def hearth():
 return [(129,.0011),(241,.0011),(784,.00118),(947,.0011)]+[(f, (r+(tail_at(f)-h)*n.dot(d4))*mix(7.5,8.3,ease(f,HINT,1350))/K) for f in range(951,1350,3) for n,r,h in [shot(f)]]+[(1350,.012),(1620,.012),(1740,.002),(2030,.002),(2190,.012),(2972,.009),(3190,.003)]
