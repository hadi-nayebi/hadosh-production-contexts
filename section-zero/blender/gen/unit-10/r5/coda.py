"""A dictionary entry reads back the actual projected bearings in the 500-word tree.

Local times are on the R4 scene clock so the central voice conform can
retime the entire graph. The type, highlights and engraving remain native
scene objects. The original camera still orbits the original word sphere.
"""
from math import radians
from mathutils import Quaternion,Vector as V
import json
import gen5 as g
from gen5 import by,scene,X,Y,Z
gold=g.color('ffca73',1.2)
ivory=g.color('fff5df',1.17)
mint=g.color('80ebc3',1.12)
blue=g.color('7cddff',1.13)
ink={'long':mint,'narrow':mint,'move':blue,'boat':gold,'paddle':gold,
     'a':g.color('ace7b5'),'you':g.color('ff9fb4'),'with':g.color('8bbfff'),
     'canoe':g.color('ffe692',1.2)}
end=255.1


def camera():
    # Track to the side along the old local X, keeping R4's slow orbital motion.
    c=scene.camera
    at=lambda k,t:[g.fc(c,k,j).evaluate(g.frame(t)) for j in range(4 if k=='rotation_quaternion' else 3)]
    seq=[]
    for n in range(7167,7654):
        t=n/30
        pos=V(at('location',t))
        q=Quaternion(at('rotation_quaternion',t)).normalized()
        shift=22.8*g.ramp(t,239.72,245.14)-3.2*g.ramp(t,245.14,end)
        seq.append((t,pos+q@X*shift))
    # Keep all existing keys before the coda intact, including their interpolation.
    for i in range(3):
        curve=g.fc(c,'location',i)
        while len(curve.keyframe_points) and curve.keyframe_points[-1].co.x>=g.frame(seq[0][0])-.001:
            curve.keyframe_points.remove(curve.keyframe_points[-1],fast=True)
        for t,pt in seq:
            k=curve.keyframe_points.insert(g.frame(t),pt[i],options={'FAST'})
            k.interpolation='LINEAR'
        curve.update()


def release():
    for o in list(scene.objects):
        if o.name.startswith(('Read definition ','Trace | Return ','Trace | Their common','Trace | Listen ')) or (
            o.name.endswith(('.001','.002')) and ' | Read back ' in o.name and o.type=='FONT'):
            for prop in ('hide_render','hide_viewport'):
                g.clear(o,prop)
                setattr(o,prop,True)
    for part in ('Home','Name house'):
        for role in ('Shade','Text'):
            o=by[role+' | '+part]
            fc=g.fc(o,'color',3)
            if not fc:continue
            a=240.5 if part=='Name house' else 241.03
            v=fc.evaluate(g.frame(a))
            while len(fc.keyframe_points) and fc.keyframe_points[-1].co.x>=g.frame(a)-.001:
                fc.keyframe_points.remove(fc.keyframe_points[-1],fast=True)
            for t,x in ((a,v),(a+.64,0)):
                fc.keyframe_points.insert(g.frame(t),x,options={'FAST'}).interpolation='BEZIER'
            fc.update()


def token(page,name,word,x,y,size,color,env):
    # Keep all pieces on a shared baseline, including ascenders and descenders.
    mesh=by['Text | Meet verbs'].data.copy()
    mesh.name='Lora • '+name
    mesh.body=word
    mesh.align_x='LEFT'
    mesh.align_y='TOP_BASELINE'
    o=g.new('Entry • '+name,mesh,page,(x,y,0),color,env)
    o.scale=(size,)*3
    return o


def print_entry(page):
    # A small, open dictionary column, with the same colours as the graph.
    title=token(page,'headword','canoe',0,0,91,ink['canoe'],[(241.55,0),(242.12,1),(247.5,1),(248.2,.82),(253.36,.82),(254,1),(256,1)])
    g.vec(title,'location',[(241.55,(65,-65,0)),(243.45,(0,0,0))],mode='BEZIER')
    token(page,'part of speech','noun',284,0,44,g.color('bde3dc'),[(242.8,0),(243.34,.92),(256,.92)])
    env=[(242.5,0),(243.26,.92),(256,.92)]
    rule=g.line('Entry • hairline',page,[[(x,-24,0),(y,-24,0)] for x,y in ((1,167),(187,354))],.86,g.color('bf995b'),env)
    g.series(rule.data,'bevel_factor_end',[(242.52,0),(243.55,1)],mode='BEZIER')
    g.line('Entry • compass point',page,[[(177,-20,0),(182,-24,0),(177,-28,0),(172,-24,0),(177,-20,0)]],1.2,gold,env)
    rows=[[('A',0,245.65),('long,',45,245.80),('narrow',153,246.05)],
          [('boat',0,246.29),('you',102,246.54),('move',188,246.66)],
          [('with',0,246.83),('a',104,246.87),('paddle.',140,246.97)]]
    for i,row in enumerate(rows):
        for w,x,t in row:
            name=w.lower().rstrip(',.')
            o=token(page,'sense • '+w,w,x,-96-65*i,60,ivory,
                [(t-.25,0),(t+.20,1),(252.99,1),(253.96,.92),(256,.92)])
            for j in range(3):
                g.series(o,'color',[(t,ivory[j]),(t+.28,ink[name][j]),(t+1,ink[name][j]),
                                    (249.42,ink[name][j]),(250.07,ivory[j]),(251.87,ivory[j]),
                                    (252.16+.08*i,ink[name][j]),(253.63,ink[name][j]),(254.09,ivory[j])],j,'BEZIER')


def trace(root,nodes,word,a,b,wait,back=False):
    path=[]
    n='word:'+word
    while n!='origin':
        path.append(n)
        n=nodes[n]['parent']
    path.reverse()
    pts=[]
    # Spline endpoints are in the different local origins of each word.
    # Bring them to a single coordinate system before measuring arc length.
    inv=root.matrix_world.inverted()
    for n in path:
        edge=by['WS branch • '+n]
        m=inv@edge.parent.matrix_world
        ps=[m@V(p.co[:3]) for p in edge.data.splines[0].points]
        pts.extend(ps)
    pivot=by['WS pivot • word:'+word]
    endpt=inv@pivot.matrix_world.translation
    assert (pts[-1]-endpt).length<1,word
    pts.append(endpt)
    if back:pts.reverse()
    # Resample by length so tracer and bevel stay together over small forks.
    cumulative=[0]
    for p,q in zip(pts,pts[1:]):cumulative.append(cumulative[-1]+(q-p).length)
    step=0;out=[]
    for k in range(161):
        d=k*cumulative[-1]/160
        while step+2<len(pts) and cumulative[step+1]<d:step+=1
        u=(d-cumulative[step])/max(1e-8,cumulative[step+1]-cumulative[step])
        out.append(pts[step].lerp(pts[step+1],u))
    name='Entry • '+('return ' if back else 'read ')+word
    hero=word=='canoe'
    line=g.line(name,root,[out],.185 if hero else .162,ink[word],
                [(a,0),(a+.1,1),(b,1),(b+.18,.68),(wait,.68),(wait+.46,0)])
    g.series(line.data,'bevel_factor_end',[(a,.0001),(b,1)])
    dot=g.dot(name+' • light',root,out[0],.44 if hero else .385,ink[word],[(a,0),(a+.12,1),(b,1),(b+.29,0)])
    g.vec(dot,'location',[(a+(b-a)*k/160,q) for k,q in enumerate(out)])
    if not back:
        env=[(b-.18,0),(b+.1,.98),(wait,.89),(wait+.47,0)]
        # Separate finder traces locate the actual tips without naming every branch.
        flat=g.new(name+' • sight',None,pivot)
        c=flat.constraints.new('COPY_ROTATION');c.target=scene.camera;c.owner_space=c.target_space='WORLD'
        ring=g.line(name+' • sightline',flat,[g.circle(1,n=52)],.095,ink[word],env)
        g.sized(ring,[(b-.21,.34),(b+.2,1.88 if hero else 1.29),(b+.57,1.4 if hero else .94)])
        if word in ('long','narrow','paddle','move','boat'):
            dx,dy={'long':(-62,-19),'narrow':(-79,15),'paddle':(-7,65),'move':(45,-29),'boat':(70,-14)}[word]
            tag=g.label('Entry '+word,pivot,word,39,(dx,dy),ink[word],env)
            sh=by['Shade | Entry '+word]
            sh.data=sh.data.copy();sh.data.offset=.049
    return pivot


def apply():
    g.collection('R5 • Inside a definition')
    saved=scene.frame_current
    root=by['Word Sphere | Common origin']
    nodes=json.loads(root['reference'].as_string())['nodes']
    camera();release()
    scene.frame_set(7450)
    page=g.new('Entry • canoe',None,scene.camera)
    page.scale=(8/g.F,)*3
    page.location=(195*8/g.F,81*8/g.F,-8)
    print_entry(page)
    plate(page)
    trace(root,nodes,'canoe',241.26,242.16,244.96)
    for w,t in [('long',245.94),('narrow',246.21),('boat',246.5),('move',246.9),('paddle',247.25),
                ('a',247.81),('you',248.19),('with',248.6)]:
        trace(root,nodes,w,t-.79,t,249.34)
    recall()
    for i,w in enumerate(['long','narrow','boat','move','paddle','a','you','with']):
        trace(root,nodes,w,251.69+i*.085,253.11+i*.047,253.6,True)
    trace(root,nodes,'canoe',253.3,254.13,255.95)
    scene.frame_set(saved)


def plate(page):
    # Small engraved specimen. A flared Canadian canoe with wood sheers,
    # two thwarts, seated gunwales and a moving paddle. It is staged over the
    # entry so its long, narrow plan can be read against the verbal definition.
    base=g.new('Canoe • engraving',None,page,(177,118,0))
    poses=[]
    for j in range(161):
        t=241.72+j/12
        angle=16+20*g.ramp(t,244.52,246.35)-11*g.ramp(t,246.35,249.14)
        yaw=13-24*g.ramp(t,242.22,251.22)
        poses.append((t,Quaternion(Y,radians(yaw))@Quaternion(X,radians(angle))))
    g.vec(base,'rotation_quaternion',poses)
    def line(name,paths,r,c,start=242.52,stop=243.89,alpha=1.,mount=base):
        o=g.line('Canoe • '+name,mount,paths,r,c,[(start,0),(start+.28,alpha),(256,alpha)])
        g.series(o.data,'bevel_factor_end',[(start,.0001),(stop,1)],mode='BEZIER')
    def hull(t,h=1.,side=1):
        above=abs(t)
        free=above**7
        return (-165*t*(1-.124*(1-h)), -.5-18*(1-h)+22*free*h+4*above**3,
                side*32*(1-t*t)*(.68+.32*h))
    def edge(k,side):return [hull(i/40,k,side) for i in range(-40,41)]
    def band(t):return [hull(t,1,-1),hull(t,1,1)]
    line('far inwale',[edge(1,-1)],1.28,g.color('62b7ab'),242.39,243.52,.88)
    line('keel',[edge(0,1)],1.21,gold,242.5,243.86)
    line('rising ends',[[hull(t,j*.05,1) for j in range(21)] for t in (-1,1)],1.51,ivory,243.1,243.74)
    line('ribs',[[hull(t*.1,j*.25,1) for j in range(5)] for t in range(-9,10)],.63,g.color('5eaaa8'),243.33,244.52,.72)
    line('planking',[edge(.33,1),edge(.67,1)],.65,mint,242.83,244.41,.76)
    line('thwarts',[band(t) for t in (-.34,.34)],1.51,ivory,243.56,244.18)
    line('seats',[band(t) for t in (-.62,-.57,.57,.62)],1.32,gold,243.8,244.37,.86)
    line('sheer',[edge(1,1)],1.52,ivory,242.49,243.72)
    line('rub rail',[edge(.85,1)],.85,gold,243.04,244.02)
    paddle=g.new('Canoe • paddle',None,base,(52,7,39))
    line('shaft',[[(-57,0,0),(38,0,0)]],1.68,gold,246.04,246.63,1.,paddle)
    line('grip',[[(-57,4,0),(-57,-4,0)]],2,ivory,246.28,246.54,1.,paddle)
    blade=[(26,0,0),(33,5,0),(43,7,0),(64,8,0),(71,6,0),(73,0,0)]
    line('blade',[blade+[(x,-y,z) for x,y,z in blade[::-1]]],1.48,ivory,246.42,246.99,1.,paddle)
    line('flute',[[(38,0,0),(67,0,0)]],1.1,gold,246.72,247.18,1.,paddle)
    g.vec(paddle,'rotation_quaternion',[(t,Quaternion(Z,radians(ang))) for t,ang in
          [(246,-4),(247.31,-42),(248.08,-29),(249.52,-36),(251.22,-31),(254.32,-37)]],mode='BEZIER')


def recall():
    # Lift the suffix from boat itself. The basis is local to its tip and
    # copies the camera heading, as do the sphere's other optical labels.
    pivot=by['WS pivot • word:boat']
    basis=g.new('Entry • suffix origin',None,pivot)
    c=basis.constraints.new('COPY_ROTATION')
    c.target=scene.camera;c.owner_space=c.target_space='WORLD'
    stem=g.fade(249.84,250.16,251.73,252.12)
    tail=g.fade(250.22,250.55,251.73,252.12)
    cyan=g.color('3ff2ff',1.2)
    g.label('Entry • stem',pivot,'boat',43,(68,-3),gold,stem)
    g.line('Entry • suffix foot',basis,[g.circle(1,n=52)],.1,gold,stem)
    tip=g.link('Entry • lifted ending',basis,(1.66,8.98,0),cyan,tail,250.22,250.94,.147,(.83,4.49,0))[0]
    g.label('Entry • suffix',tip,'ness',42,(57,0),cyan,g.fade(250.54,250.98,251.73,252.12))
