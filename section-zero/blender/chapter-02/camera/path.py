"""Continuous world rail. Frame addresses are inclusive and chapter-relative.

Every gesture contributes to the same world position, orientation, optical
length and shift channels. No frames or poses are loaded from a movie.
"""
import math
from bisect import bisect_right
from math import cos, sin, radians, pi
from mathutils import Vector as V, Matrix, Quaternion
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))


def clamp(s):
    return min(1.,max(0.,s))


def smooth(s):
    s=clamp(s)
    return s*s*(3-2*s)


def ramp(t,a,b):
    return smooth((t-a)/(b-a))


def blend(a,b,w):
    return a+(b-a)*w


def soft(t):
    t=clamp(t)
    return t*t*t*(10+t*(-15+t*6))


def rot(axis,r):
    return Matrix.Rotation(r,3,axis)


def orbit(az,el):
    a,e=radians(az),radians(el)
    return V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))


def projected(direction,v):
    right=Z.cross(direction).normalized()
    return V((right.dot(v),direction.cross(right).dot(v)))


def sinc(x):
    return sin(x)/x if abs(x)>1.e-7 else 1.


def hermite(rows,t,weighted=True):
    """Monotone cubic interpolation for orbit, bank and physical depth."""
    if t<=rows[0][0]:
        return rows[0][1:]
    if t>=rows[-1][0]:
        return rows[-1][1:]
    i=bisect_right([r[0] for r in rows],t)-1
    def tangent(k,j):
        if k in (0,len(rows)-1):
            return 0.
        a,b,c=rows[k-1:k+2]
        l,r=b[0]-a[0],c[0]-b[0]
        s,w=(b[j]-a[j])/l,(c[j]-b[j])/r
        if s*w<=0:
            return 0.
        if weighted:
            return 3*(l+r)/((2*r+l)/s+(2*l+r)/w)
        return 2*s*w/(s+w)
    a,b=rows[i:i+2]
    dt=b[0]-a[0]
    f=(t-a[0])/dt
    return [blend(a[j],b[j],smooth(f))+dt*f*(1-f)*((1-f)*tangent(i,j)-f*tangent(i+1,j))
            for j in range(1,len(a))]


def follow(track,c,world):
    """Keep fleet fixed. Solve the eye, focal length and sensor shift together.

    The small step stays legible as the difference is copied to the common
    origin. The turn uses parallel transport plus a separately timed roll.
    """
    O,D,common,H,step,R=world.local, world.bearing, world.common, world.house_axis,world.step,world.radius
    K=1280*35/36
    A=orbit(c['comparison_azimuth'],c['comparison_elevation'])
    start=V(c['map_center'])
    hub=V(c['comparison_origin'])
    width=c['comparison_width']
    side_distance=c['comparison_lens_distance']
    side_focal=width*(side_distance-R*A.dot(D))/(R*projected(A,D).length)
    target_length=side_focal*R*projected(A,H).length/(side_distance-R*A.dot(H))
    front_distance=c['map_distance']
    axis=projected(A,D).normalized()
    screen=V((axis.x,-axis.y))
    deadline=c['turn_start']
    launch,land=c['copy_window']
    focal_start=c['reveal_start']
    low,rest=c['local_focus']
    def separation(f):
        t=clamp((f-focal_start)/(land-focal_start))
        return width*(smooth(t)+c['early_share']*(t*(1-t))**2)
    def level(delta):
        r=D.xy.length
        p=r*cos(delta)
        pitch=math.atan2(D.z,p)-math.asin((axis.y/axis.x)*r*sin(delta)/math.hypot(D.z,p))
        yaw=math.atan2(D.x,-D.y)-delta
        return orbit(math.degrees(yaw),math.degrees(pitch))
    def face(n):
        return n.to_track_quat('Z','Y')
    def point(f,eye,q,k,center):
        track.add(f,eye,q,k*36/1280,(640-center.x)/1280,(center.y-360)/1280)

    entry=track.last_position()
    eye_distance=(entry-O).length
    inspect=c['fleet_read']
    enter,settle,hold,reset=(inspect[k] for k in ('enter','settle','hold','reset'))
    first,end=c['arrival']
    keys=sorted(set(range(first,end+1,3))|{end}|set(range(enter,reset+1))|{low})
    for f in keys:
        g=soft((f-enter)/(settle-enter))*soft((reset-f)/(reset-hold))
        if g:
            yaw=math.degrees(math.atan2(D.x,-D.y))
            pitch=math.degrees(math.asin(D.z))
            n=orbit(blend(yaw,inspect['azimuth'],g),blend(pitch,inspect['elevation'],g))
            center=start.lerp(V(inspect['center']),g)
            d=blend(front_distance,inspect['distance'],g)
        else:
            t=ramp(f,first,end)
            d=blend(eye_distance,front_distance,t)
            n=D
            center=V((640,360)).lerp(start,t)
        point(f,O+n*d,face(n),K,center)

    initial=K*projected(D,H).length*step/(front_distance-step*D.dot(H))
    for f in range(low+1,land):
        focus=ramp(f,low,rest)
        d=(front_distance+R)*(side_distance/(front_distance+R))**focus
        q=world.progress(f)
        base=D*(R*(1-q))
        tip=base+H*(step+(R-step)*q)
        length=blend(initial,c['local_step_pixels'],focus)+(target_length-c['local_step_pixels'])*ramp(f,launch,land)
        gap=separation(f)
        lo,hi=0.,pi/2
        for _ in range(25):
            delta=(lo+hi)*.5
            n=level(delta) if gap else D
            def project(pt):
                return projected(n,pt)/(d-n.dot(pt))
            k=length/(project(tip)-project(base)).length
            if not gap:
                break
            if k*project(D*R).length<gap:
                lo=delta
            else:
                hi=delta
        x=min(1.,gap/separation(launch))
        center=start.lerp(hub+screen*width,x+x*x*(1-x))-screen*gap
        point(f,common+n*d,face(n),k,center)
    for f in (land,deadline):
        point(f,common+A*side_distance,face(A),side_focal,hub)

    B=orbit(*c['landing_reference'][:2])
    final=B.rotation_difference(H)@face(B)
    arrive=A.rotation_difference(H)@face(A)
    settle_rotation=arrive.inverted()@final
    if settle_rotation.w<0:
        settle_rotation.negate()
    def turn(t,roll):
        if t>=1:
            return final.copy()
        return Quaternion().slerp(A.rotation_difference(H),t)@face(A)@Quaternion().slerp(settle_rotation,smooth(roll))
    angle=A.angle(H)
    scale0=side_focal/(side_distance-R*A.dot(H))
    initial=scale0*sinc(angle)
    old=face(A).inverted()@H
    first_point=hub+V((old.x,-old.y))*(R*scale0)
    first,last,lag=c['settle_turn']
    finish,end=c['turn_end']
    for f in range(deadline+1,end+1):
        u=ramp(f,deadline,finish)
        w=clamp((f-deadline)/(end-deadline))
        w=w**2.4*(3.4-2.4*w)
        g=1+(K/c['landing_distance']/initial-1)*w
        t=roll=1-(1-u)/g
        if first<f<last:
            p=(f-first)/(last-first)
            shoulder=1-2*p
            t-=lag*(4*p*(1-p))**3*(1+.35*shoulder+1.125*shoulder**2)
            g=(1-u)/(1-t)
        q=turn(t,roll)
        n=q@Z
        scale=scale0*sinc(angle)*g/sinc(angle*(1-t))
        k=side_focal*(1-u)+K*u
        d=R*n.dot(H)+k/scale
        desired=first_point.lerp(V((640,360)),u)
        h=q.inverted()@H
        position=desired-V((h.x,-h.y))*(R*scale)
        point(f,common+n*d,q,k,position if f<finish else V((640,360)))


def expand(track,c,world):
    """Tilt about the dwelling plane and circle back to the shared origin."""
    base,house=world.common,world.house
    entry=track.last_position()
    Q=track.last_rotation().to_matrix().to_quaternion()
    begin=Q@rot('Z',radians(22)).to_quaternion()@rot('X',radians(72)).to_quaternion()
    end=Matrix(c['poles']).to_quaternion()
    def hinge(w):
        return Q@rot('Z',radians(-19*w)).to_quaternion()@rot('X',radians(62*w)).to_quaternion()
    for f,phase in c['progress']:
        if c['tilt'][0]>f:
            p,q,lens,y=entry,Q,35.,0.
        elif phase<=c['release']:
            w=ramp(f,*c['tilt'])
            d=blend((entry-house).length,.202,w)
            q=hinge(w)
            p,lens,y=house+q@V((0,0,d)),35.,0.
        else:
            t=(phase-1)/30
            turn,depth,local,lens,y=hermite(c['arc'],t,weighted=False)
            q=begin.slerp(end,turn)
            if t<35.2:
                q=hinge(1.).slerp(q,ramp(t,29.25,35.2))
            p=base+(house-base)*local+q@V((0,0,depth))
        track.add(f,p,q,lens,0.,y/1280,mode='L')


def fly(track,c,world):
    """Survey the single concept sphere, bank over the surface, then retreat."""
    A=Matrix(c['map_basis']).to_quaternion().to_matrix()
    W=A@rot('Y',c['patch_angle'])
    O,R=world.common,world.radius
    entry=track.last_position()
    initial=track.last_rotation().to_matrix().to_quaternion().to_matrix()
    def point(f,p,Q,l=35.,mode='B'):
        track.add(f,O+p*R,Q.to_quaternion(),l,0.,0.,mode)
    for f in c['settled']:
        point(f,(entry-O)/R,initial,c['lens'],mode='B')
    Q=initial@rot('Y',.018)
    point(c['rise'],Q@Z*6.414,Q,c['lens'],mode='B')
    Q=A@rot('Y',.103)
    point(c['widen'],Q@Z*5.68,Q,40.8,mode='B')
    for t,a,d,s in c['approach']:
        Q=A@rot('Y',a)
        p=Q@(Z*d+X*s)
        point(t,p,Q)

    flight=c['flight']
    def surface(f):
        u,v,h,p,b,l=hermite(flight,f)
        Q=W@rot('Y',u)@rot('X',-v)
        return Q@(Z*(1+h)),Q@rot('X',radians(90-p))@rot('Z',radians(b)),l
    start,first=c['approach'][-1][0],flight[0][0]
    p1,Q1,_=surface(first)
    for f in range(start+2,first,2):
        s=ramp(f,start,first)
        point(f,p.lerp(p1,s),Q.to_quaternion().slerp(Q1.to_quaternion(),s).to_matrix())
    k=c['reveal']
    stop=k['hold'][0]
    for f in sorted(set(range(first,stop,3))|{row[0] for row in flight if row[0]<stop}):
        point(f,*surface(f))
    def lift(f):
        part=.216
        a,b=k['motion_orbit']
        v=clamp((f-a)/(b-a))
        def shoulder(x):
            return (x-part/pi*sin(x*pi/part))*.5/(1.-part)
        if v<part:
            return shoulder(v)
        if v>1.-part:
            return 1.-shoulder(1-v)
        return (v-.5*part)/(1-part)
    def retreat(t):
        a=lift(t)
        b=ramp(t,*k['motion_return'])
        d0,d1,d2=k['local_depth'],k['side_depth'],k['finish_depth']
        log_distance=blend(math.log(d0),math.log(d1),ramp(t,*k['motion_orbit']))
        d=math.exp(blend(log_distance,math.log(d2),b))
        az=blend(-90.*a,k['finish_azimuth'],b)
        Q=A@rot('Z',radians(k['finish_cone']*b))@rot('Y',radians(az))@rot('Z',radians(k['finish_roll']*b))
        optical=1280*35/36
        grow=ramp(t,k['origin_start'],k['motion_orbit'][1])
        reach=c['reach']*((math.exp(log_distance)/d1)*grow/(.30+.70*grow))
        v=Q.transposed()@(-reach*(A@Z))
        x=640-optical*v.x/(2*d-v.z)
        y=360+optical*v.y/(2*d-v.z)
        if b>0:
            side=optical*c['reach']/(2.*d1)
            x=blend(640+side,k['finish_centroid'][0],b)
            tail_x=blend(640-side,k['finish_origin_x'],b)
            d=(optical*v.x+(tail_x-640)*v.z)/(tail_x-x)
            y=blend(360+optical*v.y/(2*d-v.z),k['finish_centroid'][1],b)
        return Q@V(((640-x)*d/optical,(y-360)*d/optical,d)),Q
    landmarks={f for name in ('hold','orbit','side','return') for f in k[name]}
    for f in sorted(set(range(stop,c['end']+1,2))|landmarks|{c['end']}):
        point(f,*retreat(f))
