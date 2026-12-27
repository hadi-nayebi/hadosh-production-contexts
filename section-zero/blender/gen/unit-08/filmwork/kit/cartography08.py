"""Unit 8 cartography. Inputs use radians in the controller's X-right, Y-forward chart.

The scalar field supplies ink only. Every point is mapped onto the same spherical
surface at a fixed print register. No displacement or height map reaches geometry.
Words and their neighboring bands share an analytic baseline. This avoids a UV seam
or a camera-dependent projection while preserving the same location for takeoff.
"""
from pathlib import Path
import math
import bpy
import numpy as np

# (left and right neighbors, tint in scene linear, local baseline slope)
LEXICON = {
    'man':     (('person', 'adult'),    (.089, .306, .294), .080),
    'brother': (('family', 'sibling'),  (.142, .223, .315), -.065),
    'king':    (('crown', 'royal'),     (.262, .250, .160), .06),
    'boat':    (('canoe', 'yacht'),     (.061, .286, .360), -.055),
    'house':   (('cabin', 'cottage'),   (.225, .265, .187), .07),
}

def _ease(x):
    x = np.clip(x, 0., 1.)
    return x*x*(3.-2.*x)

def _sphere(u,v):
    return np.column_stack((np.sin(u)*np.cos(v), np.sin(v), np.cos(u)*np.cos(v)))

def _link(parent, name, data):
    o = bpy.data.objects.new(name, data)
    (parent.users_collection[0] if parent.users_collection else bpy.context.collection).objects.link(o)
    o.parent = parent
    for flag in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter'):
        setattr(o, flag, False)
    return o

def _track(socket, sequence, frame):
    last = -1
    for t,val in sequence:
        f = max(last+1,frame(t))
        socket.default_value = val
        socket.keyframe_insert(data_path='default_value',frame=f)
        last = f

def _ink(name, sequence, frame, kind, rgb=None):
    # Additive ink over the opaque shell. This avoids stochastic alpha dithering
    # at even the lowest Cycles preview sample counts. Depth occlusion is real.
    m = bpy.data.materials.new('Map ink | '+name)
    m.use_nodes = True
    tree = m.node_tree
    nodes = tree.nodes
    nodes.clear()
    def node(t, x, y, title):
        n=nodes.new('ShaderNode'+t)
        n.location=(x,y)
        n.label=n.name=title
        return n
    def put(s, val):
        if hasattr(val,'node'):
            tree.links.new(val,s)
        else:
            s.default_value=val
    def attr(key,x,y,chan=2):
        n=node('Attribute',x,y,key)
        n.attribute_name=key
        return n.outputs[chan]
    def op(key,a,b,x,y,label):
        n=node('Math',x,y,label)
        n.operation=key
        put(n.inputs[0],a)
        if b is not None:
            put(n.inputs[1],b)
        return n.outputs[0]
    if kind!='word':
        h=attr('Cartogram',-1800,200)
        tint=attr('Printing ink',-1800,-160,0)
        if kind=='lines':
            # Distance to the nearest contour and its major/minor line weight.
            s=op('ADD',h,.5,-1590,200,'Nearest contour')
            mid=op('FLOOR',s,None,-1400,200,'Contour index')
            d=op('SUBTRACT',h,mid,-1200,200,'Signed gap')
            d=op('ABSOLUTE',d,None,-1000,200,'Distance')
            k=op('MODULO',mid,4,-1200,-60,'Interval')
            major=op('LESS_THAN',k,.5,-1000,-60,'Index contour')
            weight=op('MULTIPLY',major,.65,-800,-60,'Index line width')
            weight=op('ADD',weight,1.,-600,-60,'Stroke')
            grad=attr('Ink spacing',-830,-270)
            width=op('MULTIPLY',weight,grad,-415,-60,'Constant angular width')

            # Analytic box filtering in chart space. A grazing ray spans
            # several strokes near the horizon. Its footprint is calculated
            # in radius units using local coordinates, so a new shot or a
            # rescaled sphere does not require rebaking the ink.
            xyz=node('TexCoord',-1900,-650,'Fixed chart').outputs['Object']
            cam=node('VectorTransform',-1900,-1050,'Optical position')
            cam.vector_type='POINT'; cam.convert_from='CAMERA';cam.convert_to='OBJECT'
            cam.inputs[0].default_value=(0.,0.,0.)
            def vec(key,a,b,x,y,label,idx=0):
                n=node('VectorMath',x,y,label)
                n.operation=key
                put(n.inputs[0],a)
                if b is not None:put(n.inputs[1],b)
                return n.outputs[idx]
            ray=vec('SUBTRACT',cam.outputs[0],xyz,-1660,-650,'Eye ray')
            dist=vec('LENGTH',ray,None,-1440,-630,'Eye distance',1)
            eye=vec('NORMALIZE',ray,None,-1440,-870,'Ray direction')
            incidence=vec('DOT_PRODUCT',eye,xyz,-1220,-860,'Incidence',1)
            clip=op('MAXIMUM',incidence,.035,-1020,-860,'Horizon')
            foot=op('DIVIDE',dist,clip,-820,-650,'Projected sheet')
            # At 720p the lens spans ~1200 pixels in the flyover. Convert
            # half a pixel to units of the contour field.
            px=op('MULTIPLY',foot,.53/(1200*.000138),-620,-660,'Half sample')
            px=op('MAXIMUM',px,.63,-435,-660,'Soft near edge')
            pixel=op('MULTIPLY',px,grad,-235,-620,'Filter in band units')
            reach=op('ADD',width,pixel,-225,-60,'Filter support')
            edge=op('SUBTRACT',reach,d,-20,150,'Coverage interval')
            edge=op('MAXIMUM',edge,0.,155,150,'Outside line')
            span=op('MINIMUM',width,pixel,-20,-180,'Narrowest interval')
            span=op('MULTIPLY',span,2.,155,-180,'Overlap bound')
            edge=op('MINIMUM',edge,span,340,150,'Integrated pen')
            denom=op('MULTIPLY',pixel,2.,340,-200,'Sample width')
            value=op('DIVIDE',edge,denom,535,150,'Screen coverage')
            w=op('MULTIPLY',major,.29,-100,-400,'Index brightness')
            w=op('ADD',w,.42,100,-400,'Minor brightness')
            value=op('MULTIPLY',value,w,725,200,'Isolines')
            opacity=attr('Type clearance',525,-420)
            value=op('MULTIPLY',value,opacity,920,220,'Protect type')
        else:
            # Deliberately discrete, low-contrast ink washes between neighboring lines.
            h=op('FLOOR',h,None,-1430,200,'Band index')
            c=op('MULTIPLY',h,1.04719755,-1240,200,'Six washes')
            c=op('COSINE',c,None,-1050,200,'Wash')
            c=op('MULTIPLY',c,.018,-860,200,'Tone')
            value=op('ADD',c,.045,-665,200,'Shade')
        # Tint already includes a smooth, irregular falloff at the chart's outer limits.
        rgb=tint
        a=node('Value',940,-130,'Chart exposure').outputs[0]
        _track(a,sequence,frame)
        power=op('MULTIPLY',value,a,1110,200,'Visible ink')
    else:
        power=node('Value',1060,20,'Print exposure').outputs[0]
        _track(power,sequence,frame)
    em=node('Emission',1310,200,'Printed color')
    put(em.inputs[0],rgb)
    put(em.inputs[1],power)
    clear=node('BsdfTransparent',1310,0,'Clear space')
    add=node('AddShader',1510,140,'Over spherical paper')
    put(add.inputs[0],clear.outputs[0]); put(add.inputs[1],em.outputs[0])
    out=node('OutputMaterial',1700,140,'Cartography')
    put(out.inputs[0],add.outputs[0])
    return m

def _line(x, q):
    return q['slope']*x + q['curve']*x*x

def _labels(sites):
    # Use a distinct face for each role. Every face is from the opening kit.
    labels=[]
    def word(text,u,v,start,lift,slope,curve,role='neighbor'):
        labels.append(dict(text=text,u=u,v=v,begin=start,lift=lift,slope=slope,
                           curve=curve,hero=role=='focus',role=role))
    for s in sites:
        subject=s['word']
        pair,_,slope=LEXICON[subject]
        pair=s.get('neighbors',pair)
        u,v=s['u'],s['v']
        first,last=s['neighbor_starts']
        # Keep a reading beat before every rise. The world point and the
        # print cross at takeoff, before the lifted word moves past the ink.
        end=s['lift']-.17
        onset=min(s['start'],s['lift']-.83)
        word(subject,u,v,onset,end,slope,4.30,'focus')
        # Leave both adjacent names in their contour bands during takeoff.
        # They distinguish neighboring islands even after the central word lifts.
        linger=.05 if subject in ('boat','house') else .15
        # At the approach angle to the boat island, move the canoe
        # baseline clear of the print as the edge of the sphere foreshortens.
        left,below=(.047,.031) if subject=='boat' else (.039,.024)
        word(pair[0],u-left,v-below,min(first,onset+.06),s['land']+linger,-.18,2.75)
        word(pair[1],u+.036,v-.021,min(last,onset+.16),s['land']+linger+.11,.19,3.10)
    for text,u,v,a,b,slope in (
        ('village',-.264,-.061,44.64,47.46,-.18),
        ('town',-.195,-.049,44.83,47.88,.12),
        ('city',-.227,-.083,45.18,48.14,.085),
        ('street',-.150,-.097,45.52,48.42,.20),
        ('people',-.217,-.024,46.26,48.59,-.12)):
        word(text,u,v,a,b,slope,3.2,'settlement')
    return labels

def _type_scale(parent,labels,frame):
    """Compensate for grazing incidence during construction.

    Estimate the local angular scale at seven moments, with projected
    height measured perpendicular to the sloped baseline. Use one fixed,
    readable mesh per word. No screen-space scaling occurs during flight.
    """
    sc=bpy.context.scene
    saved=sc.frame_current
    cache={}
    def view_at(f):
        if f not in cache:
            sc.frame_set(f)
            dg=bpy.context.evaluated_depsgraph_get()
            cam=sc.camera.evaluated_get(dg)
            proj=cam.calc_matrix_camera(dg,x=1280,y=720)
            transform=cam.matrix_world.normalized().inverted()@parent.evaluated_get(dg).matrix_world
            cache[f]=np.array(proj@transform).T
        return cache[f]
    try:
        for q in labels:
            u,v=q['u'],q['v']
            du=np.array([0.,.001,0.])
            dv=np.array([0.,.001*q['slope'],.001])
            vertices=np.column_stack([_sphere(u+du,v+dv)*1.00060,np.ones(3)])
            samples=[]
            q['views']=[]
            start,stop=frame(q['begin']),frame(q['lift']+.20)
            q['exposure']={f:view_at(f) for f in range(start,stop+1)}
            for t in np.linspace(q['begin']+.16,q['lift']-.03,7):
                vp=view_at(frame(t))
                clip=vertices@vp
                if clip[:,3].min()<=0:continue
                xy=clip[:,:2]/clip[:,3:]
                if np.abs(xy[0]).max()>1:continue
                a,b=(xy[1:]-xy[0])*np.array([640000.,360000.])
                if abs(a[0])>.001:
                    samples.append((abs(a[0]),abs(b[1]-b[0]*a[1]/a[0]),b[0]/a[0]))
                    q['views'].append(vp)
            dx,dy,skew=np.median(samples,axis=0) if samples else (5100.,2200.,0.)
            q['shear']=np.clip(.81*skew,-.55,.55)
            q['target']=target=21.8 if q['hero'] else 17.6
            q['cap']=np.clip(target/max(dy,1.),.0034,.0195)
            q['across']=np.clip(target/max(dx,1.),.0021,.0075)
    finally:
        sc.frame_set(saved)

def _letterforms(parent,labels,font,frame):
    # Evaluate the original type curves once and wrap them onto the sphere.
    # Source wording, face and angular coordinates travel with each print.
    _type_scale(parent,labels,frame)
    folder=Path(__file__).resolve().parent/'fonts'
    faces={'focus':font,'settlement':bpy.data.fonts.load(str(folder/'Fraunces_700Bold.ttf'),check_existing=True),
           'neighbor':bpy.data.fonts.load(str(folder/'Oswald_700Bold.ttf'),check_existing=True)}
    tmp=bpy.data.curves.new('Atlas print master','FONT')
    tmp.align_x='CENTER'
    tmp.align_y='CENTER'
    tmp.resolution_u=8
    font_obj=bpy.data.objects.new('Atlas type matrix',tmp)
    bpy.context.scene.collection.objects.link(font_obj)
    try:
        for q in labels:
            tmp.font=faces[q['role']]
            tmp.space_character=1.045 if q['hero'] else 1.11
            tmp.body=q['text']
            dg=bpy.context.evaluated_depsgraph_get()
            ev=font_obj.evaluated_get(dg)
            mesh=bpy.data.meshes.new_from_object(ev)
            mesh.name='Letterforms | '+tmp.body
            v=np.empty(len(mesh.vertices)*3,dtype=np.float32)
            mesh.vertices.foreach_get('co',v)
            x,y,_=v.reshape((-1,3)).T.astype(float)
            x-=.5*(x.min()+x.max())
            y-=.5*(y.min()+y.max())
            # Optical correction for grazing incidence. The base stays curved and flush.
            height=y.max()-y.min()
            stretch=1.16 if q['role']=='neighbor' else 1.08
            x*=min(stretch*q['across']/height,(.031 if q['hero'] else .023)/(2*x.max()))
            y*=q['cap']/height
            # Compensate for the lateral lean near the edge of the lens.
            # Keep a little perspective and keep the baseline on the contour.
            x-=q['shear']*y
            # Ascenders, descenders and italic perspective change the apparent
            # glyph height. Refine the initial estimate using the real outlines.
            projected=[]
            trial=_sphere(q['u']+x,q['v']+_line(x,q)+y)*1.00060
            local=np.column_stack([trial,np.ones(len(x))])
            for vp in q.pop('views'):
                clip=local@vp
                xy=clip[:,:2]/clip[:,3:]
                if np.abs(xy).max()>=1:continue
                px=640*(xy[:,0]-xy[:,0].mean())
                py=360*xy[:,1]
                projected.append(np.ptp(py-np.polyval(np.polyfit(px,py,2),px)))
            if projected:
                y*=np.clip(q['target']/max(np.median(projected),1.),.76,1.30)
            q['hw']=max(abs(x.min()),x.max())
            q['hh']=max(abs(y.min()),y.max())
            v1=q['v']+_line(x,q)+y
            u1=q['u']+x
            points=_sphere(u1,v1)*1.00060
            mesh.vertices.foreach_set('co',points.astype(np.float32).ravel())
            mesh.update()
            o=_link(parent,'Print | '+q['text'],mesh)
            o['face']=Path(tmp.font.filepath).stem
            for key in ('text','u','v','begin','lift','hero','role'):
                o[key]=q[key]
            if q['hero']:
                rgb=(1.,.865,.585,1.)
                keys=[(q['begin'],0.),(q['begin']+.30,.77),(q['lift'],.98),(q['lift']+.20,0.)]
            else:
                rgb=(.57,.84,.77,1.) if q['role']=='neighbor' else (.56,.76,.87,1.)
                keys=[(q['begin'],0.),(q['begin']+.33,.70),(q['lift']-.10,.62),(q['lift']+.20,0.)]
            # Keep an entering or departing word blank while clipped by
            # the frame edge. Bake only the exposure times, never the mesh.
            vertices=np.column_stack([points,np.ones(len(points))])
            inside=[]
            for f,vp in q.pop('exposure').items():
                clip=vertices@vp
                if clip[:,3].min()>0 and np.max(np.abs(clip[:,:2]/clip[:,3:]))<.99:
                    inside.append(f)
            keys=[(frame(t),level) for t,level in keys]
            if len(inside)>=15:
                start,stop=inside[0],inside[-1]
                keys=[(start,0.),(max(start+5,keys[1][0]),keys[1][1]),
                      (min(stop-5,keys[2][0]),keys[2][1]),(stop,0.)]
            o.data.materials.append(_ink(q['text'],keys,int,'word',rgb))
    finally:
        bpy.data.objects.remove(font_obj,do_unlink=True)
        bpy.data.curves.remove(tmp)

def _levels(u,v,sites,labels):
    x=u+.034*np.sin(9*v+4*u)+.016*np.sin(22*v-4*u)+.0022*np.cos(72*u+44*v)
    y=v+.021*np.cos(10*u-3*v)+.010*np.sin(29*u+5*v)+.0026*np.sin(66*v-23*u)
    h=35.+2.2*np.sin(13*x+6*y)+1.74*np.cos(17*y-8*x)+.89*np.sin(32*x+18*y)+.35*np.cos(49*y-7*x)
    t=.5+.5*np.cos(x*7.+4.*y)
    base=np.array([.075,.160,.223])
    other=np.array([.052,.261,.273])
    rgb=base+(other-base)*t[:,:,None]
    for j,s in enumerate(sites):
        dx=u-s['u']
        dy=v-s['v']
        sx=dx+.007*np.sin(43*dy+7*dx+j)+.0026*np.cos(dx*69.-dy*21.)
        sy=dy-.051-.008*np.sin(31*dx+9*dy+1.4*j)+.0028*np.sin(53*dy+65*dx)
        r=np.sqrt((sx/1.27)**2+sy**2+.000034)
        island=42.60-98.*r+.09*np.sin(113*dx+27*dy)
        mix=_ease((.122-np.sqrt(dx**2+((dy-.023)/1.20)**2))/.059)
        h+=mix*(island-h)
        chan=LEXICON[s['word']][1]
        weight=_ease((.189-np.hypot(dx,dy-.005))/.144)
        rgb+=weight[:,:,None]*(np.array(chan)-rgb)
    # Tighter intervals preserve the concentric islands without altering the shell.
    h=35.+1.94*(h-35.)
    # Match the local isocurve tangent and curvature exactly to the printed baseline.
    # The center of each line of type sits at the middle of a band, never on its border.
    for q in labels:
        dx=u-q['u']
        dy=v-q['v']-_line(dx,q)
        z0=h[np.argmin(abs(v[:,0]-q['v'])),np.argmin(abs(u[0]-q['u']))]
        mid=math.floor(z0)+.5
        hw=q['hw']+.0022
        hh=q['hh']+.0015
        mask=_ease(1.-np.maximum(abs(dx)-hw,0.)/.018)*_ease(1.-np.maximum(abs(dy)-hh,0.)/.015)
        h+=mask*(mid+dy*(.35/hh)-h)
    # Smooth the interval field, protecting the wall of clean paper around each word.
    # Four binomial passes remove sharp plateaus at brush boundaries.
    for _ in range(4):
        h[1:-1] = .5*h[1:-1]+.25*(h[2:]+h[:-2])
        h[:,1:-1]=.5*h[:,1:-1]+.25*(h[:,2:]+h[:,:-2])
    clearance=np.ones_like(h)
    for q in labels:
        dx=u-q['u']
        dy=v-q['v']-_line(dx,q)
        mask=_ease(1.-np.maximum(abs(dx)-q['hw']-.0008,0.)/.0028)*_ease(1.-np.maximum(abs(dy)-q['hh']-.0009,0.)/.0029)
        clearance*=1.-mask
    margin=np.minimum(np.minimum(u+1.2,1.75-u),np.minimum(v+1.1,1.4-v))
    rgb*=_ease((margin-.025+.021*np.sin(9*u+7*v))/.26)[:,:,None]
    return h,rgb,clearance

def _paper(parent,sites,labels,frame):
    # Subdivide the flight corridor more finely than the distant horizon.
    def grid(lo,a,b,hi):
        return np.concatenate([np.linspace(x,y,math.ceil((y-x)/step),endpoint=False)
                            for x,y,step in [(lo,a,.013),(a,b,.0023),(b,hi,.013)]]+[[hi]])
    uu=grid(-1.20,-.39,.71,1.75)
    vv=grid(-1.10,-.24,.24,1.4)
    u,v=np.meshgrid(uu,vv)
    h,rgb,clearance=_levels(u,v,sites,labels)
    dy,dx=np.gradient(h,vv,uu)
    width=np.clip(np.hypot(dx,dy)*.000138,.002,.047)
    verts=_sphere(u.ravel(),v.ravel())
    ids=np.arange(u.size,dtype=np.int32).reshape(u.shape)
    faces=np.column_stack([s.ravel() for s in
                            [ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]]])
    mesh=bpy.data.meshes.new('Topography | constant-radius conformal chart')
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set('co',verts.astype(np.float32).ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype=np.int32))
    mesh.update()
    for key,vals in [('Cartogram',h),('Ink spacing',width),('Type clearance',clearance*_ease(np.hypot(dx,dy)/28.))]:
        a=mesh.attributes.new(key,'FLOAT','POINT')
        a.data.foreach_set('value',vals.astype(np.float32).ravel())
    rgba=np.column_stack([rgb.reshape(-1,3),np.ones(len(verts))])
    tint=mesh.color_attributes.new(name='Printing ink',type='FLOAT_COLOR',domain='POINT')
    tint.data.foreach_set('color',rgba.astype(np.float32).ravel())
    keys=[(41.,0.),(45.,1.),(68.4,1.),(69.8,0.)]
    for name,kind,r in [('Wash between contours','wash',1.00016),('Fine and index contours','lines',1.00025)]:
        mat=_ink(name,keys,frame,kind)
        ob=_link(parent,'Chart | '+name,mesh)
        ob.scale=(r,r,r)
        if not mesh.materials:
            mesh.materials.append(mat)
        ob.material_slots[0].link='OBJECT'
        ob.material_slots[0].material=mat
        ob['radius']=r
        ob['method']='Ink only. Constant radius. Co-registered with the word baselines.'
    return len(verts)

def build(parent,sites,frame,font):
    """Create two ink layers sharing one static chart, then controlled type."""
    labels=_labels(sites)
    _letterforms(parent,labels,font,frame)
    n=_paper(parent,sites,labels,frame)
    return dict(chart_vertices=n,printed_words=len(labels),anchors=[s['word'] for s in sites])
