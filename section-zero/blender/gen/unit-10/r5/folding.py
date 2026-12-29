"""Folding sailing dinghy. Distances in hull lengths, animation in seconds.

The three hull pieces have independent hinges at their gunwales. The case
opens about the long edge of its lid. The timber mast pivots on a heel pin
and the two sails are raised separately. Roll, pitch and flooding are below
the master root, so the entire diagram can be transported and turned.
"""
from math import cos, sin, pi, tau, radians, ceil
from mathutils import Quaternion,Vector as V
import gen5 as g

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


def surround(x,y,z,rx,ry,r,n=7):
    """Closed path with four quarter-arc corners in the XY plane."""
    out=[]
    for h,s,t in ((0,1,1),(90,-1,1),(180,-1,-1),(270,1,-1)):
        for j in range(n+1):
            a=radians(h+90*j/n)
            out.append((x+(rx-r)*s+r*cos(a),y+(ry-r)*t+r*sin(a),z))
    out.append(out[0])
    return out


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


def fit_case(stage,start,end,visible,stop):
    """Round brass caps over a dark teal case with two secured straps."""
    duration=end-start
    at=lambda r:start+duration*r
    body=g.new('Fold • suitcase',None,stage)
    pivot=V((0,.17,0))
    lid=g.new('Fold • lid',None,body,pivot)
    face=g.new('Fold • lid face',None,lid,-pivot)
    c=Diagram(body,visible,min(stop,at(.79)))
    line=c.stroke
    turn(body,X,start,at(.30),0,-90)
    move(body,'location',visible,at(.83),
         lambda t:V((0,.207-.141*g.ramp(t,start,at(.32))-.192*g.ramp(t,at(.53),at(.83)),0)))
    # The lid takes up its strap tension, then rests just past vertical.
    g.vec(lid,'rotation_quaternion',
          knots(at(.16),at(.48),lambda t:Quaternion(X,radians(-111*g.ramp(t,at(.16),at(.48)))))+
          knots(at(.48),at(.60),lambda t:Quaternion(X,radians(-111+7*g.ramp(t,at(.48),at(.60)))))[1:])
    # Front and side rims are true cross-sections of the same case.
    line('tray',[surround(0,0,k,.328,.174,.038) for k in (-.085,0)],3.6,TEAL)
    line('inside piping',[surround(0,0,-.012,.329,.174,.038)],2.4,GOLD)
    line('tray corners',[[(x,y,-.085),(x,y,0)]
                         for x in (-.319,.319) for y in (-.159,.159)],3.5,TEAL)
    line('handle',[[(-.072,.173,-.03),(-.072,.216,-.03),(-.062,.23,-.03),
                    (.062,.23,-.03),(.072,.216,-.03),(.072,.173,-.03)]],6.2,GOLD)
    line('leather grip',[[(-.051,.23,-.03),(.051,.23,-.03)]],9,BRONZE)
    line('handle mounts',[[(x-.025,.176,-.03),(x+.025,.176,-.03)]
                         for x in (-.072,.072)],6,IVORY)
    line('lid corners',[[(x,y,0),(x,y,.078)] for x in (-.319,.319)
                       for y in (-.159,.159)],3.4,LIME,mount=face)
    line('lid lining',[[(-.316,y,.067),(.316,y,.067)]
                        for y in (.012*k for k in range(-13,14))],
         7.8,INK,mount=face,opacity=.90)
    line('hinge • inner piping',[surround(0,0,.006,.327,.173,.037)],3,LIME,mount=face)
    line('lid • lining',[surround(0,0,.041,.303,.149,.027)],2.2,TEAL,mount=face)
    line('lid piping',[surround(0,0,.079,.326,.174,.038)],4.8,LIME,mount=face)
    line('lid piping • inset',[surround(0,0,.079,.302,.151,.028)],1.7,TEAL,mount=face)
    for i in (-1,1):
        x=.206*i
        line('strap',[[ (x,-.173,0),(x,-.173,.084),(x,.173,.084),(x,.173,0) ]],
             13,BRONZE,mount=face)
        line('strap piping',[[ (x+j,-.173,.087),(x+j,.173,.087)]
                             for j in (-.014,.014)],2.3,GOLD,mount=face)
        line('buckle',[surround(x,.05,.095,.025,.031,.007)],4.4,IVORY,mount=face)
        line('buckle tongue',[[(x,.03,.103),(x,.056,.103)]],2.9,GOLD,mount=face)
    # Inlaid wind rose echoes the traveling compass.
    line('compass bezel',[surround(0,0,.084,.068,.068,.068,16)],2.3,GOLD,mount=face)
    r=[.067,.018,.050,.018]*2
    star=[(r[j%8]*sin(j*pi/4),r[j%8]*cos(j*pi/4),.086) for j in range(9)]
    line('compass rose',[star],3,IVORY,mount=face)
    line('north tip',[[(0,0,.088),(0,.058,.088)]],2.8,CYAN,mount=face)
    return body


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


def water(stage,boat,visible,stop,leak):
    """Quiet water stays level. An internal spout rises through the leaky joint."""
    d=Diagram(stage,visible,stop)
    for j,(rx,z) in enumerate([(.6,.184),(.48,.253),(.47,-.130)]):
        waves=[]
        for sign in (-1,1):
            waves.append([(rx*sign*(.21+.79*k/54),.045+.006*sin(k/3.8),z)
                          for k in range(55)])
        wake=d.stroke('wake',waves,2.7,'66cded',opacity=(.83,.44,.26)[j])
        if wake:
            move(wake,'location',visible,stop,
                 lambda t:(.028*sin(2.16*t+j*1.3),.008*sin(3.3*t+j*1.7),0.))
    if leak>=stop:return
    leakline=Diagram(boat,max(visible,leak),stop).stroke
    plume=g.new('Fold • spray',None,boat,V((.21,.065,.133)))
    move(plume,'scale',leak,stop,
         lambda t:(.46+.54*g.ramp(t,leak,leak+.59),
                   .01+(.99+.089*sin(6.7*t))*g.ramp(t,leak,leak+.59),1))
    def jet(h,w):
        return [(w*u,h*4*u*(1-u),.015) for u in (k/36 for k in range(26))]
    leakline('spray',[jet(.184,.13),jet(.161,-.097)],3.2,CYAN,mount=plume)
    for j in range(5):
        bead=g.dot('Fold • drop',plume,V((0,0,0)),.008,g.color(PALE),None)
        def phase(t):return ((t-leak)*1.23+j*.173)%1
        def place(t):
            u=phase(t)
            return ((.229 if j%2 else -.16)*u,(.236+.024*(j%3))*4*u*(1-u),.021)
        # Lift each droplet on a ballistic arc with both return frames
        # fully transparent, including at fractional timeline retimes.
        lo=max(leak,visible)
        g.vec(bead,'location',knots(lo,stop,place,hz=30))
        g.alpha(bead,knots(lo,stop,lambda t:
            g.ramp(t,lo,lo+.50)*(1-g.ramp(t,stop-.62,stop))*
            g.ramp(phase(t),.075,.24)*(1-g.ramp(phase(t),.78,.92)),hz=30))


def build(parent,open_start,open_end,unfurl,leak,stop,visible_from=None):
    """Return an editable assembly under parent. Set an absent event past stop."""
    start=open_start-1 if visible_from is None else visible_from
    assert open_start<open_end and stop>start
    at=lambda f:open_start+(open_end-open_start)*f
    stage=g.new('Fold • luggage and launch',None,parent)
    stage['duration_seconds']=stop-start
    if at(.83)>start:fit_case(stage,open_start,open_end,start,stop)
    ship=g.new('Fold • float',None,stage)
    # The folded ribs nest flat in the lower tray. Let them spring up
    # as they clear the latch, before the outer hull sections can unfold.
    move(ship,'scale',at(.33),at(.53),
         lambda t:(1,.36+.64*g.ramp(t,at(.33),at(.53)),1))
    def tilt(t):
        u=max(t-leak,0)
        veer=g.ramp(t,at(.56),open_end)
        pitch=(3+3*sin(1.26*t))*veer
        heel=1.4*sin(1.91*t)*veer-11*g.ramp(u,.21,2.44)-3.1*sin(u*3.2)*g.ramp(u,0,.8)
        return (Quaternion(Y,radians(veer*(-3+11*sin(.54*t))))@
                Quaternion(X,radians(pitch))@Quaternion(Z,radians(heel)))
    move(ship,'rotation_quaternion',start,stop,tilt)
    def heave(t):
        return (0,.011+.137*g.ramp(t,at(.34),at(.57))-.137*g.ramp(t,at(.68),open_end)+.014*sin(1.91*t)
                 -.068*g.ramp(t,leak+.15,leak+2.4),0)
    move(ship,'location',start,stop,heave)
    hull(Diagram(ship,max(start,at(.27)),stop),at)
    if unfurl<stop:rig(ship,unfurl,stop,start)
    water(stage,ship,max(start,at(.72)),stop,leak)
    return stage
