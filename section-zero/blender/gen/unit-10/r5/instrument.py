"""Direction • Brass armillary slide.

The axle is the word direction and local +Z is aft. The pearl is
seated on the axle and a calibrated index rotates around it. Open
meridians leave room for the secondary arrow to grow from the pearl.
"""
from math import sin, cos, pi, ceil, tau
from mathutils import Quaternion, Vector as V
import gen5 as g

class Dial:
    """Parts drawn as beveled spatial splines in millimetres."""
    def __init__(self, base, start, stop):
        self.stop = stop
        self.start = start
        self.root = base

    def path(self, name, paths, radius, ink, holder=None, opacity=1):
        a, b = self.start, self.stop
        o = g.line('Transit • '+name, holder or self.root, paths, radius*.001,
                   g.color(ink), g.fade(a, a+1, b-1, b, opacity))
        o.data.resolution_u = 6
        o.data.bevel_resolution = 3
        o.data.use_fill_caps = True
        return o

    def rotor(self, name, period, angle):
        mount = g.new('Transit • '+name, None, self.root)
        mount['period_seconds'] = period
        start, stop = self.start, self.stop
        n = ceil((stop-start) * 8)
        keys=[]
        for j in range(n+1):
            sec = (stop-start)*j/n
            phase = pi * (sec/period + angle/360)
            keys.append((start+sec, Quaternion((cos(phase), 0., 0., sin(phase)))))
        g.vec(mount, 'rotation_quaternion', keys)
        return mount

def point(r,b,z):
    return V((r*.001*cos(b*pi/180), r*.001*sin(b*pi/180), z*.001))

def arc(r,z,a=0,b=360,n=None):
    n = n or max(6,ceil(abs(b-a)/4))
    return [point(r,a+(b-a)*i/n,z) for i in range(n+1)]

def arm(pts):
    p,q,r,s=pts
    return [(1-u)**3*p+3*(1-u)**2*u*q+3*(1-u)*u*u*r+u**3*s
            for u in (i/32 for i in range(33))]

def build(parent, t0, t1):
    """Fit to a moving parent whose Z axis coincides with the bearing."""
    d=Dial(parent,t0,t1)
    base=g.new('Transit • fixed brass cradle',None,parent)
    base['principle']='Z on the bearing. +Y open for the suffix.'
    d.root=base
    gold='f4c576';cream='fff2bc';brass='af692c';dark='09232d'
    enamel='105054';glass='5be8d3';ice='cbfff7'
    # Twin ceramic sleeves, sprung between a brass ferrule and the bearing.
    rings=[-435,404]
    d.path('end bushings',[arc(36,z) for z in rings],20,dark)
    d.path('turned rims',[arc(49,z+17) for z in rings],6,gold)
    d.path('inner trim',[arc(34,z+18) for z in rings],4.1,cream)
    d.path('rims • glints',[arc(47,z+22,31,153) for z in rings],3,cream)
    d.path('fore and aft • throat',[arc(40,z-18) for z in rings],10,'417876')
    d.path('bushing • crowns',[arc(43,z-36) for z in rings],5,brass)
    d.path('bushing • sole',[arc(36,z-46) for z in rings],4,gold)
    d.path('housing',[arc(144,-25)],23,enamel)
    d.path('back flange',[arc(153,-48)],7,brass)
    d.path('flange • sunward',[arc(154,-45,3,188)],6,gold)
    d.path('bezel edge',[arc(161,-9)],6,gold)
    d.path('bezel • chamfer',[arc(162,-5,18,154)],3,cream)
    d.path('bezel inlay',[arc(119,-12)],4,brass)
    # Paired, sprung meridians support the dial, opening up for the suffix.
    def arms(a,c,axis):
        return [arm([point(41,h,a),point(135,h,a*.80),
                     point(154,h,a*.51),point(156,h,c)])
                for h in axis]
    fore=arms(-446,-44,(65,247))
    aft=arms(408,-15,(65,247))
    d.path('aft meridian • south',[aft[1]],5.3,'dda051')
    d.path('fore meridians',fore,5,'c88343')
    d.path('aft meridians',[aft[0]],5.3,gold)
    # Fifteen-degree divisions. All are children of a single rigid rotor.
    mark=d.rotor('graduated track',5.25,20)
    d.path('index • face',[arc(139,-5)],17,dark,mark)
    d.path('index • divisions',[[point(151,a,15),point(134,a,15)]
        for a in range(0,360,15) if a%45],2.5,'ffd88a',mark)
    d.path('index • quarter winds',[[point(151,a,15),point(123,a,15)]
        for a in range(0,360,45)],4,cream,mark)
    d.path('index • sweep',[arc(108,10,-30,31)],6,glass,mark)
    finger=[point(r,a,12) for r,a in ((109,-7),(83,0),(109,7),(109,-7))]
    d.path('index • pointer',[finger],6,ice,mark)
    d.path('opposite sector',[arc(108,12,167,193)],6,'fff3bb',mark)
    # The index moves inside two raised bezels.
    d.path('index • inner brass', [arc(121,14)],2.4,'d78f4c',mark)
    d.path('second hand • weight', [[point(108,180,12),point(87,180,12)]],5,gold,mark)
    # A pearl sits exactly on the axis.
    d.path('pearl • halo',[arc(42,0)],21,'ffd483',opacity=.05)
    g.dot('Transit • setting',base,g.zero,.048,g.color('215755'),g.fade(t0,t0+1,t1-1,t1))
    d.path('pearl • gold seat',[arc(45,36)],5.2,gold)
    g.dot('Transit • luminous pearl',base,V((0,0,.021)),.038,g.color('ffedb8'),g.fade(t0,t0+1,t1-1,t1))
    return base
