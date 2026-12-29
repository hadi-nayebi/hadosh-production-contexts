"""Direction 10 • naming the mean, then discovering the two pieces of its name.

All positions are expressed in the inherited course frame. The first camera
sample, measured bearings and origin belong to the preceding English shot.
A single continuous move brings us to the physical chart, lifts the fleet
off the surface, then looks along the original bearing at its two endpoints.
"""
import bpy
from math import sin, cos, pi, sqrt, asin, exp, log
from mathutils import Vector as V, Quaternion
import gen5 as g
from gen5 import by,scene,frame,series,vec,zero,Y,Z,ramp,hermite,heading,eye,new,fade,color

L = 32.428406
BOAT = 28.66
SKIN = 28.30
NESS = .620
GOLD = color('ffda82',1.38)
TURQ = g.sea
PREFIX='Prologue • '
# Lateral, depth and height on the local tangent. The long hulls sit in
# the back row, two small paddling boats frame the near-left arc.
FLEET = [
 ('canoe', -1.294, .084, .267, '88c4ff', 2.87),
 ('kayak', -1.057,-.487, .748, '62edda', 3.75),
 ('houseboat', 1.177,-.247,.266,'ffcd85',4.59),
 ('longship',-.682,-.906,.910,'98d888',5.31),
 ('coracle', -.645,.670,-.474,'efb680',6.07),
 ('runabout',-1.002,.326,-.403,'e795b8',5.88),
 ('speedboat',.903,-.807,.518,'7eb8ff',5.52),
 ('galleon',.295,-1.416,.379,'d99e8f',6.36),
 ('yacht',.966,.086,-.112,'55cbcb',6.14),
 ('hovercraft',.929,.390,-.396,'74addf',5.17),
 ('cutter',.583,.658,-.509,'87d793',5.68),
 ('carrack',-.357,.830,-.631,'af9de1',6.23),
 ('trireme',.222,.948,-.387,'c7ae82',6.28)
]
# Time, projected seat (px), depth, then yaw/pitch/roll.
# From the coast the view turns to resolve two long, near-coincident shafts.
RAIL=[
 (2.18,505,195,6.0,-100, 0,-92),
 (3.17,578,269,5.8,-90,0,-91),
 (4.11,611,285,5.9,-81,0,-89),
 (5.70,614,305,6.1,-77,-1,-89),
 (7.23,634,328,6.28,-75,1,-87),
 (8.23,631,330,6.44,-74,2,-85),
 (10.42,659,165,8.04,-73,4,-81),
 (12.5,693,161,9.47,-68,6,-76),
 (14.3,751,167,9.62,-64,7,-67),
 (16.9,872,199,9.40,-57,5,-51),
 (19.4,940,269,8.66,-46,2,-32),
 (22.7,939,380,7.73,-36,-2,-14),
 (25.3,924,441,6.70,-28,-3,-6),
 (28.3,905,475,5.89,-24,-4,-2),
 (30.3,914,485,5.21,-20,-4.5,0),
 (31.3,927,486,5.08,-18.8,-4.77,0),
 (36.,937,485,5.,-18,-5,0)
]

def quiet(o):
    for k in ('hide_render','hide_viewport'):
        series(o,k,[(0,1),(36,1)],mode='CONSTANT',keep=True)

def full_surface(root):
    # The R4 plot retained only one hemisphere. Fill the missing samples in
    # the original six swatches, distributed over the complete English sphere.
    import random
    rng=random.Random(228031)
    groups=[([],[]) for _ in range(6)]
    phi=pi*(3-sqrt(5))
    for i in range(11520):
        u=phi*i+rng.uniform(-.009,.009);v=asin(1-2*(i+.5)/11520.)
        d=V((sin(u)*cos(v),sin(v),cos(u)*cos(v)))
        k=round(3*sin(4*d.x+2*d.y)+1.5*sin(5*d.z-2*d.y)+sin(7*d.y)+.14*rng.gauss(0,1))%6
        radius=.00168+.0030*rng.random()**3
        vv,ff=groups[k];a=len(vv)
        vx=d.orthogonal().normalized()*radius;vy=d.cross(vx)
        vv.extend(d*1.001+vx*cos(j*pi/3)+vy*sin(j*pi/3) for j in range(6))
        ff.append(tuple(range(a,a+6)))
    total=0
    for k,tint in enumerate(['#ffe6a0','#bde5ff','#62edda','#ef98ce','#f7ebcb','#bda9fa']):
        o=by['Surface tips | '+tint]
        mesh=bpy.data.meshes.new('Complete surface • '+tint)
        verts,faces=groups[k]
        total+=len(faces)
        mesh.from_pydata(verts,[],faces);mesh.update()
        mesh.materials.append(o.data.materials[0])
        o.data=mesh
        g.alpha(o,[(2.08,0),(2.66,.68),(3.07,.64),(3.77,.134),(4.37,0)])
    assert total==11520
    root['charted_sites']=total

def set_weight(o,keys):
    series(o,'color',keys,3,mode='BEZIER',keep=True)

def track(o,motion,keep=True):
    for j,p in enumerate(('location','rotation_quaternion','scale')):
        if motion[0][j+1] is None:continue
        seq=[]
        for row in motion:
            v=row[j+1]
            if j==1 and seq and v.dot(seq[-1][1])<0:v=-v
            seq.append((row[0],v))
        vec(o,p,seq,keep=keep)

def tint_font(tag,rows,px,alpha):
    for part in ('Text','Shade'):
        o=by[part+' | '+tag]
        dx,dy=(.8,-1.4) if part=='Shade' else (0.,0.)
        vec(o,'location',[(t,((x+dx)/px,(y+dy)/px,-.018 if part=='Shade' else 0.)) for t,x,y in rows],mode='BEZIER',keep=True)
        f=.86 if part=='Shade' else 1.
        set_weight(o,[(t,v*f) for t,v in alpha])

def local_family(road):
    fleet=new(PREFIX+'boat family',None,road,Z*BOAT)
    # Spin the thirteen bearings onto the same local plane that rides the
    # curvature of the English surface. The family keeps its handedness.
    gr=g.grid(fleet,'Fleet over the English surface',g.heading(-4,0,17),3.19,40,.82,1.11)
    gr.name=PREFIX+'grid'
    series(gr,'["grid_alpha"]',[(3.18,0),(4.45,1),(8.7,.92),(12,.68),(16,.54),(23,.25),(28,.14),(31,.23),(36,.43),(38,.43),(40,0)],mode='BEZIER')
    for n,(r,weight) in enumerate([(.031,1),(.048,.38),(.081,.135),(.133,.043)]):
        g.dot(PREFIX+'lamp '+str(n),fleet,zero,r,g.white if not n else GOLD,fade(2.85,3.29,38,40,weight))
    # The local origin is the mean of exactly these thirteen endpoints.
    assert len({item[0] for item in FLEET})==len(FLEET)==13
    samples=[V((-depth,-x,z)) for _,x,depth,z,*_ in FLEET]
    center=sum(samples,V())/len(samples)
    tips=[p-center for p in samples]
    assert sum(tips,V()).length < .00001
    for index,(name,_,_,_,tint,begin) in enumerate(FLEET):
        pos=tips[index]
        focus=index<3
        rgb=color(tint,1.2 if focus else .92)
        r=.0115 if focus else .0083
        env=[(begin,0),(begin+.39,1 if focus else .85),(7.48,1 if focus else .85),
             (9.35,.46),(11,.46),(16,.31),(20,.185),(27,.052),(30,.079),(36,.37),(38,.37),(40,0)]
        shaft,head,path=g.pathobj(PREFIX+name,fleet,pos,rgb,env,begin,begin+(.57 if index==0 else .67 if focus else .76),r,bend=(0,0,.345 if pos.z>0 else .180))
        shaft['direction']=name
        tag=new(PREFIX+'tip | '+name,None,fleet,pos)
        if focus:
            xy={'canoe':(-80,5),'kayak':(-18,50),'houseboat':(114,2)}[name]
            g.label('Prologue '+name,tag,name,48,xy,color(tint,1.36),fade(begin+.095,begin+.519,8.25+.05*index,9.01+.05*index))
        # The returning wave follows the actual geometry of each branch.
        pts=path+[pos]
        start=6.95+.022*((7*index)%13);stop=8.35+.014*index
        glow=g.line(PREFIX+'return '+name,fleet,[pts],r*1.13,GOLD,fade(start,start+.4,stop,stop+.42,.85))
        series(glow.data,'bevel_factor_end',[(start,1),(stop,0)],mode='BEZIER')
        ring=g.dot(PREFIX+'trace '+name,fleet,pos,r*1.44,g.white,fade(start,start+.22,stop-.07,stop+.1,.91))
        movement=[]
        for j in range(31):
            u=(1-g.smooth(j/30))*(len(pts)-1);k=min(len(pts)-2,int(u))
            movement.append((start+(stop-start)*j/30,pts[k].lerp(pts[k+1],u-k)))
        vec(ring,'location',movement)
    return fleet

def ray(name,parent,hue,keys):
    a=new(PREFIX+name+' · shaft',by['The carried ending · shaft'].data,parent,zero,hue,keys)
    b=new(PREFIX+name+' · head',by['Build · head'].data,parent,zero,hue,keys)
    return (a,b)

def aim(a,b,r,h,w):
    v=b-a;length=v.length
    q=v.normalized().to_track_quat('Z','Y')
    h=min(h,length*.43)
    return (a,q,(r,r,length-h*.89)),(b-q@(Z*h),q,(w,w,h))

def soften_entrance():
    # Same optical path and exact incoming velocity. Move the alignment up
    # into "remember", freeing time for the change from map to local scale.
    # Monotone mapping with endpoint derivatives exactly one.
    def clock(t):
        if t<.14 or t>=2.13:return t
        if t<=.62:return t+.322*ramp(t,.14,.62)
        return t+.322*(1-ramp(t,.62,1.82))
    for o in list(scene.objects):
        if not o.animation_data or not o.animation_data.action:continue
        if (o!=scene.camera and not o.name.startswith(('Warm origin','Lantern | ','Concept | ','English • mean','Tip | ','Word | English','Yacht | English return','Arithmetic mean of 13','Tag | Return to English','English map | apparent origin'))):continue
        for c in list(o.animation_data.action.fcurves):
            if c.data_path not in ('location','scale','rotation_quaternion','color'):continue
            if c.keyframe_points[0].co.x>=65:continue
            seq=[(i/30,c.evaluate(frame(clock(i/30)))) for i in range(65)]
            series(o,c.data_path,seq,c.array_index,keep=True)

def print_register():
    # The earlier gender and plurality maps were viewed from farther out.
    # Match their finer index intervals with the same Unit 8 scalar field.
    import numpy as np
    mesh=by['Map of English | wash'].data
    for name,mult in [('Ink spacing',.52),('Cartogram',1.43)]:
        att=mesh.attributes[name]
        vals=np.empty(len(att.data),np.float32)
        att.data.foreach_get('value',vals)
        att.data.foreach_set('value',vals*mult)
    mesh.update()

def apply():
    scene.frame_set(1)
    road=by['Boat • One bearing']
    origin=road.matrix_world.translation.copy()
    basis=road.matrix_world.to_quaternion().to_matrix()
    axes=road.rotation_quaternion.to_matrix()
    atlas=by['ATLAS • English']
    shell=by['English • fixed shell']
    old=by['Concept | boat · shaft'],by['Concept | boat · head']
    soften_entrance()
    print_register()
    # Preserve initial 13 directions, their common rotation into the mean
    # and the inherited white shaft. Use a fresh clock for the lifted chart.
    for o in list(scene.objects):
        if o.name.startswith(('Fleet | ','Lift | Gather ','boat | origin ','Local map | boat','The mean we named · ','The carried ending · ','Shade | Suffix','Text | Suffix','Shade | Boatness tip','Text | Boatness tip','Text | Fleet ','Shade | Fleet ')):
            quiet(o)
    for o in by['Yacht | English return'].children:
        set_weight(o,[(0,1),(.57,1),(1.21,0),(36,0)])
    # The first English map has already supplied its orientation before the
    # globe crosses it. Return it to the background ahead of the dolly.
    for obj in list(scene.objects):
        if obj in old:continue
        if obj.name.startswith(('Concept | ','Warm origin','Lantern | ')):
            curve=g.fc(obj,'color',3)
            value=curve.evaluate(frame(2)) if curve else obj.color[3]
            set_weight(obj,[(2.,value),(2.67,0),(3.4,0)])
    source=by['Origin grid | English map']
    series(source,'["grid_alpha"]',[(2.12,.72),(2.68,0),(3.15,0)],mode='BEZIER',keep=True)
    full_surface(atlas)
    for obj in [shell,by['Map of English | wash'],by['Map of English | lines']]:
        for k in ('hide_render','hide_viewport'):
            series(obj,k,[(0,1),(2.12,0),(36,0)],mode='CONSTANT',keep=True)
    set_weight(shell,[(0,0),(2.08,0),(2.78,.78),(4.9,.83),(9,.77),(15,.67),(21,.6),(30,.46),(36,.36)])
    for i,n in enumerate(('lines','wash')):
        tree=by['Map of English | '+n].active_material.node_tree
        fc=next(f for f in tree.animation_data.action.fcurves if 'exposure' in f.data_path)
        series(tree,fc.data_path,[(0,0),(2.4,0),(3.62,.28),(5.05,.96),(9.67,.80),(16,.34),(19,.19),(28,.085),(36,.075)],mode='BEZIER',keep=True)
    # A readable point on the surface anchors the real projected lift.
    home=new(PREFIX+'ocean',None,road)
    g.dot(PREFIX+'ocean pin',home,zero,.028,g.white,fade(3.09,3.72,13,16))
    for j,(r,lum) in enumerate([(.15,.77),(.38,.58),(.61,.29)]):
        p=V((0,0,-r*r/(2*27.)))+Z*.007
        ob=g.line(PREFIX+'contact '+str(j),home,[g.circle(r,center=p,n=72)],.004,g.sea,fade(3.3+.12*j,4.42+.18*j,11.9,14.25,lum))
        series(ob.data,'bevel_factor_end',[(3.30,.001),(4.74,1)],mode='BEZIER')
    fleet=local_family(road)
    for n,(r,weight) in enumerate([(.087,1),(.142,.36),(.193,.14),(.27,.045)]):
        g.dot(PREFIX+'horizon '+str(n),road,zero,r,g.white if not n else GOLD,fade(21.8,25.20,30.35,35.8,weight))
    tree=old[0].active_material.node_tree
    mix=next(f for f in tree.animation_data.action.fcurves if 'Mix' in f.data_path)
    series(tree,mix.data_path,[(3,mix.evaluate(frame(3))),(8,.245),(23,.36),(30,.25),(35,.14),(36,.12)],mix.array_index,mode='BEZIER',keep=True)
    tip=new(PREFIX+'average',None,road)
    step=new(PREFIX+'quality',None,road,L*Z+NESS*Y)
    mean=ray('mean',road,GOLD,fade(11.89,13.2,30.37,34.6))
    carried=ray('step',road,TURQ,[(27.68,0),(28.08,1),(36.01,1),(36.027,0)])
    g.label('Prologue mean',tip,'boatness',57,(0,51),color('ffe69c',1.3),fade(13.14,13.83,30.3,33.3))
    g.label('Prologue ness',step,'ness',46,(78,-10),TURQ,[(28.77,0),(29.2,1),(36.01,1),(36.027,0)])
    # Initial change of basis sits entirely behind the inherited projection.
    # On the globe the old hero tip is exactly the point the camera tracks.
    start=65
    scene.frame_set(start)
    tip0=Z*L
    Qs=(road.matrix_world.inverted()@atlas.matrix_world).to_quaternion()
    p0=road.matrix_world.inverted()@scene.camera.matrix_world
    rq=Qs.inverted()@p0.to_quaternion()
    target=p0.inverted()@tip0
    xx=640-g.F*target.x/target.z;yy=360+g.F*target.y/target.z
    R0=atlas.scale.x
    cam=[];sphere=[];sky=[];lamp=[];top=[];align=[]
    groups=[[],[],[],[],[],[]]
    for j in range(start-1,1081):
        t=j/30
        x,y,d,az,el,bank=hermite(t,RAIL)
        v=ramp(t,(start-1)/30,4.8)
        q=Qs.slerp(Quaternion(),v)
        u=ramp(t,(start-1)/30,4.60)
        align.append((t,q))
        gaze=q@rq.slerp(heading(az,el,bank).to_quaternion(),u)
        x+=(xx-RAIL[0][1])*(1-u);y+=(yy-RAIL[0][2])*(1-u)
        d+=(-target.z-RAIL[0][3])*(1-u)
        rad=R0*exp(log(27.50/R0)*ramp(t,2.17,5.50))+.80*ramp(t,15.45,22.10)
        lift=1.16*ramp(t,2.94,5.14)-.80*ramp(t,15.45,22.10)
        run=(L-BOAT)*ramp(t,8.26,14.48)
        hub=tip0-Z*run
        foot=hub-q@(Z*lift)
        base=foot-q@(Z*rad)
        sphere.append((t,axes@base,(axes@q.to_matrix()).to_quaternion(),(rad,)*3))
        sky.append((t,foot));lamp.append((t,hub))
        camera=tip0+eye(gaze.to_matrix(),x,y,d)
        cam.append((t,origin+basis@camera,basis@gaze.to_matrix()))
        # Move both axes together. The second bearing belongs to the common
        # origin. The gold and white tips are separated by exactly .62 u.
        e=ramp(t,3.4,6.3)
        i=ramp(t,15,26)
        o=aim(base,tip0,.0059+.015*e-.006*i-.0043*ramp(t,29.4,35.9),
              .055+.116*e-.063*i,.018+.039*e-.021*i)
        for k in range(2):
            loc,ori,sc=o[k]
            groups[k].append((t,axes@(loc-tip0),(axes@ori.to_matrix()).to_quaternion(),sc))
        tip1=tip0+Y*(NESS*ramp(t,11.95,15.64))
        top.append((t,tip1))
        m=aim(base,tip1,.022-.006*ramp(t,15,26),.171-.063*ramp(t,15,26),.056-.020*ramp(t,15,26))
        h=aim(tip0,tip0+Y*(.001+(NESS-.001)*ramp(t,27.68,29.19)),.0115,.12535,.04255)
        for k,item in enumerate((*m,*h)):
            groups[k+2].append((t,*item))
    track(atlas,sphere)
    vec(by["Word | English"], "location", [(3.45, axes@tip0),(36, axes@tip0)], keep=True)
    for obj,group in zip((*old,*mean,*carried),groups):track(obj,group)
    for o in (fleet,home):vec(o,'rotation_quaternion',align)
    vec(fleet,'location',lamp);vec(tip,'location',top);vec(home,'location',sky)
    g.camera(cam)
    for o in old:
        set_weight(o,[(2.2,1),(4,.79),(5.7,.73),(7.43,.58),(9.39,1),(11.55,1),(13.25,.08),(16.3,.13),(21.5,.42),(25.48,1),(36,1)])
    tint_font('Home',[(1.7,-144,52),(3.66,-3,73),(8.6,0,138),(9.54,4,128),(10.16,13,80),(10.96,17,51),(16,86,-7),(22,28,-60),(27,0,-58),(31,0,-78),(36,0,-90)],56,
        [(.58,1),(1.12,0),(9.53,0),(10.08,1),(11.56,1),(12.5,0),(18.6,0),(21.1,.59),(25.62,1),(36,1)])
    scene.frame_set(1)
    return origin,basis
