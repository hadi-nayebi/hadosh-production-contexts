import sys,os,math
import numpy as np
P=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0,P+"/unit3-build")
from check_label_inframe import check_label_inframe
def look_at(pos,target):
    fwd=np.asarray(target,float)-pos; fwd/=np.linalg.norm(fwd)
    r=np.cross(fwd,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,fwd)
    m=np.zeros((3,4)); m[:,0],m[:,1],m[:,2],m[:,3]=r,u,-fwd,pos; return m
F=1
campos=np.array([0,-4.0,2.31])  # 30 deg elevation looking at origin
cam=look_at(campos,[0,0,0])
def run(name,cardm):
    mw=np.stack([cam,cardm])[None]
    dump={"keys":["Camera","Card"],"types":{"Camera":"CAMERA","Card":"MESH"},"camera_key_exact":"Camera",
      "frames":[1,1],"n_frames":1,"res":[1280,720],"mw":mw,"pres":np.ones((1,2),np.uint8),
      "channels":["camera|lens","camera|sensor_width"],"ch":np.array([[35.,36.]])}
    t={"margin_px":8,"max_face_angle_deg":5,"max_roll_deg":10,"location_tol_u":0.002,"label_count":1,
       "labels":[{"object":"Card","half_extents":[0.1,0.04],"face_camera":True}]}
    ok,pr,st=check_label_inframe(t,dump); print(f"{name:55s} ok={ok} face={st.get('Card',{}).get('max_face_angle_deg')} roll={st.get('Card',{}).get('max_roll_deg')} margin={st.get('Card',{}).get('worst_margin_px')}")
def card(pos,z,y):
    z=z/np.linalg.norm(z); y=y-z*np.dot(y,z); y/=np.linalg.norm(y); x=np.cross(y,z)
    m=np.zeros((3,4)); m[:,0],m[:,1],m[:,2],m[:,3]=x,y,z,pos; return m
# a point near the right edge (~64 px in) and near top edge, on the view
R,U,Bk=cam[:,0],cam[:,1],-cam[:,2]
d=4.62; fpx=35/36*1280
for label,(px,py) in {"centre":(640,360),"right edge -64px":(1216,360),"top edge -40px":(640,40),"top-right":(1216,40)}.items():
    dx=(px-640)/fpx*d; dy=(360-py)/fpx*d
    pos=campos+Bk*d+R*dx+U*dy
    run(f"viewplane (copy cam rot) @ {label}",card(pos,cam[:,2],U))
    to=campos-pos; run(f"viewpoint perfect (Damped, up=cam up ortho) @ {label}",card(pos,to,U))
    h=to.copy(); h[2]=0; run(f"axial Locked Track Z-up @ {label}",card(pos,h,np.array([0,0,1.])))
