"""Unit 8 cartography. Inputs use radians in the controller's X-right, Y-forward chart.

The scalar field supplies ink only. Every point is mapped onto the same spherical
surface at a fixed print register. No displacement or height map reaches geometry.
Words and their neighboring bands share an analytic baseline. This avoids a UV seam
or a camera-dependent projection while preserving the same location for takeoff.
"""
import math
import bpy
import numpy as np

# (left and right neighbors, tint in scene linear, local baseline slope)
LEXICON = {
    'man':     (('person', 'adult'),    (.112, .314, .300), .080),
    'brother': (('family', 'sibling'),  (.274, .146, .202), -.065),
    'king':    (('crown', 'royal'),     (.368, .233, .094), .06),
    'boat':    (('canoe', 'yacht'),     (.066, .301, .347), -.055),
    'house':   (('cabin', 'cottage'),   (.288, .233, .118), .07),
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
            k=op('MODULO',mid,3,-1200,-60,'Interval')
            major=op('LESS_THAN',k,.5,-1000,-60,'Index contour')
            width=op('MULTIPLY',major,.62,-800,-60,'Index line width')
            width=op('ADD',width,1.,-600,-60,'Stroke')
            grad=attr('Ink spacing',-830,-270)
            width=op('MULTIPLY',width,grad,-415,-60,'Constant angular width')
            value=op('DIVIDE',d,width,-220,200,'Pen')
            value=op('SUBTRACT',1.52,value,-35,200,'Edge softness')
            value=op('MAXIMUM',value,0.,155,200,'Outside line')
            value=op('MINIMUM',value,1.,340,200,'Inside line')
            w=op('MULTIPLY',major,.36,-100,0,'Index brightness')
            w=op('ADD',w,.51,100,0,'Minor brightness')
            value=op('MULTIPLY',value,w,525,200,'Isolines')
            opacity=attr('Type clearance',310,-320)
            value=op('MULTIPLY',value,opacity,530,420,'Protect type')
        else:
            # Deliberately discrete, low-contrast ink washes between neighboring lines.
            h=op('FLOOR',h,None,-1430,200,'Band index')
            c=op('MULTIPLY',h,1.04719755,-1240,200,'Six washes')
            c=op('COSINE',c,None,-1050,200,'Wash')
            c=op('MULTIPLY',c,.044,-860,200,'Tone')
            value=op('ADD',c,.079,-665,200,'Shade')
        # Tint already includes a smooth, irregular falloff at the chart's outer limits.
        rgb=tint
        a=node('Value',520,-130,'Chart exposure').outputs[0]
        _track(a,sequence,frame)
        power=op('MULTIPLY',value,a,710,200,'Visible ink')
    else:
        power=node('Value',720,20,'Print exposure').outputs[0]
        _track(power,sequence,frame)
    em=node('Emission',930,200,'Printed color')
    put(em.inputs[0],rgb)
    put(em.inputs[1],power)
    clear=node('BsdfTransparent',930,0,'Clear space')
    add=node('AddShader',1140,140,'Over spherical paper')
    put(add.inputs[0],clear.outputs[0]); put(add.inputs[1],em.outputs[0])
    out=node('OutputMaterial',1330,140,'Cartography')
    put(out.inputs[0],add.outputs[0])
    return m

def _line(x, q):
    return q['slope']*x + q['curve']*x*x

def _labels(sites):
    # Ink, not a row of floating captions. Each belongs to one topographical region.
    labels=[]
    def word(text,u,v,start,lift,slope,curve,hero=False,cap=.0106):
        labels.append(dict(text=text,u=u,v=v,begin=start,lift=lift,slope=slope,
                           curve=curve,hero=hero,cap=cap))
    for i,s in enumerate(sites):
        subject=s['word']
        pair,_,slope=LEXICON[subject]
        pair=s.get('neighbors',pair)
        end=min(s['lift']+.34,s['hit']-.045)
        u,v=s['u'],s['v']
        # Let the next neighborhood enter the frame before exposing its ink.
        first,last=s['neighbor_starts']; onset=s['start']
        word(subject,u,v,onset,end,slope,3.55,True,.0145)
        word(pair[0],u-.043,v-.025,first,s['land']-.04,-.18,2.45)
        word(pair[1],u+.043,v-.022,last,s['land']+.15,.19,2.95)
    for text,u,v,a,b,slope in (
        ('village',-.244,-.125,44.52,45.67,-.18),
        ('town',-.167,-.117,44.49,45.80,.12),
        ('city',-.201,-.145,44.94,45.99,.085),
        ('street',-.142,-.147,45.10,46.36,.20),
        ('people',-.219,-.091,45.67,47.12,-.12)):
        word(text,u,v,a,b,slope,3.2,cap=.0119)
    return labels

def _letterforms(parent,labels,font,frame):
    # Evaluate native Lora curves only once, then wrap their meshes on the sphere.
    # Retain source wording and chart positions as inspectable named properties.
    tmp=bpy.data.curves.new('Atlas print master','FONT')
    tmp.font=font
    tmp.align_x='CENTER'
    tmp.align_y='CENTER'
    tmp.resolution_u=5
    tmp.space_character=1.05
    font_obj=bpy.data.objects.new('Atlas type matrix',tmp)
    bpy.context.scene.collection.objects.link(font_obj)
    try:
        for q in labels:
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
            scale=q['cap']/(y.max()-y.min())
            x*=min(scale*.9,(.057 if q['hero'] else .036)/(2*x.max()))
            y*=scale*1.14
            q['hw']=max(abs(x.min()),x.max())
            q['hh']=max(abs(y.min()),y.max())
            v1=q['v']+_line(x,q)+y
            u1=q['u']+x
            points=_sphere(u1,v1)*1.00060
            mesh.vertices.foreach_set('co',points.astype(np.float32).ravel())
            mesh.update()
            o=_link(parent,'Print | '+q['text'],mesh)
            for key in ('text','u','v','begin','lift','hero'):
                o[key]=q[key]
            if q['hero']:
                rgb=(1.52,1.20,.70,1.)
                keys=[(q['begin'],0.),(q['begin']+.30,.77),(q['lift'],1.05),(q['lift']+.20,0.)]
            else:
                rgb=(.56,.86,.78,1.)
                keys=[(q['begin'],0.),(q['begin']+.36,.63),(q['lift']-.10,.57),(q['lift']+.20,0.)]
            o.data.materials.append(_ink(q['text'],keys,frame,'word',rgb))
    finally:
        bpy.data.objects.remove(font_obj,do_unlink=True)
        bpy.data.curves.remove(tmp)

def _levels(u,v,sites,labels):
    x=u+.034*np.sin(9*v+4*u)+.016*np.sin(22*v-4*u)+.0022*np.cos(72*u+44*v)
    y=v+.021*np.cos(10*u-3*v)+.010*np.sin(29*u+5*v)+.0026*np.sin(66*v-23*u)
    h=35.+2.2*np.sin(13*x+6*y)+1.74*np.cos(17*y-8*x)+.89*np.sin(32*x+18*y)+.35*np.cos(49*y-7*x)
    t=.5+.5*np.cos(x*7.+4.*y)
    base=np.array([.163,.168,.255])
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
    # Match the local isocurve tangent and curvature exactly to the printed baseline.
    # The center of each line of type sits at the middle of a band, never on its border.
    for q in labels:
        dx=u-q['u']
        dy=v-q['v']-_line(dx,q)
        z0=h[np.argmin(abs(v[:,0]-q['v'])),np.argmin(abs(u[0]-q['u']))]
        mid=math.floor(z0)+.5
        if q['hero']:
            mid=37.5
        hw=q['hw']+.002
        hh=q['hh']+.001
        mask=_ease(1.-np.maximum(abs(dx)-hw,0.)/.022)*_ease(1.-np.maximum(abs(dy)-hh,0.)/.018)
        h+=mask*(mid+dy*(.31/hh)-h)
    # Smooth the interval field, protecting the wall of clean paper around each word.
    # Four binomial passes remove sharp plateaus at brush boundaries.
    for _ in range(4):
        h[1:-1] = .5*h[1:-1]+.25*(h[2:]+h[:-2])
        h[:,1:-1]=.5*h[:,1:-1]+.25*(h[:,2:]+h[:,:-2])
    clearance=np.ones_like(h)
    for q in labels:
        dx=u-q['u']
        dy=v-q['v']-_line(dx,q)
        mask=_ease(1.-np.maximum(abs(dx)-q['hw'],0.)/.0045)*_ease(1.-np.maximum(abs(dy)-q['hh']-.001,0.)/.0039)
        clearance*=1.-.98*mask
    margin=np.minimum(np.minimum(u+1.2,1.75-u),np.minimum(v+1.1,1.4-v))
    rgb*=_ease((margin-.025+.021*np.sin(9*u+7*v))/.26)[:,:,None]
    return h,rgb,clearance

def _paper(parent,sites,labels,frame):
    # Subdivide the flight corridor more finely than the distant horizon.
    def grid(lo,a,b,hi):
        return np.concatenate([np.linspace(x,y,math.ceil((y-x)/step),endpoint=False)
                            for x,y,step in [(lo,a,.013),(a,b,.0034),(b,hi,.013)]]+[[hi]])
    uu=grid(-1.20,-.46,.82,1.75)
    vv=grid(-1.10,-.36,.47,1.4)
    u,v=np.meshgrid(uu,vv)
    h,rgb,clearance=_levels(u,v,sites,labels)
    dy,dx=np.gradient(h,vv,uu)
    width=np.clip(np.hypot(dx,dy)*.000230,.0035,.04)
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
