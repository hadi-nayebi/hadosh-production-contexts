"""A reverse trace into the ball, over the hidden-path explanation in B079.5.

The trace runs from one registered surface point through two local maps to
the shared origin of the concept sphere. All three positions live on the
same three-dimensional route in the lesson's changing projection.
"""
from view08 import *
from family08 import bearing, lattice, grid_fade

GROUP='05 • Through the shell'
ENTRY=sphere(-.720,-.205)
P1=V((-.36,.26,.378))
P2=V((.374,-.015,.077))
TURN=V((.714,-.234,-.052))
RETURN=V((.035,-.612,-.155))
# Tangents match across all joins. The last two arcs pass below the maps
# to keep the common origin clearly separated from the two local origins.
SPANS=(
    (ENTRY,V((-.490,-.175,.602)),V((-.603,.26,.465)),P1),
    (P1,V((-.117,.26,.291)),V((.143,-.035,.151)),P2),
    (P2,V((.605,.005,.003)),V((.714,-.036,-.016)),TURN),
    (TURN,V((.714,-.432,-.088)),V((.317,-.612,-.155)),RETURN),
    (RETURN,V((-.247,-.612,-.155)),V((-.301,-.139,-.057)),zero),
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
    hub['path_station']=(j+1)/len(SPANS)
    hub['trace_point']=N*(j+1)
    when=(34.28,35.30)[j]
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
    for o in lattice(label+' | floor',GROUP,hub,X,norm(V((0,.553,-.833))),
                     .351,film(b),film(b+1.03),alpha=.93):
        vis(o,[(film(b),film(40.09+j*.09))])
        grid_fade(o,[(film(t),w) for t,w in [(b,0.),(b+.69,1.),
                           (39.16+j*.14,1.),(40.09+j*.09,0.)]])
    spokes=(
        ((100,.228,-.025),(273,.188,.08),(28,.185,.06),(241,.205,-.052),
         (136,.199,.086),(307,.177,-.090),(66,.173,-.08),(165,.168,-.077)),
        ((90,.228,.07),(254,.247,-.029),(118,.192,-.045),(322,.177,.052),
         (59,.179,-.05),(226,.222,-.081),(288,.195,.067),(198,.184,.037))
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

    # Subdue the thirteen surface opals during the look inside. Their
    # positions are untouched, even when a surface tip passes in front of
    # the returning curve. Resume their original intensity as we leave.
    for row in E['rays']:
        opal=bpy.data.objects['Opal | '+row['id']]
        opacity(opal,[(film(t),v) for t,v in ((33.,1.),(34.46,0.),(39.57,0.),(40.61,1.))])

    # Thin only the foreground points as the camera looks through them.
    # Retain the far hemisphere and rim. Use the existing contraction
    # target so that each dot shrinks in place, keeping its angular ID.
    dots=bpy.data.objects['ATLAS • Surface dots']
    blocks=dots.data.shape_keys.key_blocks
    model=blocks['Points']
    centers=blocks['Only the map']
    opening=dots.shape_key_add(name='Interior • clear sightline',from_mix=False)
    axis=W@rot('Y',-.145)@Z
    points=[]
    for a,b in zip(model.data,centers.data):
        weight=.791*ramp(axis.dot(b.co),.535,.846)
        points.extend(a.co.lerp(b.co,weight))
    opening.data.foreach_set('co',points)
    keys(opening,'value',[(film(t),v) for t,v in
         ((33.,0.),(34.67,1.),(38.84,1.),(40.61,0.))])

    trace=obj('Hidden journey • projection',None,GROUP,patch)
    trace['destination']=root.name
    # The lamp marks the existing center at the exact local zero, before
    # the tracing light arrives. Soft amber reads separately from the two
    # smaller map lamps. Its radius settles back to rest after contact.
    for k,(r,level) in enumerate([(.025,1.),(.032,.33),(.041,.174),(.053,.091),(.067,.038),(.085,.015)]):
        q=dot('Trace origin • '+str(k),GROUP,root,zero,
              boost('#fff3cd' if k==0 else '#ffbd5f',2.45 if k==0 else 1.60),r)
        light(q,36.27,37.43,39.45,40.23,level)
        size(q,[(film(36.27),r*.72),(film(37.45),r*.94),
                (film(37.96),r*1.16),(film(38.55),r)])
    # Keep the inherited point's angular address, size and pulse.
    point=dot('Pale yellow point',GROUP,patch,ENTRY,boost('#ffe779',3.4),.022)
    size(point,[(31.2,0),(32.22,.031),(33.18,.022),(38.78,.017),(40.23,0)])
    vis(point,[(31.2,40.23)])
    pts=[path(span,i/N) for span in SPANS for i in range(N)]+[SPANS[-1][-1]]
    stroke=arc('Projected journey',GROUP,trace,pts,boost('#ffe18e',1.36),.0058)
    curve=stroke.data
    curve.bevel_factor_mapping_end='RESOLUTION'
    for i,q in enumerate(curve.splines[0].points):
        u=i/(len(pts)-1)
        q.radius=1.-.12*u
    light(stroke,33.0,33.61,39.39,40.28)
    # Advance by equal increments of distance along the trace, including
    # its changing depth. The witness point never loses its growing tip.
    lengths=[0.]
    for a,b in zip(pts,pts[1:]):
        lengths.append(lengths[-1]+(b-a).length)
    tip=dot('Trace light',GROUP,trace,ENTRY,boost('#ffedb3',1.9),.0125)
    light(tip,33.0,33.50,37.80,38.04)
    for f in range(33*30,1142):
        t=f/30
        q=lengths[-1]*lift(t,33.04,37.98,.133)
        i=max(0,min(len(lengths)-2,bisect_right(lengths,q)-1))
        k=(q-lengths[i])/(lengths[i+1]-lengths[i])
        key(curve,'bevel_factor_end',film(t),max(.00001,(i+k)/(len(pts)-1)))
        key(tip,'location',film(t),pts[i].lerp(pts[i+1],k))
    for j,p in enumerate([P1,P2]):
        miniature(trace,j,p)
