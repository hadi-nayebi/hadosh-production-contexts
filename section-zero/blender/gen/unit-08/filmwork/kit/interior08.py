"""A reverse trace into the ball, over the hidden-path explanation in B079.5.

The two origins are actual points of this three-dimensional trace. It is
an illustrative route in the lesson's changing view. Neither the chart's
center nor the last visible point is claimed as an origin of the path.
"""
from view08 import *
from family08 import bearing, lattice, grid_fade

GROUP='05 • Through the shell'
ENTRY=sphere(-.720,-.205)
P1=V((-.272,.210,.378))
P2=V((.26,-.096,.077))
# Shared control tangents preserve the direction through the two local maps.
SPANS=(
    (ENTRY,V((-.48,-.17,.602)),V((-.531,.21,.465)),P1),
    (P1,V((-.013,.21,.291)),V((.032,-.096,.161)),P2),
    (P2,V((.488,-.096,-.007)),V((.510,.283,-.113)),V((.737,.299,-.210))),
)
N=48

def path(span,s):
    a,b,c,d=span
    h=1.-s
    return a*h**3 + b*(3.*s*h*h) + c*(3.*s*s*h) + d*s**3

def light(o,start,up,hold,finish,alpha=1.):
    vis(o,[(film(start),film(finish))])
    opacity(o,[(film(t),v) for t,v in [(start,0.),(up,alpha),(hold,alpha),(finish,0.)]])

def miniature(trace,j,position):
    hub=obj('Interior map | '+str(j+1),None,GROUP,trace,position)
    hub['path_station']=(j+1)/3.
    hub['trace_point']=N*(j+1)
    when=(34.50,35.48)[j]
    # The same warm lamp marks each change of reference. Avoid noisy
    # scattering through the shell by using nested world-space profiles.
    for k,(r,alpha) in enumerate([(.016,1.),(.021,.33),(.030,.135),(.044,.055)]):
        q=dot('Interior lamp '+str(j+1)+' • '+str(k),GROUP,hub,zero,
              boost(tones['house'],2.4 if k==0 else 1.4),r)
        light(q,when-.09,when+.22,39.40-j*.21,40.19-j*.15,alpha)

    # Level grids open first. The selected bearings grow in opposed pairs
    # so the eye stays on the lamp. Leave space for both halves of the trace.
    label='Interior '+str(j+1)
    b=(35.17,36.42)[j]
    for o in lattice(label+' | floor',GROUP,hub,X,norm(V((0,.495,-.866))),
                     .249,film(b),film(b+1.03),alpha=.84):
        vis(o,[(film(b),film(40.09+j*.09))])
        grid_fade(o,[(film(t),w) for t,w in [(b,0.),(b+.69,1.),
                           (39.16+j*.14,1.),(40.09+j*.09,0.)]])
    spokes=(
        ((100,.228,-.025),(273,.188,.08),(28,.185,.06),(241,.205,-.052),
         (136,.199,.086),(307,.177,-.090),(66,.173,-.08),(165,.168,-.077)),
        ((90,.228,.07),(256,.247,-.029),(118,.192,-.045),(335,.206,.062),
         (59,.179,-.05),(219,.222,-.081),(293,.179,.067),(191,.184,.037))
    )[j]
    palette=('size','patrol','sport','transport','stone','age','speed','wood')
    for i,(az,length,dz) in enumerate(spokes):
        u=radians(az)
        end=V((length*cos(u),length*sin(u),dz))*1.14
        c=tones[palette[i]]
        start=b+.31+.116*(i//2)
        for o in bearing(label+' | '+palette[i],GROUP,hub,end,boost(c,1.05),.00420,
                         film(start),film(start+1.08),normal=norm(V((.64,.45 if j==0 else -.45,.66))),bend=.265):
            light(o,start,start+.46,39.28+j*.14,40.02+j*.14)

def make():
    # Gently hold the original point field back until both maps have opened.
    # A separate gain leaves the surrounding sphere animation undisturbed.
    props(root,'Interior contrast',[(film(t),v) for t,v in
           ((33.,1.),(33.95,.63),(37.35,.79),(38.70,.18),(39.26,.153),(40.66,1.))])
    nodes=bpy.data.materials['Opal • Point clusters'].node_tree
    field=next(node for node in nodes.nodes if node.type=='EMISSION')
    gain=nodes.animation_data.drivers.find(field.inputs[1].path_from_id('default_value')).driver
    extra=gain.variables.new()
    extra.name='inside'
    extra.targets[0].id=root
    extra.targets[0].data_path='["Interior contrast"]'
    gain.expression='u*inside'

    trace=obj('Hidden journey • projection',None,GROUP,patch)
    trace['visible_path_only']=True
    # Keep the inherited point's angular address, size and pulse.
    point=dot('Pale yellow point',GROUP,patch,ENTRY,boost('#ffe779',3.4),.022)
    size(point,[(31.2,0),(32.22,.031),(33.18,.022),(38.78,.017),(40.23,0)])
    vis(point,[(31.2,40.23)])
    pts=[path(span,i/N) for span in SPANS for i in range(N)]+[SPANS[-1][-1]]
    stroke=arc('Projected journey',GROUP,trace,pts,boost('#ffe18e',1.36),.0058)
    curve=stroke.data
    curve.bevel_factor_mapping_end='RESOLUTION'
    for i,q in enumerate(curve.splines[0].points):
        u=i/(3*N)
        q.radius=(1.-.24*u)*(1.-.99*ramp(u,.82,1.))
    light(stroke,33.0,33.61,39.39,40.28)
    # Advance by equal increments of distance along the trace, including
    # its changing depth. The witness point never loses its growing tip.
    lengths=[0.]
    for a,b in zip(pts,pts[1:]):
        lengths.append(lengths[-1]+(b-a).length)
    tip=dot('Trace light',GROUP,trace,ENTRY,boost('#ffedb3',1.9),.0125)
    light(tip,33.0,33.50,36.10,36.82)
    for f in range(33*30,1111):
        t=f/30
        q=lengths[-1]*lift(t,33.04,36.89,.164)
        i=max(0,min(len(lengths)-2,bisect_right(lengths,q)-1))
        k=(q-lengths[i])/(lengths[i+1]-lengths[i])
        key(curve,'bevel_factor_end',film(t),max(.00001,(i+k)/(len(pts)-1)))
        key(tip,'location',film(t),pts[i].lerp(pts[i+1],k))
    for j,p in enumerate([P1,P2]):
        miniature(trace,j,p)
