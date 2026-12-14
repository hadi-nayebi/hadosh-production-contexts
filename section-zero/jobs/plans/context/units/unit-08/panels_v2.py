#!/usr/bin/env python3
"""Unit 8 v2 panels (row 21835 UPDF-FIX-U08-3D): real 3D geometry rendered by code to Hadi 2026-12-13 03:47 rules.
Lit shaded tubes + cone heads (perspective projection, depth-sorted, light-shaded across tube width),
no 2D fans / flat planes / shaded areas; local-space arrows bend near the local origin by a seeded
equation (direction rotates by a*exp(-r/lambda)); 13 arrowheads per local space; concept sphere
<=6 labels at once, one concept lit per fly-over panel (STANDARDS.md). Balloons = exact locked text,
code-placed in clear space (Unit 1 lettering). Run via tools/render_slot.sh only."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01')); import lettering as Lt
O = os.path.join(H, 'panels_v2'); os.makedirs(O, exist_ok=True)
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
            rr=ln*i/n; th=bend*math.exp(-rr/0.45)*0.55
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
        a=alpha*(1.0 if front else 0.14)
        if stems: s.tube(c,p,col,0.021,a*0.9)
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
def P1():
    s=Scene(Cam(cx=900,ax=0.3,ay=-0.6))
    for i,d in enumerate(fib_dirs(13,1)): s.curved_arrow((0,0,0),d,2.5,PAL[i],i,0.045)
    rng=random.Random(3)
    for i in range(70):
        d=np.array([rng.gauss(0,1) for _ in range(3)]); d/=np.linalg.norm(d)
        s.arrow((0,0,0),tuple(d),rng.uniform(1.6,3.0),tuple(int(c*0.55) for c in PAL[i%13]),0.02,0.22,0.8)
    s.dot((0,0,0),(255,250,230),0.09); return s.render(),[]
def P2():
    s=Scene(Cam(cx=1150,ax=0.42,ay=-0.7)); sphere(s,(0,0,0),2.35,460,True,True); s.dot((0,0,0),(255,250,230),0.07)
    return s.render(),[]
def P3():
    s=Scene(Cam(cx=1250,cy=600,ax=0.4,ay=-0.65)); sphere(s,(0.55,0,0),1.85,380,True,True)
    hi=(0.55+1.35,1.05,0.85); s.dot(hi,(255,170,60),0.065)
    for i in range(16):  # number-slot column: 3D slabs receding up-left, cells lit
        y=-1.9+i*0.27; z=-i*0.06; x=-2.35
        for j in range(4):
            c=(255,220,150) if (i*4+j)%5==0 else (90,110,160)
            s.tube((x+j*0.36,y,z),(x+j*0.36+0.28,y,z),c,0.085,0.95)
    s.line(hi,(-0.85,1.5,-0.5),(255,190,90),3,0.9)
    return s.render(),[("≈ 12,000 numbers per word",150,120)]
def P4():
    s=Scene(Cam(cx=1150,ax=0.5,ay=-0.65))
    axes=[((1,0,0),(255,170,60)),((-1,0,0),(255,140,90)),((0,1,0),(80,210,255)),((0,-1,0),(140,180,255)),((0,0,1),(190,140,255)),((0,0,-1),(150,255,150))]
    for d,c in axes: s.arrow((0,0,0),d,2.7,c,0.055,0.42)
    s.line((0.55,0,0),(0.55,0.55,0),(240,245,240),5); s.line((0.55,0.55,0),(0,0.55,0),(240,245,240),5)
    s.dot((0,0,0),(255,250,230),0.08); return s.render(),[]
def P5():
    s=Scene(Cam(cx=1150,ax=0.42,ay=-0.7)); sphere(s,(0,0,0),2.4,900,False,True); return s.render(),[]
def P6():
    s=Scene(Cam(cx=1150,ax=0.42,ay=-0.7)); sphere(s,(0,0,0),2.4,700,False,True,0.55)
    p0=(1.35,1.75,1.05); s.dot(p0,(255,200,90),0.07)
    pts=[p0,(0.95,1.22,0.72),(0.55,0.72,0.42),(0.25,0.34,0.18)]
    for i in range(3): s.tube(pts[i],pts[i+1],(255,190,90),0.03,0.5-0.13*i)
    local_map(s,(0.92,1.18,0.7),0.36,3,11,0.4); local_map(s,(0.52,0.68,0.4),0.26,7,12,0.25)
    return s.render(),[]
def horizon(s,R=5.2,cy_off=-4.4,n=800,alpha=1.0):
    c=(0,cy_off,0)
    for i,d in enumerate(fib_dirs(n,2)):
        if d[1]<-0.05: continue
        p=tuple(c[k]+d[k]*R for k in range(3))
        if rot(d,s.cam.ax,s.cam.ay)[2]<-0.2: continue
        s.dot(p,PAL[i%13],0.035,alpha)
    for rr in (0.35,0.62,0.88):
        pts=[(math.cos(t)*R*rr,cy_off+math.sqrt(max(0,1-rr*rr))*R,math.sin(t)*R*rr) for t in np.linspace(0,2*math.pi,73)]
        for i in range(72): s.line(pts[i],pts[i+1],(110,140,200),2,0.3*alpha)
def P7():
    s=Scene(Cam(cx=1024,cy=430,ax=0.18,ay=-0.4,dist=8)); horizon(s); return s.render(),[]
def P8():
    s=Scene(Cam(cx=1024,cy=430,ax=0.22,ay=-0.4,dist=8)); horizon(s,alpha=0.7)
    local_map(s,(-2.6,-0.55,0.6),0.85,0,21); local_map(s,(0.1,-0.25,-0.4),0.95,4,22); local_map(s,(2.7,-0.6,0.5),0.85,8,23)
    return s.render(),[]
def P9():  # fly-over: ONE concept (man->woman) lit + labelled
    s=Scene(Cam(cx=950,ax=0.35,ay=-0.55)); horizon(s,alpha=0.35)
    tips=local_map(s,(0,-0.5,0),2.1,0,31,1.0,hi=(2,5)); step(s,tips[2],tips[5])
    a=s.cam.proj(tips[2]); b=s.cam.proj(tips[5])
    return s.render(),[("man",int(a[0])-40,int(a[1])+30),("woman",int(b[0])-30,int(b[1])+30)]
def P10():  # fly-over continues: brother->sister lit; man/king maps dim, unlabelled (one concept at a time)
    s=Scene(Cam(cx=1024,cy=500,ax=0.25,ay=-0.45,dist=8.5)); horizon(s,alpha=0.5)
    local_map(s,(-3.0,-0.7,0.4),0.65,0,31,0.2)
    tips=local_map(s,(0.2,-0.35,-0.3),1.15,4,32,1.0,hi=(2,5)); step(s,tips[2],tips[5])
    local_map(s,(3.1,-0.75,0.4),0.65,8,33,0.2)
    a=s.cam.proj(tips[2]); b=s.cam.proj(tips[5])
    return s.render(),[("brother",int(a[0])-170,int(a[1])-10),("sister",int(b[0])+40,int(b[1])+26)]
def P11():
    s=Scene(Cam(cx=1024,cy=520,ax=0.25,ay=-0.45,dist=8.5)); horizon(s,alpha=0.45)
    for k,x in enumerate((-2.6,0,2.6)):
        local_map(s,(x,-1.15,0.2),0.62,k*4,41+k,0.8)
        a=(x-0.55,0.75,0.2); b=(x+0.55,1.05,0.2); step(s,a,b,r=0.055)
        s.line((x,-0.5,0.2),(x,0.8,0.2),(220,225,235),3,0.7,dash=True)
    return s.render(),[("gender",930,150)]
def P12():
    s=Scene(Cam(cx=1024,cy=520,ax=0.3,ay=-0.5,dist=8.5)); horizon(s,alpha=0.4)
    t1=local_map(s,(-1.9,-0.7,0.2),1.25,0,51,1.0,hi=(2,5)); step(s,t1[2],t1[5],(255,170,60),0.055)
    t2=local_map(s,(1.9,-0.7,0.2),1.25,6,51,1.0,hi=(2,5)); step(s,t2[2],t2[5],(255,170,60),0.055)
    return s.render(),[("boat → boats",330,880),("house → houses",1420,880)]
def P13():  # silent rise: camera lifts off the surface, sphere shrinks below, concept arrows rise with it
    s=Scene(Cam(cx=1024,cy=640,ax=0.55,ay=-0.7,dist=9)); sphere(s,(0,-1.35,0),1.85,600,False,True,0.9)
    rng=random.Random(9)
    for i in range(13):  # rising 3D arrows above the surface (lit tubes + cone heads, not streaks)
        x=rng.uniform(-2.2,2.2); y=rng.uniform(0.1,2.3); z=rng.uniform(-0.8,0.8)
        s.arrow((x,y-0.85,z),(0.18,1,0.05),0.95,PAL[i%13],0.028,0.24,0.85)
    return s.render(),[]
def scattered(s,scale=2.3,alpha=1.0,seed=61):
    tips=[]
    for i,d in enumerate(fib_dirs(13,seed)):
        tips.append(s.curved_arrow((0,0,0),d,scale,PAL[i],seed*10+i,0.05,alpha))
    s.dot((0,0,0),(255,250,230),0.08,alpha); return tips
def P14():  # scene shifted right so both balloons stack top-first in the clear left column (reading order)
    s=Scene(Cam(cx=1320,ax=0.35,ay=-0.55)); sphere(s,(0,0,-1.2),2.9,500,False,True,0.22); scattered(s)
    return s.render(),[]
def P15():
    s=Scene(Cam(cx=1050,ax=0.35,ay=-0.55))
    for i in range(5):  # ghost boat bundle: long parallel lit tubes behind
        s.arrow((-2.4+i*0.45,-1.8,-1.6),(0.55,0.8,0.1),4.4,(150,190,230),0.05,0.36,0.5)
    for i,d in enumerate(fib_dirs(13,62)):  # concept arrows visibly leaning the same way
        dd=np.array(d)*0.45+np.array([0.55,0.8,0.1])*0.85; dd/=np.linalg.norm(dd)
        s.curved_arrow((0,0,0),tuple(dd),2.15,PAL[i],620+i,0.05,0.95)
    s.dot((0,0,0),(255,250,230),0.08); return s.render(),[]
def P16():
    s=Scene(Cam(cx=1024,ax=0.3,ay=-0.5,dist=9.5))
    for i,d in enumerate(fib_dirs(13,63)):
        dd=np.array(d)*0.32+np.array([0.85,0.35,0])*0.9; dd/=np.linalg.norm(dd)
        s.curved_arrow((-1.7,-0.4,0),tuple(dd),1.5,PAL[i],630+i,0.04)
    sphere(s,(-2.6,-2.9,-1.5),1.6,420,False,True,0.5); s.arrow((-1.2,-0.15,0),(0.92,0.38,0),3.1,(255,235,180),0.055,0.42)
    s.dot((-1.7,-0.4,0),(255,250,230),0.07); return s.render(),[]
def P17():
    s=Scene(Cam(cx=1024,ax=0.3,ay=-0.5,dist=9.5))
    for i,d in enumerate(fib_dirs(13,63)):
        dd=np.array(d)*0.32+np.array([0.85,0.35,0])*0.9; dd/=np.linalg.norm(dd)
        s.curved_arrow((-1.7,-0.4,0),tuple(dd),1.5,PAL[i],630+i,0.04)
    sphere(s,(-2.6,-2.9,-1.5),1.6,420,False,True,0.5); s.arrow((-1.2,-0.15,0),(0.92,0.38,0),3.1,(255,235,180),0.055,0.42)
    for k,(dy,dz) in enumerate(((-1.9,-2.2),(1.9,-2.6),(-0.4,-3.0))):
        s.arrow((-2.4,dy,dz),(0.5,0.25 if k%2 else -0.2,0),2.6,(140,160,210),0.03,0.3,0.4)
    s.dot((-1.7,-0.4,0),(255,250,230),0.07); return s.render(),[("English",1420,330)]
BUILDERS=[P1,P2,P3,P4,P5,P6,P7,P8,P9,P10,P11,P12,P13,P14,P15,P16,P17]
BEATS=['B079.1','B079.2','B079.3','B079.3','B079.4','B079.5','B079.6','B080','B080.1','B080.1','B082.1','B082.2','B082.4','B082.5','B082.6','B082.7','B082.8']
BALLOONS=[["Now add every concept we know, each with a direction of its own."],
["Together, they shape a ball. Not an ordinary ball: a hypersphere."],
["Remember giving every word one number?","Language models like GPT, the model behind ChatGPT, give every word, or piece of a word, about twelve thousand."],
["Each number is its own direction, and almost all of them are perpendicular."],
["From out here, each arrow shows up as a single point, where it reaches the surface."],
["But every arrow is a whole path through those twelve thousand dimensions.","Where it begins, and the local maps it passes through on the way, stay hidden."],
["Seeing inside takes a new way of looking, and we'll build it later.","For now, let's stay on the surface."],
["Some neighborhoods up here, we can already read."],
["In one, a small step takes man to woman."],
["Far across the sphere, brother to sister. Somewhere else, king to queen."],
["Different places, the same step.","Each one points toward the idea of gender."],
["Other steps repeat too.","Boat to boats, house to houses: one direction, toward plurality."],
[],
["Look back at a few of these concepts.","Up close, each seems to point its own way."],
["But just like our boats, from far enough away, they've been leaning the same way all along."],
[],
["What they share is English.","And English is only one language."]]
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
                    for xx in range(int(0.02*W),W-w-10,16):
                        if fits(I,m.shape,xx,yy,w,h):
                            out.append((xx,yy,w,h,L)); m[max(0,yy-20):yy+h+20,max(0,xx-20):xx+w+20]=True; I=integral(m); done=True; break
                    if done: break
                if done: break
            if done: break
        if not done: raise SystemExit(f'no clear balloon spot: {t}')
    area=sum(o[2]*o[3] for o in out)/(W*HH); assert area<=0.20,area
    for xx,yy,w,h,L in out: Lt.draw(img,L,xx,yy)
    return [dict(box=[round(xx/W,3),round(yy/HH,3),round((xx+w)/W,3),round((yy+h)/HH,3)],words=len(L.get('text','').split())) for xx,yy,w,h,L in out],area
if __name__=='__main__':
    if len(sys.argv)>2: lo,hi=int(sys.argv[1]),int(sys.argv[2]); want=set(range(lo,hi+1))
    elif len(sys.argv)>1: want=set(int(x) for x in sys.argv[1].split(',')); lo,hi=min(want),max(want)
    else: lo,hi,want=1,17,set(range(1,18))
    log=[]
    for n,(fn,beat,bal) in enumerate(zip(BUILDERS,BEATS,BALLOONS),1):
        if n not in want: continue
        img,tags=fn(); assert len(tags)<=6,(n,tags)
        tb=[tag(img,t,x,y) for t,x,y in tags]
        bx,area=place(img,bal) if bal else ([],0)
        f=f'p{n:02d}.jpg'; img.save(os.path.join(O,f),quality=92)
        rec=dict(panel=n,beat=beat,img=f,src='panels_v2.py (code-rendered 3D)',visual='new',balloons=bal,
                        tags=[t[0] for t in tags],balloon_boxes=bx,area=round(area,3))
        log.append(rec); json.dump(rec,open(os.path.join(O,f'p{n:02d}.json'),'w'),ensure_ascii=False)
        print(n,beat,'tags',len(tags),'balloons',len(bal),'area',round(area,3),flush=True)
    if lo==1 and hi==17:
        json.dump(dict(version='v2',panels=log),open(os.path.join(H,'panels_v2.json'),'w'),indent=1,ensure_ascii=False)
    print('done panels',lo,hi)
