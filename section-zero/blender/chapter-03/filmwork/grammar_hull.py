"""Folding sailing dinghy. Distances in hull lengths, animation in seconds.

The three hull pieces have independent hinges at their gunwales. The timber mast pivots on a heel pin
and the two sails are raised separately. Promoted from the Chapter 3 intake,
R5 folding.py. The chapter event track owns the hoist and departure.
"""
from math import cos, sin, pi, tau, radians, ceil
from mathutils import Quaternion,Vector as V
import grammar_ink as g

GOLD='ffcb7c'
IVORY='fff0c8'
LIME='9df3d2'
CYAN='67d5ea'
TEAL='54c4ad'
SEA='307f85'
BRONZE='b78352'
INK='123441'
PALE='cdf6f0'
X,Y,Z=g.X,g.Y,g.Z


def knots(a,b,f,hz=9):
    n=max(1,ceil((b-a)*hz))
    return [(a+(b-a)*j/n,f(a+(b-a)*j/n)) for j in range(n+1)]


def move(o,field,a,b,fn):
    g.vec(o,field,knots(a,b,fn))


def turn(o,ax,a,b,lo,hi):
    move(o,'rotation_quaternion',a,b,
         lambda t:Quaternion(ax,radians(lo+(hi-lo)*g.ramp(t,a,b))))


class Diagram:
    def __init__(self,base,start,stop):
        self.base,self.start,self.stop=base,start,stop

    def stroke(self,name,paths,mm,ink,*,opacity=1.,mount=None,window=None):
        a,b=window or (self.start,self.stop)
        a=max(self.start,a)
        b=min(self.stop,b)
        if a>=b:return
        d=min(.62,(b-a)*.24)
        env=g.fade(a,a+d,b-d,b,opacity)
        o=g.line('Fold • '+name,mount or self.base,paths,.001*mm,g.color(ink),env)
        o.data.use_fill_caps=True
        return o


def hull(d,at):
    """Cross sections on the two chines meet exactly as the pins straighten."""
    p=d.base
    line=d.stroke
    # A section is x, half beam at rail, rail height, keel height.
    stations=[
        (-.473,.068,.168,.135),(-.391,.094,.153,.044),
        (-.316,.117,.148,.017),(-.24,.132,.145,.008),
        (-.12,.144,.142,.002),(0,.149,.142,0),(.12,.145,.143,.002),
        (.24,.129,.149,.008),(.33,.110,.158,.025),
        (.40,.079,.171,.054),(.45,.049,.191,.101),(.515,0,.218,.218)]
    parts=[('midships',stations[3:8],None),('stern',stations[:4],-1),('bow',stations[7:],1)]
    for tag,s,sign in parts:
        if sign:
            x,w,y,k=s[-1 if sign<0 else 0]
            hinge=g.new('Fold • '+tag+' hinge',None,p,V((x,y,0)))
            turn(hinge,Z,at(.48 if sign<0 else .52),at(.96 if sign<0 else 1.),(162 if sign<0 else 149)*sign,0.)
            mount=g.new('Fold • '+tag+' battens',None,hinge,V((-x,-y,0)))
            line(tag+' • hinge pins',[[(x,y-.037,h*w),(x,y+.006,h*w)] for h in (-1,1)],4,GOLD)
        else:mount=p
        def wash(u,h):
            return [(x,k+(y-k)*u,h*w*(.38+.62*u)) for x,w,y,k in s]
        def row(j,u,c,width,opacity=1):
            line(tag+' • '+j,[wash(u,1)],width,c,mount=mount,opacity=opacity)
            line(tag+' • distant '+j,[wash(u,-1)],width*.76,c,mount=mount,opacity=opacity*.38)
        # Both rails and the gold keel remain legible at reduced size.
        row('gunwales',1,IVORY,4.5)
        row('rubbing strips',.81,TEAL,3.1)
        row('garboard',.21,LIME,3.5)
        line(tag+' • keel',[[(x,k,0) for x,w,y,k in s]],4.3,GOLD,mount=mount)
        ribs=[]
        for x,w,y,k in (s[1:-1:2] if sign else s[::2]):
            ribs.append([(x,y,-w),(x,k+.21*(y-k),-w*.51),
                         (x,k,0),(x,k+.21*(y-k),w*.51),(x,y,w)])
        line(tag+' • ribs',ribs,2.2,TEAL,mount=mount,opacity=.65)
        if sign==-1:
            x,w,y,k=s[0]
            line('transom',[[(x,y,-w),(x,y,w)],[(x,y,-w),(x,k,0),(x,y,w)]],
                 3.6,IVORY,mount=mount)
        if not sign:
            line('thwarts',[[(x,.14,-.14),(x,.14,.14)] for x in (-.14,.135)],4.6,GOLD)
            line('mast step',[[(-.13,.1,0),(.094,.1,0)]],6,BRONZE)
    return p


def rig(parent,a,stop,vis):
    """Step the mast. Then hoist two shaped, stitched sails and the pennant."""
    mast=g.new('Fold • heel pin',None,parent,V((.033,.132,0)))
    turn(mast,Z,a,a+.76,86,0)
    line=Diagram(mast,max(vis,a-.38),stop).stroke
    line('spar',[[(0,0,0),(0,.514,0)]],4.4,GOLD)
    line('spar glint',[[(0,0,.004),(0,.514,.004)]],1.8,IVORY)
    line('boom',[[(-.386,.073,.003),(.01,.073,.003)]],4.1,GOLD,
         window=(a+.49,stop))
    # Sail units anchor at their respective clews. Hoisting scales the luff.
    for side,length,height,delay in [(-1,.348,.379,0),(1,.285,.326,.15)]:
        x=side*.017
        y=.082
        b=a+.56+delay
        panel=g.new('Fold • headsail' if side>0 else 'Fold • mainsail',None,mast,V((x,y,0)))
        move(panel,'scale',b,b+1.10,lambda t:(1,.024+.976*g.ramp(t,b,b+1.10),1))
        def edge_point(f):
            return V((length*side*(1-f)*(1+.19*f),height*f,.035*f*(1-f)))
        def seam(f):
            edge=edge_point(f)
            return [(edge.x*u,edge.y-.019*sin(pi*u)*(1-f),
                     edge.z*u+.046*sin(pi*u)*(1-f)) for u in (i/18 for i in range(19))]
        def sail(n,paths,size,col,opacity=1):
            line(n,paths,size,col,mount=panel,window=(b-.07,stop),opacity=opacity)
        luff=[(0,0,0),(0,height,0)]
        leech=[edge_point(k/36) for k in range(37)]
        edge=IVORY if side<0 else LIME
        sail('hem',[luff,leech,seam(0)],3.2,edge)
        sail('cross seams',[seam(.32),seam(.62)],1.75,edge,.59)
        sail('cloth',[seam(j/45) for j in range(1,45)],6.,TEAL if side>0 else 'd6e7cd',.061)
        sail('stripe',[seam(.17),seam(.20)],2.5,GOLD if side<0 else TEAL)
    flag=g.new('Fold • pennant halyard',None,mast,V((0,.484,0)))
    move(flag,'rotation_quaternion',max(a+.4,vis),stop,
         lambda t:Quaternion(Y,radians(12*sin(t*5.32)))@Quaternion(Z,radians(2.1*sin(t*4.4))))
    cloth=g.new('Fold • pennant stitching',None,flag,V((0,-.484,0)))
    line('pennant',[[(-.002,.507,0),(-.127,.486,0),(-.002,.458,0),(-.002,.507,0)]],
         3.8,GOLD,mount=cloth,window=(a+.4,stop))
    line('pennant fill',[[(-.005,.482,0),(-.080,.486,0)]],9,'feb165',mount=cloth,window=(a+.43,stop))


