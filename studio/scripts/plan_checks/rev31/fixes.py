import sys; sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import numpy as np
from common import *
import c10
rows, deck, T = c10.final_rows()
t = rows[:,0]; D = rows[:,1]
def at(tt):
    i = np.argmin(abs(t-tt)); Dv = D[i]; u = min((tt-82.0)/T,1.0)
    f = c10.focal_at(u, tt); z = c10.cam_at(Dv)[2]
    return Dv, z, f
print('== fix 2: C10 frame widths ==')
for tt in [86.0, 86.4, 87.0, 87.6, 88.0, 88.1, 89.0, 90.0, 90.5, 91.0]:
    Dv, z, f = at(tt)
    print(f' t={tt}: D={Dv:8.2f} m z={z:7.1f} m f={f:5.1f} frame width {Dv*36/f:8.2f} m x {Dv*20.25/f:7.2f} m')
print('== fix 3: thread offset ==')
Dtop = (602.4-c10.ZT)*np.sqrt(2)
print(f' camera distance to title at deck film height 602.4 m: {Dtop:.1f} m; 100 m offset = {np.degrees(np.arctan(100/Dtop)):.2f} deg, {100/Dtop*100:.1f}% of distance')
k = 100/Dtop
print(f' offset at outer face (D 1.27): {k*1.27:.3f} m; inner face (0.85): {k*0.85:.3f} m')
# thread seen at 1:25.6 (camera at 1,400 m)
for tt in [85.63, 86.4, 88.0, 90.0]:
    Dv, z, f = at(tt)
    # nearest visible thread point inside frame: angle of thread point s in front
    hw = halfh(f)
    ss = np.linspace(0, min(Dtop, Dv*0.999), 20000)
    ang = np.degrees(np.arctan2(k*ss, Dv-ss))
    vis = ss[ang <= hw]
    print(f' t={tt}: D={Dv:.1f} f={f:.1f}: thread spans 0 to {min(ang.max(), hw):.1f} deg left of centre (half-width {hw:.1f}); top end in frame: {ang.max() <= hw}')
print('== fix 5: contrast ==')
def lin(c):
    c = c/255; return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def L(h):
    r, g, b = [int(h[i:i+2], 16) for i in (1, 3, 5)]
    rl, gl, bl = lin(np.array([r, g, b], float)); return 0.2126*rl+0.7152*gl+0.0722*bl
def cr(a, b):
    la, lb = L(a), L(b); hi, lo = max(la, lb), min(la, lb); return (hi+0.05)/(lo+0.05)
for a, b in [('#3A2E26', '#E8A94A'), ('#3A2E26', '#FFF4E0'), ('#F3E6C8', '#E8A94A'), ('#F3E6C8', '#FFF4E0'),
             ('#E8A94A', '#FFFFFF'), ('#E8A94A', '#F2F0EA'), ('#3A2E26', '#FFFFFF'), ('#3A2E26', '#F2F0EA')]:
    print(f' {a} on {b}: {cr(a, b):.2f}:1  (L {L(a):.3f} / {L(b):.3f})')
for h in ['#8A5A14', '#86561A', '#7E5214', '#9A6418', '#94601A']:
    print(f' darker honey {h}: on white {cr(h, "#FFFFFF"):.2f}, on #F2F0EA {cr(h, "#F2F0EA"):.2f}')
print('== fix 6: K5 ==')
tt = 41.8
pitch = ease(tt, 39.9, 42.6, 14, 0); f = log_ease(tt, 37.5, 42.8, 24, 50)
print(f' pitch {pitch:.2f} deg, focal {f:.1f} mm, frame top {pitch+halfv(f):.2f} deg up')
cam = np.array([1766.0, 200.0, 70.0])
# base band: base at 600 m from x 1850 west to -3000 along centre column
for x in [None]:
    pass
top = pitch+halfv(f)
r_top = 530/np.tan(np.radians(top)); print(f' base enters frame top at {r_top:.0f} m out (horizontal)')
xw = cam[0]-(-3000.0); ew = np.degrees(np.arctan(530/xw))
_, ypxw, _ = project(cam, pitch, 0, f, [-3000.0, 200.0, 600.0])
print(f' west edge {xw:.0f} m out, {ew:.2f} deg up, {ypxw:.0f} px above centre (frame top 540)')
def bead_px(dist_h, hgt):
    P = [cam[0]-dist_h, cam[1], hgt]
    r = np.linalg.norm(np.array(P)-cam); d = 1.15*hgt/48.9
    x, y, F = project(cam, pitch, 0, f, P)
    return d*1080*f/(20.25*F), y
h400 = 70+400*np.tan(np.radians(top))
print(f' shaft 400 m: visible below {h400:.0f} m')
for (dh, hg, nm) in [(400, h400, 'enter at top'), (400, 300, 'mid-height'), (400, 25, 'landing'), (2100, 600, 'base 2.1 km'), (2100, 300, 'mid 2.1 km'), (2100, 25, 'landing 2.1 km'), (1000, 25, 'landing 1 km'), (2000, 25, 'landing 2 km')]:
    px, y = bead_px(dh, hg); print(f'  {nm}: bead {px:.1f} px at y {y:.0f} px')
print('== K10 DOF ==')
for N in (2.8, 5.6, 8, 11):
    for c in (0.03, 36/1920):
        u = 480.0; fl = 135.0
        H = fl*fl/(N*c)
        near = u*(H-fl)/(H+u-2*fl); far = u*(H-fl)/(H-u)
        print(f' f/{N} CoC {c:.4f}: DOF {far-near:.2f} mm', end=';')
    print()
for N in (8, 11):
    for dz in (10, 15, 20):
        b = fl*fl*dz/(N*(u-fl)*(u+dz))  # blur diameter on sensor (mm), thin lens approx
        print(f' f/{N}: a point {dz} mm behind focus blurs {b:.3f} mm = {b/(36/1920):.1f} px')
print(' title depth at 45 deg: ', 7*np.sin(np.radians(45)))
