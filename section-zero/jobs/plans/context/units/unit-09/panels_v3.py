#!/usr/bin/env python3
"""Unit 9 v3 panels (row 11642 UPDF-FIX-U09-KEEPOUT remainder): real 3D geometry rendered by code
to Hadi 2026-12-13 03:47 rules. Lit shaded tubes + cone heads (perspective projection,
depth-sorted, light-shaded across tube width), no 2D fans / flat planes / shaded areas;
local-space arrows bend near the local origin by a seeded equation
(direction rotates by a*exp(-r/lambda)); 13 arrowheads per local space; language directions
are thick lit tube arrows from one shared origin, sentence pairs are bead strings / threads
between tips. Engine adapted from unit-08/panels_v2.py (row 21835). Balloons = exact locked
text from desc_v1.json, code-placed in clear space (Unit 1 lettering), <=2/panel.
Run via tools/render_slot.sh only."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01')); import lettering as Lt
O = os.path.join(H, 'panels_v3'); os.makedirs(O, exist_ok=True)
W, HH = 2048, 1152
PAL = [(255,170,60),(80,210,255),(255,110,160),(150,255,150),(190,140,255),(255,230,120),(120,255,220),(255,140,90),(140,180,255),(240,255,160),(255,160,220),(160,255,200),(255,200,140)]
def rot(p, ax, ay):
    x,y,z = p; c,s = math.cos(ax),math.sin(ax); y,z = y*c-z*s, y*s+z*c
    c,s = math.cos(ay),math.sin(ay); x,z = x*c+z*s, -x*s+z*c; return (x,y,z)
class Cam:
    def __init__(s, cx=1024, cy=576, f=1500, ax=0.35, ay=-0.5, dist=7.0):
        s.cx,s.cy,s.f,s.ax,s.ay,s.dist = cx,cy,f,ax,ay,dist
    def proj(s,p):
        x,y,z = rot(p,s.ax,s.ay); d = s.dist - z; k = s.f/max(d,0.5)
        return (s.cx + x*k, s.cy - y*k, z, k)
def shade(col, t):  # t 0..1 across tube: dark edge -> lit centre -> dark edge, plus fixed light bias
    m = 0.35 + 0.85*math.sin(math.pi*min(max(t,0),1))**0.7
    return tuple(min(255,int(c*m)) for c in col)
class Scene:
    def __init__(s, cam): s.cam=cam; s.items=[]  # (depth, fn)
    def tube(s, a, b, col, r=0.035, alpha=1.0):
        A,B = s.cam.proj(a), s.cam.proj(b); dep=(A[2]+B[2])/2
        def fn(d, A=A,B=B):
            dx,dy = B[0]-A[0], B[1]-A[1]; L=math.hypot(dx,dy) or 1; nx,ny=-dy/L,dx/L
            wa,wb = r*A[3], r*B[3]; steps=7
            for i in range(steps):
                t0,t1=i/steps,(i+1)/steps; o0,o1=(t0*2-1),(t1*2-1)
                c=shade(col,(t0+t1)/2)
                if alpha<1: c=tuple(int(v*alpha+14*(1-alpha)) for v in c)
                d.polygon([(A[0]+nx*o0*wa,A[1]+ny*o0*wa),(B[0]+nx*o0*wb,B[1]+ny*o0*wb),
                           (B[0]+nx*o1*wb,B[1]+ny*o1*wb),(A[0]+nx*o1*wa,A[1]+ny*o1*wa)], fill=c)
        s.items.append((dep,fn))
    def cone(s, tip, direc, col, r=0.09, ln=0.34, alpha=1.0):
        d=np.array(direc,float); d/=np.linalg.norm(d); base=np.array(tip,float)-d*ln
        u=np.cross(d,[0,1,0]);
        if np.linalg.norm(u)<0.1: u=np.cross(d,[1,0,0])
        u/=np.linalg.norm(u); v=np.cross(d,u); T=s.cam.proj(tuple(tip)); dep=T[2]
        pts=[]
        for i in range(10):
            a=i/10*2*math.pi; pts.append(base+(u*math.cos(a)+v*math.sin(a))*r)
        def fn(dr,T=T,pts=pts):
            P=[s.cam.proj(tuple(p)) for p in pts]
            for i in range(10):
                p,q=P[i],P[(i+1)%10]; lit=0.45+0.55*abs(math.sin(i/10*math.pi))
                c=tuple(min(255,int(cc*lit)) for cc in col)
                if alpha<1: c=tuple(int(x*alpha+14*(1-alpha)) for x in c)
                dr.polygon([(T[0],T[1]),(p[0],p[1]),(q[0],q[1])],fill=c)
        s.items.append((dep,fn))
    def arrow(s, a, direc, ln, col, r=0.035, head=0.34, alpha=1.0):
        d=np.array(direc,float); d/=np.linalg.norm(d); tip=np.array(a,float)+d*ln
        s.tube(tuple(a),tuple(tip-d*head*0.85),col,r,alpha); s.cone(tuple(tip),tuple(d),col,r*2.6,head,alpha)
        return tuple(tip)
    def curved_arrow(s, origin, direc, ln, col, seed, r=0.03, alpha=1.0):
        """Local-space arrow: bends near origin. Direction rotates about a seeded axis by
        theta(r)=bend*exp(-r/0.45) (seeded equation), straightening away from the origin."""
        rng=random.Random(seed); axis=np.array([rng.uniform(-1,1) for _ in range(3)]); axis/=np.linalg.norm(axis)
        bend=rng.uniform(0.5,0.95)*(1 if seed%2 else -1); d=np.array(direc,float); d/=np.linalg.norm(d)
        p=np.array(origin,float); pts=[tuple(p)]; n=14
        for i in range(n):
            rr=ln*i/n; th=bend*math.exp(-rr/0.45)*0.28
            dd=d*math.cos(th)+np.cross(axis,d)*math.sin(th); dd/=np.linalg.norm(dd)
            p=p+dd*(ln/n); pts.append(tuple(p))
        for i in range(n-2): s.tube(pts[i],pts[i+1],col,r,alpha)
        tip=np.array(pts[-1]); dd=tip-np.array(pts[-3]); dd/=np.linalg.norm(dd)
        s.cone(tuple(tip),tuple(dd),col,r*2.6,0.3,alpha); return tuple(tip)
    def dot(s,p,col,rad=0.035,alpha=1.0):
        P=s.cam.proj(p)
        def fn(d,P=P):
            r=max(2,rad*P[3]); c=tuple(int(x*alpha+14*(1-alpha)) for x in col)
            d.ellipse([P[0]-r,P[1]-r,P[0]+r,P[1]+r],fill=c)
            r2=r*0.45; d.ellipse([P[0]-r2,P[1]-r2,P[0]+r2,P[1]+r2],fill=tuple(min(255,int(x*1.4)) for x in c))
        s.items.append((P[2],fn))
    def line(s,a,b,col,w=2,alpha=1.0,dash=False):
        A,B=s.cam.proj(a),s.cam.proj(b)
        def fn(d,A=A,B=B):
            c=tuple(int(x*alpha+14*(1-alpha)) for x in col)
            if dash:
                for t in np.linspace(0,0.92,9):
                    d.line([A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,A[0]+(B[0]-A[0])*(t+0.045),A[1]+(B[1]-A[1])*(t+0.045)],fill=c,width=w)
            else: d.line([A[0],A[1],B[0],B[1]],fill=c,width=w)
        s.items.append(((A[2]+B[2])/2,fn))
    def render(s):
        img=Image.new('RGB',(W,HH),(8,11,26)); d=ImageDraw.Draw(img)
        for y in range(HH):  # void gradient (background only, no shaded picture areas)
            t=y/HH; d.line([(0,y),(W,y)],fill=(int(6+10*t),int(9+8*t),int(24+16*(1-t))))
        rng=random.Random(7)
        for _ in range(260):
            x,y=rng.uniform(0,W),rng.uniform(0,HH); b=rng.randint(40,130); d.ellipse([x,y,x+2,y+2],fill=(b,b,int(b*1.2)))
        for dep,fn in sorted(s.items,key=lambda e:e[0]): fn(d)
        return img
def fib_dirs(n, seed=0):
    out=[]; ga=math.pi*(3-math.sqrt(5))
    for i in range(n):
        y=1-(i/(n-1))*2; r=math.sqrt(max(0,1-y*y)); th=ga*i+seed
        out.append((math.cos(th)*r,y,math.sin(th)*r))
    return out
def sphere(s,c,R,n=420,stems=True,points=True,alpha=1.0,seed=0):
    for i,d in enumerate(fib_dirs(n,seed)):
        p=tuple(c[k]+d[k]*R for k in range(3)); col=PAL[i%len(PAL)]
        front = rot(d,s.cam.ax,s.cam.ay)[2]>-0.15
        a=alpha*(1.0 if front else 0.28)
        if stems: s.tube(c,p,col,0.012,a*0.75)
        if points: s.dot(p,col,0.030,a)
    for k in range(3):  # faint great-circle rings (wireframe, not a shaded surface)
        pts=[]
        for i in range(73):
            t=i/72*2*math.pi
            q=[0,0,0]; q[k]=math.cos(t)*R; q[(k+1)%3]=math.sin(t)*R
            pts.append(tuple(c[j]+q[j] for j in range(3)))
        for i in range(72): s.line(pts[i],pts[i+1],(110,140,200),2,0.35*alpha)
def local_map(s,origin,scale,col0,seed,alpha=1.0,hi=None):
    """13 arrowheads, bending near origin; hi=(i,j) highlights a pair, returns their tips."""
    tips=[]
    for i,d in enumerate(fib_dirs(13,seed)):
        col=PAL[(col0+i)%len(PAL)] if hi and i in hi else (PAL[(col0+i)%len(PAL)] if not hi else tuple(int(c*0.45) for c in PAL[(col0+i)%len(PAL)]))
        tips.append(s.curved_arrow(origin,d,scale,col,seed*100+i,0.030*scale,alpha))
    s.dot(origin,(255,250,230),0.05*scale,alpha); return tips
def step(s,a,b,col=(255,255,255),r=0.045):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L
    s.tube(tuple(a),tuple(b-d*0.26),col,r); s.cone(tuple(b),tuple(d),col,r*2.6,0.3)
# ---- panel scenes: (builder) each returns (img, tags[(text,x,y)]) ; tags <=6, one concept lit per fly-over
# ---- Unit 9 visual grammar ----
ENG=(255,205,95); SPA=(255,145,60); FRA=(80,220,210); GER=(195,150,255); JPN=(255,120,175); PER=(140,255,160)
BOAT=(255,235,130); WHITE=(245,248,255)
def norm3(d):
    d=np.array(d,float); return d/np.linalg.norm(d)
def lang(s,origin,direc,ln,col,r=0.062,alpha=1.0):
    d=norm3(direc); tip=np.array(origin,float)+d*ln
    s.arrow(tuple(origin),tuple(d),ln,col,r,0.46,alpha); return tuple(tip)
def local(s,tip,scale,seed,alpha=1.0,hi=True):
    """13 arrowheads bending near the local origin; the most-upward one is the boat idea, lit."""
    dirs=fib_dirs(13,seed); bi=max(range(13),key=lambda i:dirs[i][1]); bt=None
    for i,d in enumerate(dirs):
        if hi and i==bi:
            bt=s.curved_arrow(tip,d,scale*1.45,BOAT,seed*100+i,0.045*scale,alpha)
        else:
            col=PAL[(seed+i)%13]
            if hi: col=tuple(int(c*0.62) for c in col)
            s.curved_arrow(tip,d,scale*(0.82+0.36*abs(math.sin(seed*3.1+i*2.39))),col,seed*100+i,0.034*scale,alpha)
    s.dot(tip,(255,250,230),0.04*scale,alpha); return bt
def boat_glyph(s,p,sc=0.32,col=BOAT,alpha=1.0):
    x,y,z=p; pts=[(x-sc,y,z),(x+sc,y,z),(x+sc*0.62,y-sc*0.42,z),(x-sc*0.62,y-sc*0.42,z)]
    for i in range(4): s.tube(pts[i],pts[(i+1)%4],col,0.022,alpha)
    s.tube((x,y,z),(x,y+sc*1.15,z),col,0.02,alpha)
    s.tube((x,y+sc*1.15,z),(x+sc*0.75,y+sc*0.08,z),col,0.018,alpha)
    s.tube((x,y+sc*1.15,z),(x-sc*0.55,y+sc*0.08,z),col,0.018,alpha)
def beads(s,a,b,col=(255,230,180),n=16,sag=0.55,alpha=0.95,rad=0.035):
    a,b=np.array(a,float),np.array(b,float); mid=(a+b)/2+np.array([0,sag,0])
    for i in range(n+1):
        t=i/n; p=(1-t)**2*a+2*(1-t)*t*mid+t*t*b
        s.dot(tuple(p),col,rad*(0.7+0.6*math.sin(math.pi*t)),alpha)
def threads(s,tips,col=(200,215,255),alpha=0.45,pairs=None):
    idx=pairs or [(i,j) for i in range(len(tips)) for j in range(i+1,len(tips))]
    for i,j in idx: s.line(tips[i],tips[j],col,2,alpha)
def tag_at(s,text,p,dx=30,dy=20):
    P=s.cam.proj(p); return (text,int(P[0])+dx,int(P[1])+dy)
def origin_dot(s,o,r=0.1): s.dot(o,(255,252,235),r)
LANG6=[("ghayegh",PER,(-1.28,0.95,0.3)),("Boot",GER,(-0.8,1.05,0.5)),("fune",JPN,(-0.47,1.12,-0.4)),
       ("boat",ENG,(0.15,1.14,0.15)),("barco",SPA,(0.46,1.06,-0.35)),("bateau",FRA,(0.98,0.95,0.3))]
def P1():
    s=Scene(Cam(cx=1180,cy=710,ax=0.35,ay=-0.55,dist=6.2)); o=(-2.5,-1.9,0); origin_dot(s,o)
    tip=lang(s,o,(0.78,0.62,-0.1),3.9,ENG); bt=local(s,tip,0.92,11); boat_glyph(s,(bt[0]+0.25,bt[1]+0.35,bt[2]),0.3)
    return s.render(),[tag_at(s,"boat",bt,40,-10)]
def P2():
    s=Scene(Cam(cx=1180,cy=660,ax=0.3,ay=-0.5,dist=6.2)); o=(-2.1,-2.0,0); origin_dot(s,o,0.13)
    d=norm3((0.82,0.6,0)); tip=lang(s,o,tuple(d),5.0,ENG,0.07)
    local(s,tip,0.55,11,0.55,hi=False)
    pos=np.array(o)+d*2.7; s.arrow(tuple(pos),tuple(-d),1.3,BOAT,0.095,0.55)
    for i in range(9):
        p=np.array(o)+d*(3.1+i*0.22)+np.array([0,0.16*math.sin(i*1.3),0.1])
        s.dot(tuple(p),(255,240,190),0.032,0.9-0.07*i)
    boat_glyph(s,tuple(pos+np.array([0.15,0.55,0])),0.3)
    return s.render(),[]
def P3():
    s=Scene(Cam(cx=1024,cy=680,ax=0.32,ay=-0.5,dist=6.4)); o=(-1.7,-2.1,0); origin_dot(s,o,0.12)
    te=lang(s,o,(-0.38,1.0,0.15),3.6,ENG,0.05,0.85); local(s,te,0.5,11,0.6,hi=False)
    d=norm3((0.95,0.6,-0.1)); ts=lang(s,o,tuple(d),4.3,SPA,0.068)
    pos=np.array(o)+d*3.0; s.arrow(tuple(pos),tuple(d),1.05,BOAT,0.07,0.48)
    local(s,ts,0.58,23,0.9,hi=False); boat_glyph(s,tuple(pos+np.array([0.1,0.6,0])),0.3)
    me=tuple(np.array(o)+norm3((-0.38,1.0,0.15))*2.0); ms=tuple(np.array(o)+d*1.9)
    return s.render(),[tag_at(s,"English",me,-190,-30),tag_at(s,"Spanish",ms,30,40)]
def P4():
    s=Scene(Cam(cx=1080,cy=730,ax=0.35,ay=-0.38,dist=6.4)); o=(-3.4,-0.5,0); origin_dot(s,o)
    tip=lang(s,o,(1,0.14,0),4.1,SPA,0.07); bt=local(s,tip,0.95,24); boat_glyph(s,(bt[0]+0.35,bt[1]+0.3,bt[2]),0.3)
    return s.render(),[tag_at(s,"barco",bt,45,0)]
def P5():
    s=Scene(Cam(cx=1024,cy=670,ax=0.3,ay=-0.12,dist=7.9)); o=(0,-2.45,0); origin_dot(s,o,0.12)
    de,ds=norm3((-0.74,1.0,0.1)),norm3((0.74,1.0,-0.1))
    te=tuple(np.array(o)+de*3.95); ts=tuple(np.array(o)+ds*3.95)
    lang(s,o,tuple(de),3.2,ENG); lang(s,o,tuple(ds),3.2,SPA)  # tube cones stop short of local origins: no head hidden
    be=local(s,te,0.95,41); bs=local(s,ts,0.95,43)
    beads(s,be,bs,(255,235,190),18,0.7)
    return s.render(),[tag_at(s,"boat",be,-150,-40),tag_at(s,"barco",bs,45,-40)]
def P6():
    s=Scene(Cam(cx=1024,cy=600,ax=0.38,ay=-0.55,dist=8.0)); o=(0,-0.1,0); origin_dot(s,o,0.11)
    words=[("boat",ENG),("barco",SPA),("bateau",FRA),("fune",JPN)]; tags=[]
    for i,d in enumerate(fib_dirs(16,5)):
        ln=2.4+0.45*math.sin(i*2.3); tip=lang(s,o,d,ln,PAL[i%13],0.05,0.95)
        if i%4==0:
            w,c=words[i//4]; s.dot(tip,c,0.11)
            for k in range(10):  # faded averaged cluster: halo of dim points around the average
                a=k/10*2*math.pi; s.dot((tip[0]+0.3*math.cos(a),tip[1]+0.3*math.sin(a),tip[2]+0.12*math.sin(2*a)),c,0.032,0.45)
            tags.append(tag_at(s,w,tip,60,-55))
        else: s.dot(tip,PAL[i%13],0.06)
    return s.render(),tags
def P7():
    s=Scene(Cam(cx=1024,cy=700,ax=0.3,ay=-0.45,dist=8.1)); o=(0,-2.35,0); origin_dot(s,o,0.12); tags=[]
    for k,(name,col,d) in enumerate(LANG6):
        tip=lang(s,o,d,3.8,col,0.064)
        bt=s.curved_arrow(tip,(d[0]*0.4,1,0.15),0.62,BOAT,hash(name)%997,0.04)
        boat_glyph(s,(bt[0]+0.58,bt[1]-0.18,bt[2]),0.19)
        tags.append(tag_at(s,name,bt,{"Boot":-95,"fune":-175,"ghayegh":-200,"boat":35,"barco":-45}.get(name,-45),-66-(k%2)*52))
    return s.render(),tags
def P8():
    s=Scene(Cam(cx=1024,cy=600,ax=0.38,ay=-0.55,dist=9.3)); o=(0,-0.1,0); origin_dot(s,o,0.12)
    for i,d in enumerate(fib_dirs(30,9)):
        ln=2.3+0.75*abs(math.sin(i*1.7)); col=PAL[i%13]
        tip=lang(s,o,d,ln,col,0.042,0.75+0.25*abs(math.cos(i)))
        s.dot(tip,col,0.05)
    return s.render(),[]
def fan(s,langs,ln=3.8,o=(0,-2.35,0)):
    origin_dot(s,o,0.12); tips=[]
    for name,col,d in langs: tips.append(lang(s,o,d,ln,col,0.058))
    return tips
def P9():
    s=Scene(Cam(cx=1024,cy=690,ax=0.3,ay=-0.45,dist=7.9))
    tips=fan(s,LANG6[1:],3.95)
    for i,j,sag in [(0,1,0.5),(1,2,0.65),(2,3,0.5),(3,4,0.65),(0,2,0.95),(1,4,1.1),(0,4,1.35)]:
        beads(s,tips[i],tips[j],(255,232,185),15,sag,0.9,0.03)
    return s.render(),[]
def P10():
    s=Scene(Cam(cx=1024,cy=690,ax=0.3,ay=-0.45,dist=7.9)); o=(0,-2.35,0)
    langs=LANG6+ [("·",PAL[8],(1.25,0.8,0.3))]
    tips=[]
    for k,(name,col,d) in enumerate(langs):
        for off,al,r in [((-0.09,0.05,0.12),0.32,0.034),((0.09,-0.03,-0.1),0.32,0.034)]:
            dd=tuple(np.array(d)+np.array(off)); lang(s,o,dd,3.85,col,r,al)
        tips.append(lang(s,o,d,4.0,col,0.062))
    threads(s,tips,(190,210,255),0.4)
    beads(s,tips[2],tips[3],WHITE,13,0.55,1.0,0.04)
    return s.render(),[]
def P11():
    s=Scene(Cam(cx=1024,cy=690,ax=0.3,ay=-0.45,dist=7.9))
    langs=LANG6+[("·",PAL[8],(1.25,0.8,0.3))]
    tips=fan(s,langs,4.0)
    threads(s,tips,(205,220,255),0.5)
    for t in tips: s.dot(t,WHITE,0.065)
    return s.render(),[]
def P12():
    s=Scene(Cam(cx=1024,cy=700,ax=0.28,ay=-0.3,dist=8.2)); o=(0,-2.5,0.5)
    te=lang(s,o,(-0.78,1.0,0.05),3.6,ENG); ts=lang(s,o,(0.78,1.0,-0.05),3.6,SPA)
    origin_dot(s,o,0.11); beads(s,te,ts,(255,235,190),17,0.75)
    def frame(z,alpha,r=0.034):
        rect=[(-3.3,-2.35,z),(3.3,-2.35,z),(3.3,2.0,z),(-3.3,2.0,z)]
        for i in range(4): s.tube(rect[i],rect[(i+1)%4],SPA,r,alpha)
        return rect
    fr=frame(-0.7,0.95); bk=frame(-1.45,0.45,0.028)
    for a,b in zip(fr,bk): s.tube(a,b,SPA,0.028,0.7)  # box depth struts
    s.tube((-2.9,1.6,-0.7),(2.9,1.6,-0.7),SPA,0.05,0.95)  # display strip
    s.tube((-2.9,1.6,-1.45),(2.9,1.6,-1.45),SPA,0.03,0.45)
    for r in range(3):
        for c in range(3):
            x,y=2.15+c*0.42,-2.05+r*0.42
            for z,al in ((-0.7,0.95),(-1.05,0.5)):
                sq=[(x,y,z),(x+0.3,y,z),(x+0.3,y+0.3,z),(x,y+0.3,z)]
                for i in range(4): s.tube(sq[i],sq[(i+1)%4],SPA,0.02,al)
            s.tube((x,y,-0.7),(x,y,-1.05),SPA,0.018,0.6); s.tube((x+0.3,y+0.3,-0.7),(x+0.3,y+0.3,-1.05),SPA,0.018,0.6)
    for i in range(24):  # chat bubble, clear of the gold tube, bottom-left inside frame
        t0,t1=i/24*2*math.pi,(i+1)/24*2*math.pi
        s.tube((-2.55+0.5*math.cos(t0),-1.45+0.36*math.sin(t0),-0.6),(-2.55+0.5*math.cos(t1),-1.45+0.36*math.sin(t1),-0.6),(170,205,245),0.026,0.9)
    s.tube((-2.85,-1.72,-0.6),(-3.15,-2.1,-0.6),(170,205,245),0.026,0.9)
    s.dot((-2.75,-1.45,-0.6),(170,205,245),0.045); s.dot((-2.55,-1.45,-0.6),(170,205,245),0.045); s.dot((-2.35,-1.45,-0.6),(170,205,245),0.045)
    return s.render(),[tag_at(s,"English",te,-170,60),tag_at(s,"Spanish",ts,-40,70)]
def slab(s,c,w,h):
    """Paper as a 3D slab: 3 angled strips with lit faces + thickness edge (no flat plane)."""
    def rotp(p):
        x,y,z=p; ax,ay=0.3,-0.58
        y,z=y*math.cos(ax)-z*math.sin(ax),y*math.sin(ax)+z*math.cos(ax)
        x,z=x*math.cos(ay)+z*math.sin(ay),-x*math.sin(ay)+z*math.cos(ay)
        return (c[0]+x,c[1]+y,c[2]+z)
    cols=[(253,242,210),(240,218,165),(222,192,130)]
    for k in range(3):
        y0,y1=-h/2+k*h/3,-h/2+(k+1)*h/3
        bz=lambda y: 0.5*math.sin((y/h+0.5)*math.pi)
        quad=[rotp((-w/2,y0,bz(y0))),rotp((w/2,y0,bz(y0)+0.06)),rotp((w/2,y1,bz(y1)+0.06)),rotp((-w/2,y1,bz(y1)))]
        dep=sum(s.cam.proj(q)[2] for q in quad)/4
        def fn(d,quad=quad,col=cols[k]):
            P=[s.cam.proj(q)[:2] for q in quad]; d.polygon(P,fill=col)
            for i in range(4): d.line([P[i],P[(i+1)%4]],fill=(190,160,105),width=3)
        s.items.append((dep,fn))
    for sx in (-w/2,w/2):  # side thickness: front edge -> back edge struts + back outline
        for yy in (-h/2,-h/6,h/6,h/2):
            s.tube(rotp((sx,yy,0.5*math.sin((yy/h+0.5)*math.pi))),rotp((sx,yy,0.5*math.sin((yy/h+0.5)*math.pi)-0.34)),(205,175,120),0.04)
    bz=lambda y: 0.5*math.sin((y/h+0.5)*math.pi)
    for quad,col in [([rotp((w/2,-h/2,bz(-h/2)+0.06)),rotp((w/2,h/2,bz(h/2)+0.06)),rotp((w/2,h/2,-0.28)),rotp((w/2,-h/2,-0.28))],(196,158,102)),
                     ([rotp((-w/2,-h/2,bz(-h/2))),rotp((w/2,-h/2,bz(-h/2)+0.06)),rotp((w/2,-h/2,-0.28)),rotp((-w/2,-h/2,-0.34))],(172,134,84))]:
        dep=sum(s.cam.proj(q)[2] for q in quad)/4
        def fn2(d,quad=quad,col=col):
            P=[s.cam.proj(q)[:2] for q in quad]; d.polygon(P,fill=col)
        s.items.append((dep,fn2))
    back=[rotp((-w/2,-h/2,-0.34)),rotp((w/2,-h/2,-0.28)),rotp((w/2,h/2,-0.28)),rotp((-w/2,h/2,-0.34))]
    for i in range(4): s.tube(back[i],back[(i+1)%4],(205,175,120),0.035,0.9)
    edge=[rotp((-w/2,-h/2,0)),rotp((w/2,-h/2,0.06)),rotp((w/2,-h/2,-0.28)),rotp((-w/2,-h/2,-0.34))]
    for i in range(4): s.tube(edge[i],edge[(i+1)%4],(215,190,140),0.04)
    return rotp((0,0.25,0.05)),rotp((0,-0.45,0.05))
def P13():
    s=Scene(Cam(cx=1150,cy=660,ax=0.3,ay=-0.45,dist=7.6)); o=(0.2,-3.1,-1.3); origin_dot(s,o,0.1)
    lang(s,o,(-0.95,1.0,0),4.6,ENG,0.058,0.9); lang(s,o,(1.0,1.0,0),4.6,SPA,0.058,0.9)
    beads(s,(-2.6,1.15,-1.3),(3.0,1.2,-1.3),(255,235,190),15,0.8,0.7,0.03)
    t1,t2=slab(s,(0.75,-0.35,0.3),2.55,2.9)
    return s.render(),[tag_at(s,"Attention Is All You Need",t1,-205,-30),tag_at(s,"Google · 2017",t2,-120,-25)]
def P14():
    s=Scene(Cam(cx=1024,cy=580,ax=0.36,ay=-0.52,dist=9.5)); o=(0,-1.3,0); origin_dot(s,o,0.12); tips=[]
    for i,d in enumerate(fib_dirs(18,14)):
        if d[1]<-0.32: continue
        hi=i in (2,7,12); col=WHITE if hi else PAL[i%13]
        tip=lang(s,o,d,2.8,col,0.055 if hi else 0.042,1.0 if hi else 0.8); tips.append(tip)
        s.dot(tip,WHITE,0.07 if hi else 0.05)
    threads(s,tips,(200,218,255),0.42)
    return s.render(),[]
def P15():
    s=Scene(Cam(cx=1024,cy=700,ax=0.3,ay=-0.4,dist=7.8)); o=(0,-2.9,-1.6); origin_dot(s,o,0.11)
    for name,col,d in LANG6:
        if name=="boat": continue
        lang(s,o,(d[0]*1.15,d[1],-0.35),3.9,col,0.038,0.2)
    tip=lang(s,o,(0.1,0.88,0.55),4.9,ENG,0.08); bt=local(s,tip,0.95,11)
    boat_glyph(s,(bt[0]+0.4,bt[1]+0.02,bt[2]),0.28)
    mid=tuple(np.array(o)+norm3((0.1,0.88,0.55))*2.6)
    return s.render(),[tag_at(s,"English",mid,-205,10)]
BUILDERS=[P1,P2,P3,P4,P5,P6,P7,P8,P9,P10,P11,P12,P13,P14,P15]
TAGF=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',40)
def tag(img,text,x,y):
    d=ImageDraw.Draw(img); w=d.textlength(text,font=TAGF); x=int(min(max(10,x),W-w-40)); y=int(min(max(10,y),HH-70))
    d.rounded_rectangle([x,y,x+w+28,y+56],10,fill=(250,238,200),outline=(200,170,90),width=2)
    d.text((x+14,y+6),text,font=TAGF,fill=(40,34,20)); return (x,y,x+w+28,y+56)
def mask(img):
    L=img.convert('L'); a=np.asarray(L,float); e=np.asarray(L.filter(ImageFilter.FIND_EDGES),float)
    m0=((a>75)|(e>60)).astype('uint8')*255
    return np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)),float)/255>0.10
def fits(I,shape,x,y,w,h,pad=6):
    if x-pad<0 or y-pad<0 or x+w+pad>shape[1] or y+h+pad>shape[0]: return False
    x0,y0,x1,y1=x-pad,y-pad,x+w+pad,y+h+pad
    return I[y1,x1]-I[y0,x1]-I[y1,x0]+I[y0,x0]==0
def integral(m):
    I=np.zeros((m.shape[0]+1,m.shape[1]+1),dtype=np.int64); I[1:,1:]=np.cumsum(np.cumsum(m.astype(np.int64),0),1); return I
XRANGE={7:[(0.0,0.42),(0.45,1.0)],9:[(0.0,0.45),(0.45,1.0)],10:[(0.0,0.45),(0.45,1.0)],12:[(0.0,0.45),(0.45,1.0)],14:[(0.0,0.45),(0.45,1.0)]}
def place(img,balloons):
    m=mask(img).copy(); I=integral(m); out=[]
    for bi,t in enumerate(balloons):
        done=False
        for B in (Lt.B_MAIN,48,46,44,42,40):
            for mw in (0.40,0.48,0.56,0.34,0.64,0.30,0.26,0.22):
                L=Lt.layout(t,mw*W,B); w,h=int(L['w']),int(L['h'])
                ys=list(range(int(0.03*HH),HH-h-10,16))
                if bi: ys=[y for y in ys if y>=out[-1][1]]+[y for y in ys if y<out[-1][1]]
                for yy in ys:
                    xr=XRANGE.get(CUR,[(0,1)]*2)[min(bi,1)]
                    for xx in range(max(int(0.02*W),int(xr[0]*W)),min(W-w-10,int(xr[1]*W)),16):
                        if fits(I,m.shape,xx,yy,w,h):
                            out.append((xx,yy,w,h,L)); m[max(0,yy-20):yy+h+20,max(0,xx-20):xx+w+20]=True; I=integral(m); done=True; break
                    if done: break
                if done: break
            if done: break
        if not done: raise SystemExit(f'no clear balloon spot: {t}')
    area=sum(o[2]*o[3] for o in out)/(W*HH); assert area<=0.20,area
    for xx,yy,w,h,L in out: Lt.draw(img,L,xx,yy)
    return [dict(box=[round(xx/W,3),round(yy/HH,3),round((xx+w)/W,3),round((yy+h)/HH,3)],words=len(L.get('text','').split())) for xx,yy,w,h,L in out],area
DESC=json.load(open(os.path.join(H,'desc_v1.json')))['panels']
if __name__=='__main__':
    if len(sys.argv)>2: lo,hi=int(sys.argv[1]),int(sys.argv[2]); want=set(range(lo,hi+1))
    elif len(sys.argv)>1: want=set(int(x) for x in sys.argv[1].split(',')); lo,hi=min(want),max(want)
    else: lo,hi,want=1,15,set(range(1,16))
    log=[]
    for n,fn in enumerate(BUILDERS,1):
        if n not in want: continue
        beat,bal=DESC[n-1]['beat'],DESC[n-1]['balloons']; globals()['CUR']=n
        img,tags=fn(); assert len(tags)<=6,(n,tags)
        tb=[tag(img,t,x,y) for t,x,y in tags]
        bx,area=place(img,bal) if bal else ([],0)
        f=f'p{n:02d}.jpg'; img.save(os.path.join(O,f),quality=92)
        rec=dict(panel=n,beat=beat,img=f,src='panels_v3.py (code-rendered 3D, 03:47 rules)',visual='new',balloons=bal,
                        tags=[t[0] for t in tags],balloon_boxes=bx,area=round(area,3))
        log.append(rec); json.dump(rec,open(os.path.join(O,f'p{n:02d}.json'),'w'),ensure_ascii=False)
        print(n,beat,'tags',len(tags),'balloons',len(bal),'area',round(area,3),flush=True)
    if lo==1 and hi==15:
        json.dump(dict(version='v3',panels=log),open(os.path.join(H,'panels_v3.json'),'w'),indent=1,ensure_ascii=False)
    print('done panels',lo,hi)
