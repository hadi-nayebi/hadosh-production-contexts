import math, numpy as np, sys
sys.argv=['x']
exec(open('facing2.py').read().split('out = []')[0])
def screen_tilt(m, cam, W=1280, lens=35.0, sensor=36.0):
    f=lens/sensor*W; Rinv=np.linalg.inv(cam[:,:3])
    def pr(p):
        r=Rinv@(p-cam[:,3]); return np.array([f*r[0]/-r[2], f*r[1]/-r[2]])
    a=pr(m[:,3]-0.05*m[:,0]); b=pr(m[:,3]+0.05*m[:,0])
    d=b-a; return math.degrees(math.atan2(d[1],d[0]))
for elev in (30.0,60.0):
  cam=cam_matrix(elev,yaw_deg=20)
  for lens in (35.0,):
    row=[]
    for (px,py) in [(100,60),(1180,60),(1180,660),(640,360)]:
      pos=at_px(cam,px,py,1280,720,lens,36.0)
      row.append((px,py,{v:round(screen_tilt(card('point',pos,cam,v) if v!='screen' else card('screen',pos,cam),cam),1) for v in ('screen','builder','trackto','damped')}))
    print('elev',elev,row)
