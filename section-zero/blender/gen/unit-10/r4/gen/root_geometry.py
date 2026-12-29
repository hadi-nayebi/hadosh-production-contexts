"""The outer tree, Unit 10. Operate on the voiced R3 master before the new cue clock is applied.

Native splines carry one named filament per terminal in the embedded graph.
The white route retains the original cylinder and its projected joints. No handlers.
"""
import bpy, json, math
from mathutils import Vector as V, Quaternion
from math import sin, cos, pi, sqrt

CLASS_INK={'nouns':'ffbd69','verbs':'64d7ff','adjectives':'69e7c0','adverbs':'b59cf5',
           'pronouns':'f88ca8','determiners':'9be6ae','prepositions':'71b6ff',
           'conjunctions':'f39b76','interjections':'ffe184'}
TERMINAL_COUNT=500
ROOT_SPREAD=.074  # World-space radius per square root of terminal count.
FIBRE_WIDTH=.039  # Blender bevel depth before camera-distance compensation.
FIBRE_SEGMENTS=18
def ink(role):
    h=CLASS_INK[role]
    return V(((int(h[i:i+2],16)/255.)**2.2 for i in (0,2,4)))
def clamp(s):return max(0,min(1,s))
def ease(s):
    t=clamp(s)
    return t*t*(3-2*t)
def blend(pairs,x):
    if x<=pairs[0][0]:return pairs[0][1]
    for (a,u),(b,v) in zip(pairs,pairs[1:]):
        if x<=b:return u+(v-u)*ease((x-a)/(b-a))
    return pairs[-1][1]
def chan(o,k,i=0):
    if o.animation_data and o.animation_data.action:
        return o.animation_data.action.fcurves.find(k,index=i)
def channel(o,k,i=0):
    c=chan(o,k,i)
    if c:return c
    if not o.animation_data:o.animation_data_create()
    if not o.animation_data.action:o.animation_data.action=bpy.data.actions.new(o.name+' • outer')
    return o.animation_data.action.fcurves.new(k,index=i)
def replace(o,k,entries,i=0,prior=False,mode='LINEAR'):
    c=channel(o,k,i);pts=c.keyframe_points
    if prior:
        # Keep the original interpolation and handles in the previous performance.
        for j in reversed(range(len(pts))):
            if pts[j].co.x>=entries[0][0]:pts.remove(pts[j],fast=True)
        start=len(pts)
    else:
        pts.clear();start=0
    pts.add(len(entries))
    for j,(x,y) in enumerate(entries):
        p=pts[start+j];p.co=(x,y);p.interpolation=mode
        if mode=='BEZIER':p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
    c.update()
def stamp(o,k,seq,frame,i=0,**kw):
    t={frame(min(175.9666667,x)):v for x,v in seq}
    replace(o,k,sorted(t.items()),i,**kw)
def show(o,a,frame):
    for k in ('hide_render','hide_viewport'):
        replace(o,k,[(1,1),(max(1,frame(a)-1),1),(frame(a),0)],mode='CONSTANT')
def opacity(o,seq,frame,prior=False):
    stamp(o,'color',seq,frame,3,prior=prior,mode='BEZIER')
def brightness(c,power,pale=0):
    return tuple(v*power for v in c.lerp(V((1.,.975,.88)),pale))+(0.,)
def curve(parent,col,mat,name,color,r=.05):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=0
    data.twist_mode='MINIMUM';data.use_fill_caps=True;data.materials.append(mat)
    ob=bpy.data.objects.new(name,data);col.objects.link(ob);ob.parent=parent
    ob.visible_shadow=False;ob.rotation_mode='QUATERNION';ob.color=color
    return ob
def poly(data,points,rad):
    s=data.splines.new('POLY')
    s.points.add(len(points)-1)
    s.points.foreach_set('co',[q for p in points for q in (*p,1.)])
    s.points.foreach_set('radius',rad)
    return s
def axis_curve(ob,role,n,frame,final):
    # Use independent longitudinal and transverse scales. In the head-on view
    # 4.68 m recedes behind the origin but the root must still show fibres.
    src=V((1.,0.,0.)); start=src*final.length
    sizes=[(139.7,.11),(142.6,.058),(144.5,.031),(147,.029),(148.4,.032),
           (149,.049),(150,.072),(151.1,.155),(152.6,.41),(154,.73),(155.7,1.)]
    knots=sorted(set([t for t,_ in sizes]+[150+i/30 for i in range(172)]+[141,143.7,146,149.45]))
    aa=[];bb=[];cc=[];last=None
    for t in knots:
        v=start.lerp(final,ease((t-150)/5.7)) if role=='nouns' else final.copy()
        q=V((0,0,1)).rotation_difference(v.normalized())
        if last and q.dot(last)<0:q.negate()
        last=q.copy()
        aa.append((t,blend(sizes,t)));bb.append((t,v.length));cc.append((t,q))
    for j in (0,1):stamp(ob,'scale',aa,frame,j)
    stamp(ob,'scale',bb,frame,2)
    for j in range(4):stamp(ob,'rotation_quaternion',[(t,q[j]) for t,q in cc],frame,j)
def artwork(scene,by,frame,root,g,col,mat):
    # Each curve stores a spline-index-to-word table. Group related starts so
    # a branch can be inspected in the viewport without 500 new objects.
    allkeys=[]
    for rank,role in enumerate(CLASS_INK):
        key='grammar:'+role;row=g['nodes'][key]
        words=sorted((k for k,r in g['nodes'].items() if r['trunk']==role and r['level']==5),
                     key=lambda k:(g['nodes'][k]['parent'],k))
        n=len(words);assert n==row['word_count']
        allkeys.extend(words)
        bands=[[] for _ in range(4)]
        # Distinct lanes remain visible in projection. Each lane is itself a
        # group of fine longitudinal fibres. A slight rotation exposes depth.
        lanes=max(4,round(1.18*sqrt(n)));spread=ROOT_SPREAD*sqrt(n)
        for i,word in enumerate(words):
            lane=i%lanes;rownum=i//lanes;depth=(rownum+.5)/(1+(n-1-lane)//lanes)
            angle=2*pi*((lane+.12*(depth-.5))/lanes)+rank*.23
            rr=(.23+.77*sqrt(depth))
            bands[(lane+rownum//3)%4].append((word,angle,rr,lane,depth))
        base=ink(role)
        for bi,band in enumerate(bands):
            if not band:continue
            power=[.56,.92,.32,1.38][bi]
            pale=[.055,.015,.0,.31][bi]
            ob=curve(root,col,mat,'Roots | '+role+' • '+str(bi+1),brightness(base,power,pale),FIBRE_WIDTH)
            ob['root_role']=role;ob['terminals']=n
            ob['members']=json.dumps([x[0] for x in band],separators=(',',':'))
            for w,phi,rr,lane,depth in band:
                pts=[];radii=[]
                for j in range(FIBRE_SEGMENTS+1):
                    u=j/FIBRE_SEGMENTS
                    flare=(1-(1-u)**5)*(1-u**5)
                    off=spread*flare*rr*(1.14-.34*u)
                    ang=phi+.38*sin(pi*u)+.14*u
                    pts.append((off*cos(ang),off*sin(ang),u))
                    radii.append((.9+.13*sin(lane*5.7))*max(.16,1.03-.39*u))
                poly(ob.data,pts,radii)
            axis_curve(ob,role,n,frame,V(row['xyz']))
            a=139.26+.15*rank+.057*bi
            show(ob,a,frame)
            alpha=(.38,.46,.21,.51)[bi]
            opacity(ob,[(a,0.),(a+1.8,alpha*.41),(144.9,alpha*.49),(148.6,alpha*.51),
                        (151,alpha*.69),(155.7,alpha),(157,alpha*.91),
                        (159.6,alpha*.74),(161.7,alpha*.46),(162.35,alpha*.46),
                        (162.75,alpha*1.18),(163.25,alpha*.65),(166,alpha*.58),
                        (168.5,alpha*.85),(170.2,alpha*.68),(171.9,alpha*.47),
                        (172.65+rank*.067,alpha*1.19),(173.45+rank*.067,alpha*.84),(175.96,alpha)],frame)
    assert len(set(allkeys))==len(allkeys)==TERMINAL_COUNT
    root['visible_fibre_count']=TERMINAL_COUNT

def verify_fibres(root,g):
    """Recheck the actual stored curves on build or on reopening an edit."""
    tally={role:0 for role in CLASS_INK}
    seen=set()
    for ob in root.children:
        role=ob.get('root_role')
        if not role:continue
        members=json.loads(ob['members'])
        assert len(members)==len(ob.data.splines)
        for key,s in zip(members,ob.data.splines):
            assert key not in seen and g['nodes'][key]['trunk']==role
            assert len(s.points)>8 and V(s.points[0].co[:3]).length<1.e-6
            assert (V(s.points[-1].co[:3])-V((0,0,1))).length<1.e-6
            seen.add(key);tally[role]+=1
    assert seen=={k for k,r in g['nodes'].items() if r['level']==5}
    assert len(seen)==root['visible_fibre_count']==TERMINAL_COUNT
    for role,count in tally.items():
        assert count==g['nodes']['grammar:'+role]['word_count']
    return tally
def soften_lamps(scene,by,frame):
    # The common origin used to grow to 226 pixels at the apex of the pullback.
    # Interpolate the local sizes against physical camera distance instead.
    for j,n in enumerate(['common','noun','idea','invention','boat']):
        obj=by[n+' | origin 0'];c=chan(obj,'scale')
        def gain(t):
            return blend([(140,c.evaluate(frame(140))),(142.6,[.019,.038,.057,.061,.07][j]),
                          (145,[.0055,.022,.033,.052,.067][j]),(147,[.005,.022,.04,.060,.076][j]),
                          (149,[.008,.024,.040,.065,.082][j]),(150,[.015,.033,.048,.077,.087][j]),
                          (151.1,.042+.017*j),(152.6,.158+.009*j),(154,.31),(155.7,.426 if not j else .335),
                          (157.6,.42 if j==0 else .36)],t)
        for i in (0,1,2):
            fc=chan(obj,'scale',i)
            last=[tuple(p.co) for p in fc.keyframe_points if p.co.x>frame(157.6)]
            keys=[(frame(140+k*.1),gain(140+k*.1)) for k in range(177)]
            replace(obj,'scale',keys+last,i,prior=True)
def apply(scene,by,frame):
    root=by['Word Sphere | Common origin']
    g=json.loads(root['reference'].as_string())
    assert root.get('visible_fibre_count') is None
    mat=by['WS branch • grammar:verbs'].data.materials[0]
    col=bpy.data.collections.new('13 • Family bundles')
    root.users_collection[0].children.link(col)
    artwork(scene,by,frame,root,g,col,mat)
    print("Root fibres registered",verify_fibres(root,g),flush=True)
    soften_lamps(scene,by,frame)
    print("Stem size aligned",flush=True)
    outward(scene,by,frame,root,g,col,mat)
    print("Canopy animated",flush=True)
    orbit(scene,by,frame,root)
    print("Outside camera aligned",flush=True)
    reading(scene,by,frame,root,g,col,mat)
    scene.frame_set(1)

def outward(scene,by,frame,root,g,col,mat):
    nodes=g['nodes']
    roles=list(CLASS_INK)
    # Curves visible during the approach continue to be the same objects.
    # Give each group a clock slot. Child surfaces wait for the incoming joint.
    order={'nouns':0,'adjectives':1,'verbs':2,'adverbs':3,'pronouns':4,
           'determiners':6,'prepositions':5,'conjunctions':7,'interjections':8}
    base={'nouns':151.1,'adjectives':151.7,'verbs':152.9,'adverbs':154.,'pronouns':154.6,
          'determiners':155.25,'prepositions':155.,'conjunctions':155.55,'interjections':155.63}
    hero=['grammar:nouns','meaning:nouns/idea','family:nouns/idea/invention',
          'neighborhood:nouns/idea/invention/boat','word:boat']
    priority=['word:'+w for w in ('wheel','engine','canoe','kayak','house')]
    def delay(k):
        # Sweep in angular order around each parent, following each local fan.
        x,y,z=V(nodes[k]['xyz'])-V(nodes[nodes[k]['parent']]['xyz'])
        return (math.atan2(y,x)+pi)/(2*pi)
    sphere=[o for o in scene.objects if o.name.startswith(('WS branch','WS trimmed','WS tip'))]
    for o in sphere:
        twig=bool(o.get('pruned'));key=o.get('twig_parent') if twig else o.get('sphere_id')
        if key not in nodes or (not twig and key in hero):continue
        rec=nodes[key];level=rec['level']; role=rec['trunk'];j=order[role]
        high=bool(rec.get('featured'))
        head=o.type=='MESH'
        alpha=chan(o,'color',3)
        if not alpha:continue
        x=delay(key) if level>1 else 0.
        y=x
        if level==1 and not twig:
            A0=alpha.evaluate(frame(140))
            opacity(o,[(140,A0),(142.4,.035),(155.7,.055),(162,.04),(165,.049),(170,.059),(175.96,.051)],frame,prior=True)
            continue
        if key in priority and not twig:
            # The comparison tips belong to the return from the common origin.
            # Bound their visibility, including at the left extrapolation of
            # their first colour keys, so they can never intrude on the yacht.
            show(o,142.65,frame)
            if key=='word:house':
                # Give the two routes their own moment. A subdued house bearing
                # in the earlier interior view remains available for comparison.
                opacity(o,[(144.9,0.),(147.5,.06),(149.,.86),(150.,.76),(151,.25),
                           (155.6,.18),(157.8,.19),(158.14,.52),(158.5,1.),(159.27,1.),
                           (159.68,.78),(160.38,.49),(161.8,.28),(164,.36),(165.6,.44),
                           (166.13,.98),(166.7,.94),(168,.63),(170.19,.62),(171.94,.32),
                           (173.35,.86),(175.96,.81)],frame)
            elif key in ('word:canoe','word:kayak'):
                dt=(.19 if key=='word:kayak' else 0.)
                opacity(o,[(142.65,0.),(143.1,.025),(145.4,.51),(148.3,.28),(151,.16),(155.8,.2),
                           (158.64,.2),(159.52,.95),(159.85,.67),(161.04,.15),(163.15+dt,.14),
                           (163.51+dt,1.),(165.63,.95),(166.34,.38),(170,.25),(172.32,.09),(174,.59),(175.96,.51)],frame)
            else:
                opacity(o,[(142.65,0.),(143.45,.06),(145.8,.37),(148.6,.19),(152,.13),(155.8,.18),
                           (159.18,.5),(161.26,.14),(163,.24),(167,.2),(170,.24),(172.32,.13),(174,.36),(175.96,.31)],frame)
            continue
        if twig:
            # Secondary forks are subordinate to the actual named branches.
            a=156+.14*o.get('twig_order',0)+.68*y+.05*j
            b=a+.45;power=.085
            stamp(o.data,'bevel_factor_end',[(a,.001),(b,1.)],frame,mode='BEZIER')
            opacity(o,[(a,0),(b,power*.42),(158.48,power*.57),(160.6,power*.27),(163.25,power*.44),
                       (168.8,power*.34),(172.45,power*.27),(173.24+.54*y,power*1.34),(175.9,power)],frame)
            show(o,a,frame)
            continue
        # Forest of local maps. Faint established inside branches stay put,
        # while deeper branches really grow from their joints in depth order.
        prev=role!='nouns' and level<=3
        a=base[role]
        if a<155.2:
            a+=min(155.17-a, .90*(level-2)+.25*x)
        if level>=4:
            a=max(a,155.03)+.61*(level-4)+.22*x+.056*j
        b=a+(.78 if level<=3 else .40 if level==4 else .36)
        if prev:
            a0=alpha.evaluate(frame(140))
            early=[(140,a0),(143,a0*.29),(149.7,a0*.28),(a,.06)]
        else:
            if head:a=b-.035;b+=.11
            else:stamp(o.data,'bevel_factor_end',[(a,.001),(b,1.)],frame,mode='BEZIER')
            show(o,a,frame)
            early=[(a,0.)]
        n=rec['word_count']
        power=(.58 if level==2 else .53 if level==3 else .43 if level==4 else .44)
        if not high:power*=.64
        if head:power*=1.1
        cue=172.69+.053*j+.13*(level-2)+.15*x
        roleHit=162.44+.061*j+.08*(level-2)
        opacity(o,[*early,(b,power*.83),(max(157.69,b+.28),power*.48),
                   (159.53,power*.47),(161.2,power*.14),(162.26,power*.19),
                   (roleHit,power*.65),(roleHit+.24,power*.31),
                   (165.76,power*.37),(166.69+.11*j,power*.71),(168.88,power*.44),
                   (170.25,power*.57),(171.95,power*.19),(172.59,power*.16),
                   (cue,min(1.,power*1.47)),(cue+.44,power*.91),(175.96,power*.9)],frame,prior=prev)
        if not head and level in (2,3,4):
            w=chan(o.data,'bevel_depth')
            if w:
                width=w.evaluate(frame(156))
                stamp(o.data,'bevel_depth',[(150,w.evaluate(frame(150))),(151.1,min(.04,width)),
                    (152.6,min(.09,width*.63)),(154,width*.72),(155.7,width*1.13),(175.9,width*1.13)],frame,prior=True)
    # Thick roots are followed by fine, named side filaments on each
    # secondary bearing. Each follows the original stem, ending on its joint.
    for key,rec in nodes.items():
        if rec['level']!=2:continue
        ob=by.get('WS branch • '+key)
        if not ob:continue
        parent=ob.parent
        role=rec['trunk'];j=order[role]
        points=[V(p.co[:3]) for p in ob.data.splines[0].points]
        n=rec['word_count'];count=max(2,round(sqrt(n)))
        t=155.5+.08*j+.13*delay(key)
        rgb=ink(role)
        sides=curve(parent,col,mat,'Division | '+key,brightness(rgb,1.22,.12),.041)
        sides['from_terminal_count']=n
        for i in range(count):
            a=i*2*pi/count;direction=V((sin(a),cos(a),sin(2*a)))
            pts=[];rad=[]
            for jj,p in enumerate(points):
                q=jj/(len(points)-1)
                tangent=(points[min(len(points)-1,jj+1)]-points[max(0,jj-1)]).normalized()
                shift=direction-tangent*direction.dot(tangent)
                pts.append(p+shift*sqrt(n)*.068*(1-(1-q)**5)*(1-q**5)*(1-.39*q))
                rad.append(1.-.48*q)
            poly(sides.data,pts,rad)
        show(sides,t,frame)
        opacity(sides,[(t,0),(t+.47,.54 if key==hero[1] else .29),
                       (159.55,.23),(161.15,.09),(162.72+.053*j,.26),(163.39+.043*j,.15),
                       (169.1,.19),(172.53,.07),(173.1+.073*j,.34),(175.96,.24)],frame)
    # Direct the eye in sync with noun, idea, invention, split and return.
    mesh=by['common | origin 0'].data
    active=[(0,155.70,156.59),(1,156.59,157.20),(2,157.20,157.92),
            (3,157.92,159.26),(4,159.26,159.67)]
    def highlight(key,rank,a,b,tag,color,fade=1.):
        edge=by['WS branch • '+key];start=edge.parent
        pts=[V(p.co[:3]) for p in edge.data.splines[0].points]
        trail=curve(start,col,mat,'Tracing | '+tag,tuple(color)+(1.,),.25)
        poly(trail.data,pts,[1.08-.31*i/(len(pts)-1) for i in range(len(pts))])
        stamp(trail.data,'bevel_factor_end',[(a,.0001),(b,1.)],frame)
        show(trail,a,frame)
        opacity(trail,[(a,0),(a+.05,.76),(b,.71),(b+.19,.26),(b+.42,0)],frame)
        lamp=bpy.data.objects.new('At the fork | '+tag,mesh);col.objects.link(lamp)
        lamp.rotation_mode='QUATERNION';lamp.parent=start
        lamp.color=tuple(v*1.28 for v in color)+(1.,)
        lamp.scale=(.59,)*3
        for i in range(3):
            # Continuous subframe travel across all surveyed path vertices.
            replace(lamp,'location',[(frame(a)+(frame(b)-frame(a))*k/(len(pts)-1),p[i]) for k,p in enumerate(pts)],i)
        show(lamp,a,frame)
        opacity(lamp,[(a,0),(a+.066,.98),(b,.89),(b+.13,.62),(b+.25,0)],frame)
    for r,a,b in active:
        highlight(hero[r],r,a,b,hero[r],(2.1,1.42,.44) if r<3 else (1.73,1.92,2.14))
    highlight('word:house',3,157.95,159.13,'house',(.13,1.87,1.52))

def orbit(scene,by,frame,root):
    # Keep the true common origin at the same optical point. Add a gentle arc
    # around the sphere, so foreground families slide against distant families.
    cam=scene.camera
    assert not cam.parent
    curves=[chan(cam,k,i) for k,n in (('location',3),('rotation_quaternion',4)) for i in range(n)]
    assert all(curves)
    start=frame(155.7)
    scene.frame_set(int(frame(160)))
    center=root.matrix_world.translation.copy()
    late=[[key for key in c.keyframe_points if key.co.x>=start] for c in curves]
    assert late[0] and all(len(section)==len(late[0]) for section in late)
    turns=[(155.7,0,0),(158,5.,-3.),(160.9,1.,-5.),(163.72,-7.,.5),(166.56,-4.,5.),
           (170,6.5,2.4),(172.51,8.,-2.6),(175.96,-1.,-5.)]
    knots=[[(frame(t),x[i])for t,*x in turns] for i in range(2)]
    for entries in zip(*late):
        pt=entries[0]
        assert all(abs(key.co.x-pt.co.x)<.002 for key in entries)
        values=[key.co.y for key in entries]
        pos=V(values[:3]);q=Quaternion(values[3:]).normalized()
        yaw,pitch=[math.radians(blend(x,pt.co.x)) for x in knots]
        turn=Quaternion(q@V((0,1,0)),yaw)@Quaternion(q@V((1,0,0)),pitch)
        other=[*(center+turn@(pos-center)),*(turn@q)]
        for key,x in zip(entries,other):key.co.y=x
    for c in curves:c.update()
    scene.frame_set(1)

def reading(scene,by,frame,root,g,col,mat):
    camera=scene.camera
    def obj(name,data,parent):
        q=bpy.data.objects.new(name,data)
        col.objects.link(q);q.parent=parent;q.visible_shadow=False;q.rotation_mode='QUATERNION'
        if not data:q.empty_display_size=.1
        return q
    def ring(name,where,at,stop,target,color,size=.086):
        # Native axial sight. The circle occupies a plane normal to the lens.
        h=obj('Sighting | '+name,None,where)
        c=h.constraints.new('COPY_ROTATION');c.target=camera;c.owner_space=c.target_space='WORLD'
        r=curve(h,col,mat,'Trace | '+name,(*color,1),size)
        pts=[V((cos(i*pi/24),sin(i*pi/24),.023)) for i in range(49)]
        poly(r.data,pts,[1.]*49)
        show(r,at,frame)
        opacity(r,[(at,0.),(at+.066,.82),(stop-.065,.47),(stop,0.)],frame)
        for j in range(3):
            stamp(r,'scale',[(at,target*.5),(at+.13,target),(stop,target*1.26)],frame,j,mode='BEZIER')
        return r
    def name(word,pos,offset,sz,c,a,b,d,e):
        n='Read back '+word
        tag=obj('Tag | '+n,None,pos)
        tag['pixel_size']=float(sz);tag['text']=word
        con=tag.constraints.new('COPY_ROTATION')
        con.target=camera;con.owner_space=con.target_space='WORLD'
        probe=obj('Range | '+n,None,camera);probe.constraints.new('COPY_LOCATION').target=tag
        scale=obj('Optical size | '+n,None,tag)
        for j in range(3):
            drv=scale.driver_add('scale',j).driver
            var=drv.variables.new();var.name='z';var.type='TRANSFORMS';q=var.targets[0]
            q.id=probe;q.transform_type='LOC_Z';q.transform_space='LOCAL_SPACE'
            drv.expression='max(0.00001,-z)*'+str(sz)+'*36/(1280*35)'
        for shadow,role in [(True,'Shade'),(False,'Text')]:
            data=by['Text | Meet verbs'].data.copy()
            data.name='Lora | '+n+(' • cutout' if shadow else '')
            data.body=word
            if shadow:data.offset=.061
            wordmark=obj(role+' | '+n,data,scale)
            dx,dy=offset
            wordmark.location=(dx/sz,(dy-(.85 if shadow else 0))/sz,-.021 if shadow else 0)
            wordmark.color=(.002,.006,.010,1.) if shadow else tuple(c)+(1.,)
            show(wordmark,a,frame)
            opacity(wordmark,[(a,0),(b,.975 if shadow else 1.),(d,.975 if shadow else 1.),(e,0.)],frame)
    gold=(1.54,1.09,.39);white=(1.66,1.48,1.14)
    for i,(label,offset,t) in enumerate([('noun',(-69,27),156.6),('idea',(-21,47),157.2),('invention',(19,-48),157.87)]):
        loc=by['Landmark | '+label]
        name(label,loc,offset,40,white,t-.18,t-.03,t+.31,t+.49)
        ring(label,loc,t-.19,t+.42,1.38,gold)
    mint=(.38,1.54,1.28)
    for i,(label,dt,offset,tint) in enumerate([('canoe',0.,(99.,-1.),(1.58,.97,.22)),('kayak',.185,(99.,9.),mint)]):
        tip=by['WS tip • '+label]
        loc=tip.parent
        a=163.438+dt
        name(label,loc,offset,41,tint,a,a+.092,164.53,164.74)
        ring(label,loc,a-.064,164.64,1.13,tint)
        for ob in [tip,by['WS branch • word:'+label]]:
            for k,v in enumerate(tint):
                before=ob.color[k]
                stamp(ob,'color',[(163.18,before),(a,v),(165.48,v),(166.18,before)],frame,k)
        old=tip.scale.copy()
        for k in (0,1):
            stamp(tip,'scale',[(163.18,old[k]),(a+.07,old[k]*2.),(165.47,old[k]*2.),(166.18,old[k])],frame,k,mode='BEZIER')
    # Show the active triple at its own origin. A single point of emphasis
    # moves among the 17 small charts, linked to the current numeric tally.
    colors=[(1.51,.78,.27),(.30,1.33,1.22),(.57,.83,1.78)]
    seen=set()
    for axis in list(scene.objects):
        j=axis.get('chart_axis')
        if not j:continue
        idx=(j-1)//3;part=(j-1)%3;t=(5055+2*idx)/30
        for k,value in enumerate(colors[part]):axis.color[k]=value
        for k in (0,1):
            f=axis.scale[k]
            stamp(axis,'scale',[(t-.16,f*1.17),(t,f*2.48),(t+.13,f*1.53),(t+.22,f*1.21)],frame,k,mode='BEZIER')
        if idx not in seen:
            seen.add(idx)
            ring('Axes %02d'%idx,axis.parent,t-.035,t+.197,2.69,(1.43,.91,.39),.067)
    assert len(seen)==17
    # The old inherited projector showed 36 dashes together. Draw each dash
    # in succession, then lay the moving copy over the curved physical path.
    for i in range(36):
        ch=by['Chord %02d'%i]
        u=i/35
        a=159.84+.51*(1.-u);b=170.18+.54*u
        alpha=[(a,0),(a+.13,.97),(160.86,.89),(161.25+.28*u,.67),(161.69+.28*u,.0),
               (b,0),(b+.124,1.),(171.24+.58*u,.92),(171.86+.57*u,.0)]
        opacity(ch,alpha,frame)
        for k in ('hide_render','hide_viewport'):
            stamp(ch,k,[(-14,1),(a,0),(162.02,1),(b,0),(172.61,1)],frame,mode='CONSTANT')
        ch.scale.x*=1.28;ch.scale.y*=1.28
        ch.color[:3]=(1.36,.77,.21)
    # Recalling the same five sites several seconds later lets the eye
    # distinguish the bent display path from the straight radial comparison.
    for k,n in enumerate(('common','noun','idea','invention','boat')):
        p=by['Landmark | '+n]
        for a,dt,label in [(161.025,.125,'turn'),(171.23,.221,'repeat')]:
            t=a+k*dt
            ring(label+' '+n,p,t-.035,t+.357,1.48,gold,.096)
    # One definition, read both ways. Return from the individual words to
    # the shared boat junction, then retrace the shared path towards noun.
    def trace(key,tag,start,stop,rgb,back=True,weight=.24):
        edge=by['WS branch • '+key]
        pts=[V(p.co[:3]) for p in edge.data.splines[0].points]
        if back:pts.reverse()
        trail=curve(edge.parent,col,mat,'Read definition | '+tag,(*rgb,1.),weight)
        poly(trail.data,pts,[.82+.18*i/(len(pts)-1) for i in range(len(pts))])
        stamp(trail.data,'bevel_factor_end',[(start,.0001),(stop,1.)],frame)
        show(trail,start,frame)
        opacity(trail,[(start,0),(start+.048,.94),(stop,.92),(stop+.19,.48),(stop+.335,0)],frame)
        head=obj('Read definition • '+tag,by['common | origin 0'].data,edge.parent)
        head.color=(*rgb,1.)
        head.scale=(.49,)*3
        for i in range(3):
            replace(head,'location',[(frame(start)+(frame(stop)-frame(start))*k/(len(pts)-1),p[i]) for k,p in enumerate(pts)],i)
        show(head,start,frame)
        opacity(head,[(start,0),(start+.04,1.),(stop,.96),(stop+.09,0)],frame)
    for j,(label,tint) in enumerate([('canoe',gold),('kayak',mint)]):
        t=173.01+.157*j
        hub=by['WS tip • '+label].parent
        ring('Return '+label,hub,t,t+.58,1.12,tint)
        name(label,hub,(101,10 if j else -1),41,tint,t,t+.09,173.66,173.83)
        trace('word:'+label,'Return '+label,t+.22,173.66,tint)
    route=['grammar:nouns','meaning:nouns/idea','family:nouns/idea/invention','neighborhood:nouns/idea/invention/boat']
    ring('Their common word',by['Landmark | boat'],173.59,174.29,1.92,white)
    for j,key in enumerate(reversed(route)):
        trace(key,'Common '+str(j),173.65+.14*j,173.79+.14*j,gold,weight=.29)
    for j,key in enumerate(route):
        trace(key,'Whole '+str(j),174.36+.181*j,174.56+.181*j,white,False,.22)
    for word,ink in [('house',mint),('boat',gold)]:
        trace('word:'+word,'Together '+word,175.09,175.54,ink,False,.27)
        ring('Listen '+word,by['WS tip • '+word].parent,175.42,175.95,1.53,ink)
