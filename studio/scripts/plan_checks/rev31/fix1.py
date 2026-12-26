import sys; sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import numpy as np
from c1_c2 import az, END, FAR, fcl, yaw, camy
from common import xpx, halfh, tsh
FPS=30
print('title-safe x', 0.9*960, 'half', halfh(24), tsh(24))
for t in [11.75, 11.85, 12.0, 12.3, 12.75, 12.87, 12.9]:
    g,_=az(END,t); f,_=az(FAR,t); F=fcl(t)
    print(f't={t:5.2f} yaw={yaw(t):4.2f} f={F:4.1f} end {xpx(g,F):5.0f} px  far {xpx(f,F):5.0f} px gap {xpx(f,F)-xpx(g,F):5.0f}')
fmin=min(xpx(az(FAR,k/FPS)[0],fcl(k/FPS)) for k in range(int(11.73*FPS),int(12.9*FPS)+1))
print('min far px 11.73-12.9:', round(fmin))
# when end inside title-safe
ts=[k/FPS for k in range(int(11.6*FPS),int(13.1*FPS)) if xpx(az(END,k/FPS)[0],fcl(k/FPS))<864]
print('end inside title-safe from', ts[0], 'to', ts[-1])
ends=[xpx(az(END,k/FPS)[0],fcl(k/FPS)) for k in range(int(11.9*FPS),int(12.87*FPS)+1)]
print('end px 11.9-12.87', round(min(ends)), round(max(ends)))
# far out of frame
fo=[k/FPS for k in range(int(12.0*FPS),int(13.5*FPS)) if az(FAR,k/FPS)[0]>halfh(fcl(k/FPS))]
print('far out of frame from', fo[0])
for t0,t1,name in [(25.4,36.0,'K4 span'),(29.5,36.0,'line 10')]:
    ee=[xpx(az(END,k/FPS)[0],24) for k in range(int(t0*FPS),int(t1*FPS)+1)]
    ff=[xpx(az(FAR,k/FPS)[0],24) for k in range(int(t0*FPS),int(t1*FPS)+1)]
    ea=[az(END,k/FPS)[0] for k in range(int(t0*FPS),int(t1*FPS)+1)]
    print(name, 'end', round(min(ee)), round(max(ee)), 'deg', round(min(ea),1), round(max(ea),1), 'far', round(min(ff)), round(max(ff)), 'gap min', round(min(np.array(ff)-np.array(ee))))
