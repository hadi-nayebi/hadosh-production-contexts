"""A single geometric set from the CRT, through its workshop, to the river."""
from pathlib import Path
import argparse
import math
import subprocess
import time
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import CubicSpline

D=Path(__file__).resolve().parent
MESH=D/'assets/original-crt.npz'
FONTS='/usr/share/fonts/truetype/open-sans/OpenSans-'
V=lambda a:np.asarray(a,dtype='f4')
def norm(a):
    a=V(a)
    return a/max(1e-7,float(np.linalg.norm(a)))
def color(h):
    if isinstance(h,str):
        return V([int(h[k:k+2],16)/255 for k in (0,2,4)])
    return V(h)
def sat(x):return float(np.clip(x,0,1))
def ease(x):
    x=sat(x)
    return x*x*(3-2*x)
def look(eye,target):
    f=norm(V(target)-eye)
    r=norm(np.cross(f,[0,0,1]))
    u=np.cross(r,f)
    m=np.eye(4,dtype='f4')
    m[:3,:3]=[r,u,-f]
    m[:3,3]=-m[:3,:3]@eye
    return m
def pers(fov,aspect,near=.025,far=110):
    f=1/math.tan(math.radians(fov)/2)
    m=np.zeros((4,4),dtype='f4')
    m[0,0]=f/aspect;m[1,1]=f
    m[2,2]=(far+near)/(near-far);m[2,3]=2*far*near/(near-far);m[3,2]=-1
    return m
def ortho(l,r,b,t,n,f):
    m=np.eye(4,dtype='f4');m[0,0]=2/(r-l);m[1,1]=2/(t-b);m[2,2]=-2/(f-n)
    m[:3,3]=[-(r+l)/(r-l),-(t+b)/(t-b),-(f+n)/(f-n)]
    return m
def rot(a):
    c,s=np.cos(a),np.sin(a)
    return V(((c,-s,0),(s,c,0),(0,0,1)))

class Mesh:
    def __init__(self):self.data=[]
    def tris(self,p,n,c,mat=0,uv=None):
        p=V(p).reshape(-1,3)
        n=np.broadcast_to(n,(len(p),3))
        c=np.broadcast_to(color(c),(len(p),3))
        u=np.zeros((len(p),2),dtype='f4') if uv is None else V(uv).reshape(-1,2)
        self.data.append(np.column_stack((p,n,c,np.full(len(p),mat,dtype='f4'),u)).astype('f4'))
    def quad(self,p,c,mat=0,uv=None):
        p=V(p)
        e=[0,1,2,0,2,3]; n=norm(np.cross(p[1]-p[0],p[2]-p[0]))
        self.tris(p[e],n,c,mat,V(uv)[e] if uv is not None else None)
    def box(self,p,dim,c,mat=0,r=.035,angle=0):
        half=V(dim)*.5
        r=min(r,float(half.min())*.95)
        core=half-r
        rotation=rot(angle)
        for axis in range(3):
            a,b=(axis+1)%3,(axis+2)%3
            for sign in (-1,1):
                levels=lambda k:[-half[k],-core[k],core[k],half[k]] if r else [-half[k],half[k]]
                ps=[];ns=[];aa=levels(a);bb=levels(b)
                for w in aa:
                    for z in bb:
                        q=np.zeros(3,dtype='f4');q[axis]=sign*half[axis];q[a]=w;q[b]=z
                        if r:
                            mid=np.clip(q,-core,core);n=norm(q-mid);q=mid+n*r
                        else:
                            n=np.zeros(3,dtype='f4');n[axis]=sign
                        ps.append(q@rotation.T+p);ns.append(n@rotation.T)
                index=[]
                for i in range(len(aa)-1):
                    for j in range(len(bb)-1):
                        k=i*len(bb)+j
                        index.extend([k,k+len(bb),k+len(bb)+1,k,k+len(bb)+1,k+1] if sign==1 else
                                     [k,k+len(bb)+1,k+len(bb),k,k+1,k+len(bb)+1])
                self.tris(V(ps)[index],V(ns)[index],c,mat)
    def rod(self,a,b,r1,r2,c,mat=0,N=9):
        a,b=V(a),V(b)
        d=norm(b-a)
        u=norm(np.cross(d,[0,0,1] if abs(d[2])<.92 else [1,0,0]))
        v=np.cross(d,u)
        for i in range(N):
            w,t=[u*np.cos(2*np.pi*j/N)+v*np.sin(2*np.pi*j/N) for j in (i,i+1)]
            self.tris([a+w*r1,a+t*r1,b+t*r2,a+w*r1,b+t*r2,b+w*r2],
                      [w,t,t,w,t,w],c,mat)
    def ball(self,p,scale,c,mat=0,N=12,M=7,irregular=0.,phase=0.):
        def at(i,j):
            t=i*np.pi/M;f=j*2*np.pi/N
            n=V([np.sin(t)*np.cos(f),np.sin(t)*np.sin(f),np.cos(t)])
            k=1+irregular*np.sin(4*f+phase)*np.sin(3*t+phase)
            return V(p)+n*V(scale)*k,norm(n/V(scale))
        pt=[];na=[]
        for a in range(M):
            for b in range(N):
                for i,j in [(a,b),(a+1,b),(a+1,b+1),(a,b),(a+1,b+1),(a,b+1)]:
                    p0,n=at(i,j);pt.append(p0);na.append(n)
        self.tris(pt,na,c,mat)
    def pottery(self,p,r,h,c,form=0):
        p=V(p)
        profile=([(0,.54),(.055,.66),(.20,.97),(.54,1),(.83,.72),(.96,.51),(1,.53),(1,.43),(.93,.40)]
                 if form==0 else [(0,.50),(.10,.63),(.35,.87),(.80,1),(1,1.03),(1,.91),(.84,.83),(.28,.48)])
        n=20
        for (a,u),(b,v) in zip(profile,profile[1:]):
            pts=[];ns=[]
            for i in range(n):
                for j,k in ((i,0),(i+1,0),(i+1,1),(i,0),(i+1,1),(i,1)):
                    f=j*2*np.pi/n; rr,hh=(u,a) if k==0 else (v,b)
                    pts.append(p+V((np.cos(f)*rr*r,np.sin(f)*rr*r,hh*h)))
                    ns.append(norm([np.cos(f)*(b-a),np.sin(f)*(b-a),-(v-u)*r/h]))
            self.tris(pts,ns,c,4)
    def transfer(self):
        return np.concatenate(self.data).tobytes()

SUN=norm((-.42,.84,.43))
def workshop(m):
    wood='8a5637'; beams='684029'; cream='d3ad7c'; shadow='563a2c'
    # Back wall is four pieces around a true void. The wall and open leaves cast shadows.
    for x,z,w,h in [(-3.74,2.5,4.14,5),(3.74,2.5,4.14,5),(0,.53,3.34,1.06),(0,4.48,3.34,1.04)]:
        m.box((x,5.28,z),(w,.38,h),cream,2)
    for x in (-5.77,5.77):
        m.box((x,.37,2.50),(.26,9.75,5.02),'c69b70',2)
        for y in (-3.6,.1,3.8):m.box((x*.968,y,2.49),(.21,.27,5),beams,1)
    for i in range(19):
        x=-5.65+i*.62
        m.box((x,.3,-.07),(.608,10.12,.17),['775039','966543','885a3d','9e6f48'][i%4],1,.013)
    for i in range(11):
        x=-5.35+i*1.07
        m.box((x,.17,5.03),(1.06,10.2,.20),'966b4b',1)
        if i%2==0:m.box((x,.17,4.88),(.2,10.3,.29),beams,1,.028)
    for y in (1.9,4.8):
        m.box((0,y,4.79),(11.2,.34,.41),beams,1,.041)
    # Wainscot, plaster recesses and the jamb grain remain separate geometry.
    for x in (-5.32,-4.27,-3.22,-2.2,2.2,3.24,4.28,5.30):
        m.box((x,5.015,.62),(.97,.115,1.05),wood,1,.03)
    for x in (-3.70,3.71):
        m.box((x,4.91,1.21),(3.9,.22,.12),beams,1,.022)
    for x in (-1.70,1.70):
        m.box((x,5.07,2.49),(.22,.65,2.98),beams,1,.042)
        m.box((x*.961,5.38,2.48),(.105,.34,2.77),'ad7650',1,.018)
    for z in (1.00,3.99):
        m.box((0,5.08,z),(3.62,.68,.22),beams,1,.041)
    m.box((0,5.08,1.05),(3.73,.84,.15),'ac7952',1,.061)
    # Casements pivot out of the room around the two existing jambs.
    for side in (-1,1):
        hinge=V((1.65*side,5.39,2.51)); phi=side*math.radians(113)
        pivot=rot(phi)
        def leaf(local,dim,c=wood,mat=1,r=.022):
            m.box(hinge+V(local)@pivot.T,dim,c,mat,r,phi)
        for xx in (.04,1.44):
            leaf((-xx*side,0,0),(.115,.105,2.77),'9a6545')
        for zz in (-1.32,-.38,.48,1.32):
            leaf((-.74*side,0,zz),(1.47,.10,.105),'9b6647')
        leaf((-1.39*side,-.09,-.18),(.10,.18,.05),'b68644',4)
        for z in (-.86,.87):
            m.box((1.68*side,5.45,z+2.51),(.16,.105,.17),'967546',4,.026)
    # Stable teaching table with a raised rim on its ceramic tray.
    for x in (-2.87,2.87):
        for y in (-.08,1.62):
            m.box((x,y,.45),(.213,.24,.93),'845237',1,.03)
    m.box((0,.74,.96),(6.58,2.36,.23),'a36945',1,.078)
    m.box((-1.03,.51,1.12),(3.47,1.59,.12),'5f9b91',4,.06)
    m.box((-1.03,.51,1.181),(3.33,1.45,.026),'d9cdae',2,.011)
    for x in (-2.73,.67):m.box((x,.51,1.214),(.079,1.54,.057),'75aba0',4,.025)
    for y in (-.237,1.257):m.box((-1.03,y,1.213),(3.42,.073,.061),'75aba0',4,.025)
    for x,y,aa,c in [(-2.18,1.54,.12,'74493c'),(-2.34,1.50,-.11,'a76a4e')]:
        m.box((x,y,1.155),(.77,.46,.114),'dbc8a1',2,.022,aa)
        for z in (1.093,1.216):m.box((x,y,z),(.83,.495,.028),c,1,.021,aa)
        m.box((x-.387,y,1.157),(.055,.498,.139),c,1,.020,aa)
    for side in (-1,1):
        x=side*3.72
        for z in (.52,1.45,2.37,3.31):
            m.box((x,4.38,z),(2.70,1.00,.135),beams,1,.035)
        for s in (-1,1):m.box((x+s*1.30,4.31,1.88),(.17,1.10,3.90),beams,1,.025)
    rng=np.random.default_rng(62)
    for side in (-1,1):
        x0=side*3.7
        for j,z in enumerate((.61,1.54,2.47,3.41)):
            for i in range(5 if j<3 else 4):
                x=x0-1.0+i*.48+rng.uniform(-.08,.08)
                if i in (1,2) and j==1 and side==1:
                    for k in range(2):
                        m.box((x+(k-.4)*.158,4.2,z+.25),(.14,.41,.48),
                              ['617c69','b17c4f','915e52','d69a60'][(i+k+j)%4],1,.021,side*.045)
                else:
                    m.pottery((x,4.30+rng.uniform(-.19,.19),z),rng.uniform(.13,.23),rng.uniform(.20,.56),
                              ['557b75','73898c','ac754b','857053','bfab7b','965c50'][(i+2*j+(side+1))%6],i%2)
    # Window plants frame the view and never occupy the opening's center.
    for side in (-1,1):
        p=V((side*1.34,4.86,1.15))
        m.pottery(p,.23,.27,'a56a50',1)
        for j in range(7):
            f=2*np.pi*j/7
            top=p+V((np.cos(f)*(.18+.06*(j%2)),np.sin(f)*.30,.56+.08*(j%3)))
            m.rod(p+[0,0,.23],top,.013,.004,'82764d')
            m.ball(top,(.16,.10,.042),['819b61','63865a','afab65'][j%3],3,8,4,.07,j)

def landscape(m):
    rng=np.random.default_rng(7644)
    def shore(x,front):
        return (9.1+.64*np.sin(x*.41)+.33*np.sin(x*.94)) if front else (20.4+2*np.cos(x*.12)+.72*np.sin(x*.47))
    # Equal palette family for the interior's clay pieces and outdoor hills.
    for front in (True,False):
        for x in np.arange(-34,34,1.12):
            a,b=shore(x,front),shore(x+1.12,front)
            ee=6.12 if front else 38
            # Sloped shore/beach supports the gravel and reeds.
            d=-1 if front else 1
            c='9aa16d' if front else '8e9b68'
            rng.integers(4)
            m.quad([(x,a,-.22),(x+1.12,b,-.22),(x+1.12,b+.62*d,.075),(x,a+.62*d,.075)],
                   'af9d73',2)
            rng.integers(3)
            m.quad([(x,a+.62*d,.075),(x+1.12,b+.62*d,.075),(x+1.12,ee,.22 if front else .88),
                    (x,ee,.22 if front else .88)],c,3)
    m.quad([(-38,8,-.115),(38,8,-.115),(38,24,-.115),(-38,24,-.115)],'568e87',5)
    # Low distant ridges are modeled in layers, never a background photograph.
    for i in range(15):
        x=-41+i*5.8;y=33+rng.uniform(-1,8)
        m.ball((x,y,-1.35),(rng.uniform(5,10),rng.uniform(4,7),rng.uniform(3.6,7.8)),
               ['86a287','73988a','9dad87','79978e'][i%4],3,16,9,.12,i)
    for i in range(36):
        x=rng.uniform(-21,21)
        y=shore(x,False)+rng.uniform(.9,10.)
        h=rng.uniform(2.6,5.9)
        if i<4:
            x=(-5.0,-3.6,4.8,6.2)[i];y=(12.8,15.5,13,16.3)[i];h=(4.2,3.4,5.6,4.6)[i]
        # Keep the near water open. Side trees use narrow peninsulas.
        if i<4:
            m.ball((x,y,-.47),(1.42,2.10,.69),'85966b',3,13,7,.12,i)
        p=V((x,y,.25)); q=p+V((rng.uniform(-.45,.45),rng.uniform(-.2,.2),h))
        center=p+(q-p)*.59
        m.rod(p,center,h*.039,h*.024,'6b5744',1)
        m.rod(center,q,h*.031,h*.010,'7c6349',1)
        for j in range(3):
            branch=q+V((rng.uniform(-1.25,1.25),rng.uniform(-.85,.85),rng.uniform(-.75,.18)))
            m.rod(center,branch,h*.017,h*.007,'79654d',1)
        for j in range(5):
            a=j*2.355
            plant=q+V((math.cos(a)*h*.20,math.sin(a)*h*.18,rng.uniform(-.45,.56)))
            rad=h*rng.uniform(.22,.34)
            m.ball(plant,(rad,rad*.91,rad*.74),['718856','78965f','9ba56a','91a966','628664','abba75'][(i+j)%6],
                   3,12,7,.11,i+j)
    for i in range(116):
        x=rng.uniform(-15,15);front=i<70
        y=shore(x,front)+(-1 if front else 1)*rng.uniform(.04,.74)
        p=V((x,y,-.017))
        if i%3==0:
            rr=rng.uniform(.07,.32)
            m.ball(p,(rr,rr*.76,rr*.56),['b8a586','9d9274','b5af92','92957c'][i%4],2,8,5,.25,i)
            continue
        for j in range(4):
            a=float(rng.uniform(0,2*np.pi)); h=float(rng.uniform(.19,.73))
            off=V((np.cos(a),np.sin(a),0))*rng.uniform(.05,.25)
            c=p+off
            top=c+V((off[0]*h,off[1]*h,h))
            m.rod(c,top,.012,.004,['788950','9c9d58','a9a268'][j%3],3,5)
            if (i+j)%4==0:
                m.rod(top-V((0,0,.095)),top+V((.01,0,.068)),.017,.012,'8d704e',1,6)
    # Canoe sits in the water and uses the same glaze/material language as the tray.
    xy=V((.25,11.72,-.10));angle=-.35;r=rot(angle)
    def canoe(p):return xy+V(p)@r.T
    def hull(i,side,z,wide):
        u=-1+2*i/18
        return canoe((u*1.53,side*wide*(max(0.,1-u*u)**.64),z+.19*abs(u)**3))
    for i in range(18):
        for side in (-1,1):
            a,b,c,d=hull(i,side,.015,.20),hull(i+1,side,.015,.20),hull(i+1,side,.36,.42),hull(i,side,.36,.42)
            m.quad([a,b,c,d] if side<0 else [b,a,d,c],'658d71',4)
            m.quad([hull(i,side,.105,.18),hull(i+1,side,.105,.18),c,d],'bc9a63',1)
            m.rod(d,c,.027,.026,'d5b783',4,8)
        m.quad([hull(i,-1,.105,.18),hull(i+1,-1,.105,.18),
                hull(i+1,1,.105,.18),hull(i,1,.105,.18)],'ac8457',1)
    for x in (-.62,.42):
        m.box(canoe((x,0,.28)),(.18,.68,.04),'c7a671',1,.014,angle)
    m.rod(canoe((-.9,-.04,.36)),canoe((1.05,.19,.39)),.018,.017,'684d37',1)
    m.box(canoe((1.08,.20,.385)),(.37,.133,.024),'b08251',1,.012,angle)

def crt(m):
    a=np.load(MESH); t=a['triangles']; ii=t.flatten()
    names=np.char.lower(a['names'].astype(str))
    visible=(np.char.find(names,'glass')<0)[a['part']]
    t=t[visible];nn=rot(-.72); world=lambda x:V((2.04,.82,1.083))+V(x)@nn.T*1.59
    p=world(a['vertices'][t.flatten()])
    nc=a['normals'][t.flatten()]@nn.T
    colors=np.repeat(a['colors'][visible]/255.,3,axis=0)
    m.tris(p,nc,colors,4)
    corners=a['glass'].copy()
    corners[:,1]-=.012
    screen=world(corners)
    m.quad(screen,'ffffff',6,[(0,1),(1,1),(1,0),(0,0)])
    return screen.mean(axis=0),V((0,-1,0))@nn.T

VERT="""#version 330
in vec3 in_pos; in vec3 in_n; in vec3 in_c; in float in_mat; in vec2 in_uv;
uniform mat4 proj,sh;
out vec3 P,N,C;out vec2 U;flat out int M;out vec4 S;
void main(){P=in_pos;N=in_n; C=in_c; U=in_uv; M=int(in_mat+.5);S=sh*vec4(P,1);
gl_Position=proj*vec4(P,1);}
"""
FRAG="""#version 330
in vec3 P,N,C;in vec2 U;flat in int M;in vec4 S;
out vec4 frag;uniform sampler2DShadow shadowmap;uniform sampler2D screen,reflected;
uniform int reflectionPass;uniform vec2 imageSize;
uniform vec3 eye,sun;uniform float time;
float rand(vec2 x){return fract(sin(dot(x,vec2(37.19,147.43)))*27391.553);}
float snoise(vec2 x){vec2 p=floor(x),f=fract(x);f=f*f*(3.-2.*f);
return mix(mix(rand(p),rand(p+vec2(1,0)),f.x),mix(rand(p+vec2(0,1)),rand(p+1.),f.x),f.y);}
float shadow(vec3 n){vec3 q=S.xyz/S.w*.5+.5;if(min(q.x,q.y)<0.||max(q.x,q.y)>1.||q.z>1.)return 1.;
float b=max(.00038,.0011*(1.-dot(n,sun)));float v=0.;
for(int i=0;i<4;i++){vec2 a=vec2(i%2,i/2)*2.-1.;v+=texture(shadowmap,vec3(q.xy+a*.0013,q.z-b));}
return v*.25;}
void main(){vec3 n=normalize(N);vec3 v=normalize(eye-P);
if(reflectionPass!=0 && (M==5 || P.z<-.117)) discard;
if(M==6){vec3 q=texture(screen,U).rgb;
float g=pow(max(0.,dot(normalize(reflect(-sun,n)),v)),10.);
frag=vec4(q*(.92+.08*(1.-pow(length(U-.5),2.)))+vec3(.019,.025,.029)*g,1.); return;}
vec3 base=C;
if(M==1){float g=snoise(vec2(P.x*3.9+P.z*5.5,P.y*28.+P.z*19.));
float rings=.5+.5*sin(35.*P.y+18.*P.z+snoise(vec2(P.x*2.,P.y*2.))*7.);
base*=.88+.15*g+.08*rings;}
if(M==2){base*=.949+.066*snoise(P.xy*12.+P.yz*18.);}
if(M==3){base*=.90+.15*snoise(P.xy*2.2+P.z*.6);}
if(M==5){
 float dist=distance(eye,P);
 float fade=1.-smoothstep(7.,31.,dist);
 float broad=snoise(vec2(P.x*.45+time*.085,P.y*.28));
 float sw=snoise(vec2(P.x*1.45,P.y*.72+time*.11));
 float flow=sin(P.y*11.+P.x*.92+4.1*sw-time*1.1);
 float breaks=snoise(vec2(P.x*1.77+time*.18,P.y*4.25));
 float spark=smoothstep(.73,.98,flow)*smoothstep(.50,.83,breaks);
 vec3 water=mix(vec3(.285,.485,.451),vec3(.42,.645,.581),broad);
 float fres=pow(1.-clamp(dot(n,v),0.,1.),2.2);
 float echo=smoothstep(.49,.81,snoise(vec2(P.x*1.48+flow*.045,P.y*.38)));
 water=mix(water,vec3(.36,.49,.32),echo*.61);
 water+=spark*mix(vec3(.066,.11,.087),vec3(.21,.17,.09),fres)*(.42+.58*fade);
 float wash=snoise(vec2(P.x*.82-time*.12,P.y*2.1+flow*.035));
 water+=wash*wash*.068;
 vec2 uv=gl_FragCoord.xy/imageSize;
 vec2 jitter=vec2(.012*flow+.010*(breaks-.5),.009*(wash-.5)*fade);
 float reflectance=.19+.36*fres;
 vec3 surface=texture(reflected,clamp(uv+jitter,.01,.99)).rgb;
 water=mix(water,surface*vec3(.87,1.01,.95),reflectance);
 vec2 canoe=P.xy-vec2(.25,11.72);
 canoe=mat2(.939,-.343,.343,.939)*canoe;
 float shade=exp(-dot(canoe*vec2(.79,2.9),canoe*vec2(.79,2.9)));
 water*=1.-.22*shade;
 frag=vec4(mix(water,vec3(.68,.76,.68),clamp((distance(eye,P)-13.)/47.,0.,.54)),1.);return;
}
float direct=max(0.,dot(n,sun));float s=shadow(n);
float brush=max(0.,dot(n,normalize(vec3(.09,-.88,.6))));
float exterior=smoothstep(5.25,6.85,P.y);
float warm=.56+.14*n.z+.085*brush;
float ao=mix(.72,1.,smoothstep(-.04,.42,P.z));
if(P.y<4.98) warm*=.87;
vec3 light=vec3(warm+.46*direct*s,warm+.35*direct*s,warm+.22*direct*s);
vec3 rgb=base*light*ao+vec3(.078,.064,.050)*(.6+.4*exterior);
float rim=pow(1.-max(0.,dot(n,v)),3.)*.038;
float gloss=pow(max(0.,dot(n,normalize(sun+v))),M==4?32.:20.)*(M==4?.26:.060);
rgb+=vec3(.94,.89,.76)*(gloss*s+rim);
float fog=smoothstep(14.,60.,distance(eye,P))*.57*exterior;
frag=vec4(mix(rgb,vec3(.69,.77,.69),fog),1.);
}
"""
SKY_V="""#version 330
out vec2 U;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);U=p;gl_Position=vec4(p*2.-1.,.999,1);}
"""
SKY_F="""#version 330
in vec2 U;out vec4 outc;void main(){float s=smoothstep(.05,1.,U.y);
outc=vec4(mix(vec3(.82,.82,.71),vec3(.59,.74,.75),s),1);}
"""

class Renderer:
    def __init__(self,mesh,screen_image,w=1280,h=720,samples=2):
        self.w,self.h=w,h
        ctx=self.ctx=gl.create_standalone_context(backend='egl')
        self.paint=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.draw=ctx.vertex_array(self.paint,[(ctx.buffer(mesh.transfer()),'3f 3f 3f 1f 2f','in_pos','in_n','in_c','in_mat','in_uv')])
        buf=self.draw
        self.sky=ctx.vertex_array(ctx.program(vertex_shader=SKY_V,fragment_shader=SKY_F),[])
        self.shadow_program=ctx.program(vertex_shader='#version 330\nin vec3 a;uniform mat4 m;void main(){gl_Position=m*vec4(a,1);}',
                                        fragment_shader='#version 330\nvoid main(){}')
        position=np.concatenate(mesh.data)[:,:3].copy()
        self.sh_vao=ctx.vertex_array(self.shadow_program,[(ctx.buffer(position.tobytes()),'3f','a')])
        self.shadow=ctx.depth_texture((1536,1536));self.shadow.repeat_x=False;self.shadow.repeat_y=False
        self.shadow.compare_func='<='
        self.shadow.filter=(gl.LINEAR,gl.LINEAR)
        self.lightframe=ctx.framebuffer(depth_attachment=self.shadow)
        target=V((0,9,1))
        sh=ortho(-28,28,-15,15,.1,100)@look(target+SUN*43,target)
        self.shadow_program['m'].write(sh.T.copy().tobytes())
        self.paint['sh'].write(sh.T.copy().tobytes())
        self.paint['sun'].value=tuple(SUN)
        self.rgb=ctx.texture((w,h),3)
        self.final=ctx.framebuffer(self.rgb)
        self.scene=ctx.framebuffer(ctx.renderbuffer((w,h),components=3,samples=samples),ctx.depth_renderbuffer((w,h),samples=samples))
        rw,rh=w//2,h//2
        reflected=ctx.texture((rw,rh),3)
        reflected.repeat_x=reflected.repeat_y=False
        self.reflection=ctx.framebuffer(reflected,ctx.depth_renderbuffer((rw,rh)))
        reflected.use(2);self.paint['reflected'].value=2
        self.paint['imageSize'].value=(w,h)
        self.screen=ctx.texture(screen_image.size,3,screen_image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
        self.screen.build_mipmaps()
        self.screen.repeat_x=self.screen.repeat_y=False
        self.screen.use(1);self.paint['screen'].value=1
        self.shadow.use(0);self.paint['shadowmap'].value=0
        self.lightframe.use();ctx.enable(gl.DEPTH_TEST)
        self.lightframe.clear(depth=1.);self.sh_vao.render()
    def view(self,eye,at,fov,clock=0.):
        c=self.ctx
        matrix=pers(fov,self.w/self.h)@look(V(eye),V(at))
        refl=np.eye(4,dtype='f4');refl[2,2]=-1.;refl[2,3]=-.23
        for i in (1,0):
            fb=self.reflection if i else self.scene
            fb.use();fb.clear(0.,0.,0.,1.)
            c.disable(gl.DEPTH_TEST);self.sky.render(vertices=3)
            c.enable(gl.DEPTH_TEST)
            self.paint['proj'].write((matrix@refl if i else matrix).T.copy().tobytes())
            self.paint['eye'].value=tuple(V(eye))
            self.paint['time'].value=clock
            self.paint['reflectionPass'].value=i
            self.draw.render()
        c.copy_framebuffer(self.final,self.scene)
        raw=self.final.read(components=3,alignment=1)
        return np.frombuffer(raw,np.uint8).reshape(self.h,self.w,3)[::-1].copy()

def storyboard(center,front,length):
    # One pose curve, using the actual CRT transform and actual aperture limits.
    # Each node positions an eye and a target in the same workshop/river world.
    eye0=center+front*.704
    t=np.array((0.,.10,.23,.35,.47,.56,.73,.88,1.))
    eye=[eye0,center+front*.91+[.04,0,.05],(1.15,-1.73,1.92),(.24,-3.29,2.20),
         (-.17,-3.12,2.25),(-.29,-1.8,2.36),(-.40,2.18,2.48),(-.31,5.82,2.48),(-.16,7.72,2.14)]
    at=[center,center, (.91,1.12,1.68),(.32,3.16,1.71),(-.06,5.04,2.18),(-.36,7.48,2.36),
         (-.53,12.5,1.91),(-.08,15.,1.34),(.16,15.60,.79)]
    f=[39,41,43,43,42,42,42,44,46]
    E=CubicSpline(t,eye,bc_type='clamped');A=CubicSpline(t,at,bc_type='clamped');F=CubicSpline(t,f,bc_type='clamped')
    return lambda s:(E(sat(s/length)),A(sat(s/length)),float(F(sat(s/length))))

def render_exit(args):
    screen=Image.open(args.screen).convert('RGB')
    w,h=map(int,args.size.split('x'))
    m=Mesh();workshop(m);landscape(m);center,front=crt(m)
    draw=Renderer(m,screen,w,h)
    path=storyboard(center,front,args.seconds)
    if args.preview:
        target=Path(args.output);target.mkdir(exist_ok=True)
        for i,t in enumerate(np.linspace(0,args.seconds,9)):
            shot=draw.view(*path(t),t)
            Image.fromarray(shot).save(target/f'{i:02}.jpg',quality=91)
        return
    base=np.asarray(screen.resize((w,h),Image.Resampling.LANCZOS))
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-',
         '-an','-c:v','libx264','-preset','fast','-crf','16','-threads','3','-bf','0','-pix_fmt','yuv420p',
         '-video_track_timescale','15360',args.output]
    start=time.time()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for i in range(round(args.seconds*30)):
            t=i/30
            frame=draw.view(*path(t),t)
            k=ease((t-.06)/.39)
            if k<.999: frame=np.uint8(base*(1-k)+frame*k)
            p.stdin.write(frame.tobytes())
        p.stdin.close()
        assert p.wait()==0
    print('Rendered exit',round(time.time()-start,1),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('screen')
    p.add_argument('output')
    p.add_argument('--size',default='1280x720')
    p.add_argument('--seconds',type=float,default=15.2)
    p.add_argument('--preview',action='store_true')
    render_exit(p.parse_args())
