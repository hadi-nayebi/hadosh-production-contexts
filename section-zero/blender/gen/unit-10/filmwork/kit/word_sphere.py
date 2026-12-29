"""Hadosh Academy • Word Sphere.

The graph and solver use only the Python standard library. Blender is loaded
on demand by build(). Lengths are world units in the outside view. +X ends
at boat. No camera, speech, timing, render or global scene setup is required.
"""
from __future__ import annotations
import collections
import hashlib
import json
import math
import os
import re
from pathlib import Path

RADIUS = 32.42840701566277
ZERO = (0.,0.,0.)
# Local map distances from the same survey as the inward ride.
STATIONS = (0.,4.68/RADIUS,11.45/RADIUS,20.93/RADIUS,28.66/RADIUS,1.)
# azimuth in the picture, elevation out of the screen, group tint.
ROLE = {
    'nouns':        (65,10,'#ffbd69'),
    'verbs':        (-54,16,'#64d7ff'),
    'adjectives':   (148,11,'#69e7c0'),
    'adverbs':      (-128,-10,'#b59cf5'),
    'pronouns':     (112,61,'#f88ca8'),
    'determiners':  (42,-59,'#9be6ae'),
    'prepositions': (-163,-53,'#71b6ff'),
    'conjunctions': (-98,70,'#f39b76'),
    'interjections':(-12,-33,'#ffe184')
}
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def length(a): return math.sqrt(dot(a,a))
def mul(a,s): return tuple(x*s for x in a)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def mix(a,b,f): return tuple(x+(y-x)*f for x,y in zip(a,b))
def unit(a):
    size=length(a)
    if size<1e-10: raise ValueError('Undefined unit direction')
    return mul(a,1./size)
def average(ps):
    ps=list(ps)
    return unit(tuple(map(sum,zip(*ps))))
def angle(az,el):
    a,b=map(math.radians,(az,el))
    return (math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b))
def slerp(a,b,f):
    q=max(-1.,min(1.,dot(a,b)))
    if q>.99995: return unit(mix(a,b,f))
    if q<-.99999: raise ValueError('Antipodal bearings need a directed waypoint')
    theta=math.acos(q)
    u=math.sin(theta*(1.-f))/math.sin(theta)
    v=math.sin(theta*f)/math.sin(theta)
    return tuple(x*u+y*v for x,y in zip(a,b))
def rgb(h,power=1.):
    if isinstance(h,str):
        h=h.lstrip('#');return tuple((int(h[i:i+2],16)/255.)**2.2*power for i in (0,2,4))+(1.,)
    return tuple(k*power for k in h[:3])+(h[3] if len(h)>3 else 1.,)
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.casefold()).strip('-')
def _signature(obj):
    s=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))
    return hashlib.sha256(s.encode('utf8')).hexdigest()

def sphere_points(count):
    """Equal-area spiral, rigidly rotated so the first point is exactly +X."""
    x0=1.-1./count
    y0=math.sqrt(1.-x0*x0)
    vals=[(1.,0.,0.)]
    for i in range(1,count):
        x=1.-(2*i+1)/count
        a=i*math.pi*(3.-math.sqrt(5))
        y=math.sqrt(1.-x*x)*math.cos(a)
        z=math.sqrt(1.-x*x)*math.sin(a)
        vals.append((x0*x+y0*y,x0*y-y0*x,z))
    return vals

def route(g,word):
    """Root through the incoming edge IDs, including the terminal word ID."""
    if word.casefold() in g['index']:word=g['index'][word.casefold()]
    elif word not in g['nodes']:raise KeyError(word)
    result=[]
    while word is not None:
        result.append(word)
        word=g['nodes'][word]['parent']
    return list(reversed(result))
def direction(g,word):
    return tuple(g['nodes'][route(g,word)[-1]]['direction'])
def position(g,word):
    return tuple(g['nodes'][route(g,word)[-1]]['xyz'])
def union(g,words):
    if isinstance(words,str):words=[words]
    return list(dict.fromkeys(i for word in words for i in route(g,word)[1:]))
def physical_union(g,words):
    if isinstance(words,str):words=[words]
    return list(dict.fromkeys(k for w in words for k in physical_route(g,w)[1:]))
def _role(name):
    key=slug(name)
    return key if key in ROLE else key+'s' if key+'s' in ROLE else key
def _read(src):
    if isinstance(src,(str,os.PathLike)):
        return json.loads(Path(src).read_text(encoding='utf8'))
    return src

def _base(src,radius):
    g=dict(schema='Hadosh.WordSphere.1',radius=float(radius),basis=['boat','up','toward observer'],
           source_sha256=_signature(src),index={},nodes={},vocabulary=src['words'],
           purpose='Illustrative word relationships. One chosen reading per word form.')
    nodes=g['nodes']
    def node(k,label,parent,level,trunk):
        if k not in nodes:
            nodes[k]=dict(label=label,parent=parent,children=[],word_count=0,level=level,trunk=trunk)
            if parent is not None:nodes[parent]['children'].append(k)
        return nodes[k]
    node('origin','common origin',None,0,None)
    for row in src['words']:
        w=row['word'].strip()
        key=w.casefold()
        if key in g['index']:raise ValueError('Repeated word form: '+w)
        parts=[x.strip() for x in row['path']]
        if parts[-1].casefold()!=key:raise ValueError('Path ends at a different word: '+w)
        parts[0]=_role(parts[0])
        if parts[0] not in ROLE:raise ValueError('Unknown role '+parts[0])
        if not (2<=len(parts)<=5):raise ValueError('Expected one to four grouping levels for '+w)
        p='origin'
        nodes[p]['word_count']+=1
        for j,part in enumerate(parts[:-1]):
            k=('grammar:','meaning:','family:','neighborhood:')[j]+'/'.join(map(slug,parts[:j+1]))
            node(k,part,p,j+1,parts[0])['word_count']+=1
            p=k
        k='word:'+key
        g['index'][key]=k
        r=node(k,w,p,5,parts[0])
        r.update(word_count=1,word_id=row.get('id',key),priority=row.get('visual_priority',0))
    for row in nodes.values():row['children'].sort()
    return g

def _partition(indices,centers,sizes,points,forced):
    """Capacitated angular assignment with fixed lesson addresses.

    Start with high-affinity edges and exchange conflicting pairs until no
    pair improves the occupied angular sectors. Never split a fixed address.
    """
    buckets={k:[] for k in centers}
    free=set(indices)
    for i,k in forced.items():
        if i in free:
            free.remove(i)
            buckets[k].append(i)
    rows={i:{k:dot(points[i],c) for k,c in centers.items()} for i in free}
    for _,i,k in sorted((-c,i,k) for i,s in rows.items() for k,c in s.items()):
        if i in free and len(buckets[k])<sizes[k]:
            buckets[k].append(i);free.remove(i)
    if free:raise RuntimeError('Insufficient family capacity')
    groups=sorted(buckets)
    # For each pair of sectors the most profitable exchange is separable.
    for _ in range(18):
        changes=0
        for a,j in enumerate(groups):
            for k in groups[a+1:]:
                s=max(((rows[i][k]-rows[i][j],i) for i in buckets[j] if i in rows),default=None)
                t=max(((rows[i][j]-rows[i][k],i) for i in buckets[k] if i in rows),default=None)
                if s and t and s[0]+t[0]>1e-8:
                    buckets[j].remove(s[1]);buckets[k].remove(t[1])
                    buckets[j].append(t[1]);buckets[k].append(s[1])
                    changes+=1
        if not changes:break
    return buckets

def solve(source,radius=RADIUS):
    """Resolve vocabulary and immutable endpoint addresses. No Blender dependency."""
    src=_read(source)
    if src.get('schema')=='Hadosh.WordSphere.1':return src
    g=_base(src,radius)
    nodes=g['nodes']
    n=len(g['index'])
    if n!=500 or len(nodes['origin']['children'])!=9:
        raise ValueError('Expected 500 distinct forms and 9 grammatical roles')
    points=sphere_points(n)
    forced={}
    # Familiar words keep priority for the outside composition. Their endpoints
    # remain authentic members of the same evenly distributed point field.
    targets={'boat':(0,0),'house':(-17,14),'canoe':(15,10),'kayak':(20,17),
             'yacht':(24,-6),'idea':(44,-13),'invention':(11,-12),'vessel':(8,-7),
             'houses':(-21,7),'cabin':(-14,27),'cottage':(-25,18),'castle':(-24,32),
             'hut':(-6,16),'new':(133,17),'useful':(157,6),'clever':(171,19)}
    for w,(az,el) in targets.items():
        if w not in g['index']:continue
        desired=angle(az,el)
        idx=max((i for i in range(n) if i not in forced),key=lambda i:dot(desired,points[i]))
        forced[idx]=route(g,w)
    main=route(g,'boat')
    if len(main)!=5 or [slug(nodes[i]['label']) for i in main[1:]]!=['nouns','idea','invention','boat']:
        raise ValueError('The boat route must be nouns > idea > invention > boat')
    if route(g,'house')[:4]!=main[:4]:
        raise ValueError('Boat and house must depart at invention')
    preferred={main[1]:angle(65,10),main[2]:angle(44,-13),main[3]:angle(11,-12)}
    preferred['family:nouns/idea/design']=angle(44,-13)
    g['boat_landmark']=list(mul(angle(17,5),STATIONS[4]*radius))
    for name in nodes['origin']['children']:
        preferred[name]=angle(*ROLE[nodes[name]['trunk']][:2])
    for k,row in nodes.items():
        if row['level']==4 and row['parent']==main[3]:
            if slug(row['label']) in ('boat','boats','vessel','vessels'):
                preferred[k]=angle(17,5)
            elif slug(row['label']) in ('house','houses'):
                preferred[k]=angle(-8,8)
    g['selected_route']=main
    def plant(k,idx):
        node=nodes[k];level=node['level']
        if len(idx)!=node['word_count']:raise RuntimeError('Partition mismatch')
        if level==0:aim=ZERO
        elif level==5:
            aim=points[idx[0]];node['address']=idx[0]
        elif k in preferred:aim=preferred[k]
        else:aim=average(points[i] for i in idx)
        node['direction']=list(aim)
        node['xyz']=list(mul(aim,STATIONS[level]*radius))
        children=node['children']
        if not children:return
        locked={i:path[path.index(k)+1] for i,path in forced.items() if k in path}
        groups=[c for c in children if nodes[c]['level']!=5]
        terminals=[c for c in children if nodes[c]['level']==5]
        if not groups:
            occupied=set(locked.values())
            pool=sorted(i for i in idx if i not in locked)
            for i,c in locked.items():plant(c,[i])
            rest=sorted([c for c in terminals if c not in occupied],
                        key=lambda c:(-nodes[c]['priority'],c))
            for c,i in zip(rest,pool):plant(c,[i])
            return
        centers={c:preferred[c] for c in children if c in preferred}
        for c in children:
            anchors=[points[i] for i in idx if locked.get(i)==c]
            if c not in centers and anchors:centers[c]=average(anchors)
        remaining=sorted([c for c in children if c not in centers],
                         key=lambda c:(-nodes[c]['word_count'],c))
        pool=sorted(i for i in idx if i not in locked)
        for c in remaining:
            if centers:
                seat=min(pool,key=lambda i:max(dot(points[i],d) for d in centers.values()))
            else:seat=max(pool,key=lambda i:dot(points[i],aim))
            pool.remove(seat)
            centers[c]=points[seat]
        quotas={c:nodes[c]['word_count'] for c in children}
        for j in range(3):
            bins=_partition(idx,centers,quotas,points,locked)
            for c,items in bins.items():
                centroid=average(points[i] for i in items)
                centers[c]=slerp(preferred[c],centroid,.39) if c in preferred else centroid
        for c in children:plant(c,bins[c])
    plant('origin',list(range(n)))
    g['geometry_sha256']=_signature(nodes)
    return g

def _segment(a,b,count):
    r0,r1=length(a),length(b)
    if not r0:
        return [mul(b,i/count) for i in range(count+1)]
    if r1<=r0:raise ValueError('Edge must increase radius')
    u,v=unit(a),unit(b)
    return [mul(slerp(u,v,s*s*(3.-2.*s)),r0+(r1-r0)*s) for s in (i/count for i in range(count+1))]

BOAT_LOCAL='neighborhood:nouns/idea/invention/boat'
def physical_route(g,word):
    """Return distinct physical edges, including the fleet's shared waypoint."""
    result=route(g,word)
    if result[-1]=='word:boat' and BOAT_LOCAL in g['nodes']:
        result.insert(-1,BOAT_LOCAL)
    return result

def edge_points(g,node_id,steps=None,trim=False,physical=False):
    """Independent centerline for one edge. Tangent continuity at junctions."""
    r=g['nodes'][node_id]
    p=tuple(g['nodes'][r['parent']]['xyz'])
    q=tuple(r['xyz'])
    if node_id=='word:boat':
        middle=g['boat_landmark']
        pts=_segment(middle,q,steps or 32)
        if not physical or BOAT_LOCAL not in g['nodes']:
            pts=_segment(p,middle,steps or 28)[:-1]+pts
    else:
        pts=_segment(p,q,steps or (18 if r['level']==5 else 28))
    if trim and r['level']==5:
        # The shaft extends into the cone to avoid a gap from oblique angles.
        d=direction(g,node_id)
        h=head_scale(g,node_id)[1]
        end=sub(q,mul(d,.84*h))
        while len(pts)>2 and length(pts[-2])>length(end)-.08*h:pts.pop()
        pts[-1]=end
    return pts
def path_points(g,word):
    pts=[]
    for i in route(g,word)[1:]:
        edge=edge_points(g,i)
        pts.extend(edge[1:] if pts else edge)
    return pts

def width(g,k):
    """Cross-section of the outgoing bundle. All active families taper."""
    r=g['nodes'][k]
    base=g['radius']/RADIUS
    return base*(.059*math.sqrt(r['word_count'])+.021*(5-r['level']))

def head_scale(g,k):
    s=g['radius']/RADIUS
    if g['nodes'][k].get('priority',0)>=3:return (.271*s,.792*s)
    return (.217*s,.632*s)

def validate(graph):
    g=_read(graph);nodes=g['nodes'];R=g['radius']
    assert _signature(nodes)==g['geometry_sha256']
    assert len(g['index'])==500 and len(nodes['origin']['children'])==9
    assert nodes['origin']['xyz']==[0.,0.,0.]
    assert len(nodes)==len(set().union(*(route(g,w) for w in g['index'])))
    assert len(set(nodes[k]['address'] for k in g['index'].values()))==500
    assert position(g,'boat')==(R,0.,0.)
    assert route(g,'boat')[:4]==route(g,'house')[:4]
    minimum=2.;peak=0.;terminal=[]
    for k,r in nodes.items():
        if k=='origin':continue
        x=nodes[r['parent']]
        assert k in x['children']
        assert abs(length(r['xyz'])-R*STATIONS[r['level']])<1.e-7
        assert r['level']>x['level']
        assert width(g,k)<width(g,r['parent'])
        if r['children']:
            assert r['word_count']==sum(nodes[n]['word_count'] for n in r['children'])
        else:
            terminal.append(r['direction'])
            assert r['level']==5 and r['word_count']==1
        for trim in [True,False]:
            pts=edge_points(g,k,trim=trim)
            assert length(sub(pts[0],x['xyz']))<1.e-7
            if not trim or r['children']:assert length(sub(pts[-1],r['xyz']))<1.e-7
            assert all(length(a)<length(b) for a,b in zip(pts,pts[1:]))
        if x['level']>0:peak=max(peak,math.acos(max(-1,min(1,dot(x['direction'],r['direction'])))))
    minimum=min(math.acos(min(1.,dot(v,w))) for i,v in enumerate(terminal) for w in terminal[:i])
    assert math.degrees(minimum)>5.
    return {'directions':len(terminal),'trunks':9,'edges':len(nodes)-1,
            'smallest_tip_separation_degrees':round(math.degrees(minimum),4),
            'largest_branch_turn_degrees':round(math.degrees(peak),4),
            'geometry_sha256':g['geometry_sha256']}

# Blender is deliberately isolated below. Importing this module in plain
# Python does not touch any scene or require bpy, NumPy or SciPy.
def _ink(label):
    import bpy
    mat=bpy.data.materials.new(label+' | branch ink')
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear(); add,link=tree.nodes.new,tree.links.new
    obj=add('ShaderNodeObjectInfo')
    emit=add('ShaderNodeEmission');emit.location=(180,70)
    transparent=add('ShaderNodeBsdfTransparent');transparent.location=(180,-110)
    mixnode=add('ShaderNodeMixShader');mixnode.location=(440,90)
    out=add('ShaderNodeOutputMaterial');out.location=(670,90)
    link(obj.outputs['Color'],emit.inputs[0]);link(obj.outputs['Alpha'],mixnode.inputs[0])
    link(transparent.outputs[0],mixnode.inputs[1]);link(emit.outputs[0],mixnode.inputs[2])
    link(mixnode.outputs[0],out.inputs['Surface'])
    return mat

def _defaults(label,material):
    import bpy,bmesh
    result={}
    for name in ('Shared head','Origin'):
        bm=bmesh.new()
        if name=='Origin':
            bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1.)
        else:
            bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=14,
                                 radius1=1.,radius2=0.,depth=1.)
            for point in bm.verts:point.co.z+=.5
        mesh=bpy.data.meshes.new(label+' | '+name);bm.to_mesh(mesh);bm.free()
        mesh.materials.append(material);result[name]=mesh
    return result

def _new(name,data,parent,collection,location=ZERO,color=None):
    import bpy
    o=bpy.data.objects.new(name,data);collection.objects.link(o)
    if parent is not None:o.parent=parent
    o.rotation_mode='QUATERNION'
    o.location=location
    if color is not None:o.color=color
    if data is None:o.empty_display_type='PLAIN_AXES';o.empty_display_size=.115
    o.visible_shadow=False
    return o

def _curve(name,points,r0,r1,material):
    import bpy
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D';data.bevel_depth=r0;data.bevel_resolution=1
    data.twist_mode='MINIMUM';data.use_fill_caps=True
    data.bevel_factor_mapping_end='RESOLUTION'
    spline=data.splines.new('POLY');spline.points.add(len(points)-1)
    spline.points.foreach_set('co',[x for p in points for x in (*p,1.)])
    # Taper follows the outgoing bundle even when the next level contains
    # only one child. A six-side bevel avoids a flat screen-space ribbon.
    values=[]
    for j in range(len(points)):
        f=j/(len(points)-1)
        values.append(1.-(1.-r1/r0)*f*f*(3.-2.*f))
    spline.points.foreach_set('radius',values)
    data.materials.append(material)
    return data

def _shade(node):
    # Depth is measured in the fixed outside survey. There is no hidden
    # camera dependency and the tree remains useful from another viewpoint.
    level=node['level'];c=rgb(ROLE[node['trunk']][2])
    z=node['direction'][2]
    h=int(hashlib.sha1(node['label'].encode()).hexdigest()[:5],16)%17
    power=(.65+.191*z)*(1.+.019*(h-8))
    if level==1:power*=1.29
    if level==5:power*=.93
    c=mix(c,(1.,.962,.787,1.),.09 if level<4 else .185)
    return rgb(c,power)

def _key(data,path,frame,value):
    setattr(data,path,value)
    data.keyframe_insert(data_path=path,frame=round(frame))
def _alpha(o,f,a):
    o.color[3]=a;o.keyframe_insert(data_path='color',index=3,frame=round(f))
def _show(o,at,off=None):
    for attr in ('hide_render','hide_viewport'):
        _key(o,attr,at-1,True);_key(o,attr,at,False)
        if off is not None:_key(o,attr,off,True)

class WordSphere:
    """Native editable joints, curves and terminals. No render-time script."""
    def __init__(self,graph,parent=None,profiles=None,name='Word Sphere'):
        import bpy
        from mathutils import Vector as V
        self.graph=g=graph
        self.name=name
        self.nodes={k:tuple(v['xyz']) for k,v in g['nodes'].items()}
        self.edges={};self.heads={};self.joints={};self.groups={}
        self.collection=col=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
        self.root=root=_new(name+' | Common origin',None,parent,col)
        root.empty_display_type='CIRCLE';root.empty_display_size=.49
        root['sphere_id']='origin'
        root['sphere_radius']=g['radius'];root['word_count']=len(g['index'])
        root['geometry_sha256']=g['geometry_sha256']
        root['schema']=g['schema']
        root['grammar_roles']=len(g['nodes']['origin']['children'])
        self.joints['origin']=root
        data=bpy.data.texts.new(name+' • Reference.json')
        data.write(json.dumps(g,ensure_ascii=False,sort_keys=True,separators=(',',':')))
        data.use_fake_user=True
        root['reference_text']=data.name
        # Keep the reference reachable when appending the collection.
        root['reference']=data
        self.material=material=_ink(name)
        self.profiles=profiles or _defaults(name,material)
        self.origin=_new(name+' | Center',self.profiles['Origin'],root,col,ZERO,(2.3,1.63,.72,1))
        self.origin.scale=(.029*g['radius'],)*3
        self.origin['sphere_id']='origin'
        for trunk in g['nodes']['origin']['children']:
            role=g['nodes'][trunk]['trunk']
            c=bpy.data.collections.new(name+' | '+role)
            col.children.link(c);self.groups[role]=c
        for k,node in sorted(g['nodes'].items(),key=lambda pair:(pair[1]['level'],pair[0])):
            if k=='origin':continue
            n=node['level']
            role=node['trunk']
            c=self.groups[role]
            parent_id=node['parent']
            if k=='word:boat' and BOAT_LOCAL in self.nodes:
                parent_id=BOAT_LOCAL
            joint0=self.joints[parent_id]
            p=self.nodes[parent_id]
            delta=sub(self.nodes[k],p)
            joint=_new('WS pivot • '+k,None,joint0,c,delta)
            joint['sphere_id']=k
            joint['parent_id']=parent_id
            joint['direction']=node['direction']
            self.joints[k]=joint
            r=width(g,k)
            points=[sub(a,p) for a in edge_points(g,k,trim=True,physical=True)]
            # Thick common trunks divide into tapering branches. There is a
            # single stored edge for each shared route segment.
            data=_curve('WS spline • '+k,points,r*1.14,r*.85,material)
            shade=_shade(node)
            curve=_new('WS branch • '+k,data,joint0,c,ZERO,shade)
            curve['sphere_id']=k;curve['depth']=n
            curve['terminal_count']=node['word_count']
            self.edges[k]=curve
            if n==5:
                w=node['label'].casefold()
                d=node['direction'];w0,h=head_scale(g,k)
                head=_new('WS tip • '+w,self.profiles['Shared head'],joint,c,
                          mul(d,-h),rgb(shade,1.55))
                head.rotation_quaternion=V(d).to_track_quat('Z','Y')
                head.scale=(w0,w0,h);head['sphere_id']=k
                head['word_id']=node['word_id'];head['word']=node['label']
                self.heads[w]=head
        root['physical_edges']=len(self.edges)
        self.overlays=[]

    @classmethod
    def from_root(cls,root):
        """Rebind a saved or appended asset. Selection overlays stay separate."""
        import bpy
        self=cls.__new__(cls)
        self.root=root
        self.collection=root.users_collection[0]
        self.name=self.collection.name
        self.graph=g=read_embedded(root)
        self.nodes={k:tuple(v['xyz']) for k,v in g['nodes'].items()}
        self.heads={};self.edges={};self.joints={};self.overlays=[]
        self.groups={}
        for ob in self.collection.all_objects:
            key=ob.get('sphere_id')
            if key is None or key not in self.nodes:continue
            if ob.get('selected_words'):
                self.overlays.append(ob)
            elif ob.type=='EMPTY':
                self.joints[key]=ob
            elif ob.type=='CURVE':
                self.edges[key]=ob
                self.groups[g['nodes'][key]['trunk']]=ob.users_collection[0]
            elif key=='origin':
                self.origin=ob
            elif key.startswith('word:'):self.heads[key[5:]]=ob
        self.joints['origin']=root
        self.material=next(iter(self.edges.values())).data.materials[0]
        self.profiles={'Shared head':self.heads['boat'].data,'Origin':self.origin.data}
        if len(self.heads)!=500 or len(self.edges)!=len(self.nodes)-1:
            raise ValueError('Collection is missing native branches or word tips')
        return self

    def elements(self):
        """All base drawable objects. Empty controls and overlays are separate."""
        yield 'origin',self.origin
        yield from self.edges.items()
        for w,o in self.heads.items():yield self.graph['index'][w],o

    def route(self,word):return physical_route(self.graph,word)
    def direction(self,word):return direction(self.graph,word)
    def path(self,word):return path_points(self.graph,word)

    def select(self,words):
        """Unique native curves and heads in shared prefix order."""
        if isinstance(words,str):words=[words]
        for k in dict.fromkeys(k for word in words for k in self.route(word)[1:]):
            yield self.edges[k]
            if k.startswith('word:'):yield self.heads[k[5:]]

    def reveal(self,frames,skip=()):
        """Fade in by level. frames maps level to (begin, end) in frames.
        Skip is a set of node IDs, useful for routes already on screen.
        """
        for k,o in self.elements():
            level=self.graph['nodes'][k]['level']
            if k in skip or level not in frames:continue
            a,b=frames[level];opacity=o.color[3]
            _show(o,a);_alpha(o,a,0.);_alpha(o,b,opacity)

    def highlight(self,words,name='Selection',color=(1.8,1.5,.78,1.),
                  start_frame=None,finish_frame=None,hide_frame=None,thickness=1.24):
        """Trace one or several words once per shared edge.

        Optional start and finish are native frames. With no timing, leave
        an editable static overlay. Underlying word and branch data is intact.
        """
        import bpy
        if isinstance(words,str):words=[words]
        paths=[self.route(w)[1:] for w in words]
        if not paths:raise ValueError('Select a word or a branch ID')
        if start_frame is not None and (finish_frame is None or finish_frame<=start_frame):
            raise ValueError('Trace needs a later finish_frame')
        if hide_frame is not None and (finish_frame is None or hide_frame<=finish_frame):
            raise ValueError('hide_frame must follow finish_frame')
        selection=bpy.data.collections.new(self.name+' | '+name)
        self.collection.children.link(selection)
        results=[]
        for k in dict.fromkeys(i for path in paths for i in path):
            node=self.graph['nodes'][k]
            source=self.edges[k]
            r=source.data.bevel_depth
            data=source.data.copy();data.name=name+' • '+k
            data.animation_data_clear()
            data.bevel_depth=max(r*thickness,.118*self.graph['radius']/RADIUS)
            data.bevel_factor_end=1.
            o=_new(name+' • '+k,data,source.parent,selection,ZERO,rgb(color))
            parts=[o]
            if k.startswith('word:'):
                h=self.heads[k[5:]]
                head=_new(name+' • tip '+k[5:],h.data,h.parent,selection,h.location,rgb(color))
                head.rotation_quaternion=h.rotation_quaternion
                head.scale=(h.scale.x*thickness,h.scale.y*thickness,h.scale.z)
                parts.append(head)
            for item in parts:
                item['sphere_id']=k;item['selected_words']=','.join(words)
            if start_frame is not None:
                # Progress by radius to guarantee synchronized arrival for
                # routes with and without an intermediate magnified family.
                f0=length(self.nodes[source.parent['sphere_id']])/self.graph['radius'] if source.parent!=self.root else 0.
                f1=length(self.nodes[k])/self.graph['radius']
                a=start_frame+(finish_frame-start_frame)*f0
                b=max(a+1.,start_frame+(finish_frame-start_frame)*f1)
                _key(data,'bevel_factor_end',a,.00001)
                _key(data,'bevel_factor_end',b,1.)
                for fc in data.animation_data.action.fcurves:
                    for point in fc.keyframe_points:point.interpolation='LINEAR'
                _show(o,a,hide_frame)
                if len(parts)>1:_show(parts[-1],b-1,hide_frame)
                if hide_frame is not None:
                    for item in parts:
                        _alpha(item,max(b,hide_frame-10),item.color[3]);_alpha(item,hide_frame,0.)
            results.extend(parts)
        self.overlays.extend(results)
        return results

def verify_native(rig,tolerance=2.e-4):
    """Evaluate world-space apexes against the exact declared sphere after a reload.

    Does not render or modify any animation. Use a fully assembled frame
    if the caller intentionally animates any endpoint transforms.
    """
    import bpy
    from mathutils import Vector as V
    bpy.context.view_layer.update()
    inv=rig.root.matrix_world.inverted()
    g=rig.graph
    assert g['geometry_sha256']==rig.root['geometry_sha256']
    assert len(rig.heads)==500 and len(rig.joints)==len(g['nodes'])
    worst_joint=0.;worst_tip=0.;worst_start=0.
    for k,joint in rig.joints.items():
        v=(inv@joint.matrix_world).translation
        worst_joint=max(worst_joint,(v-V(rig.nodes[k])).length)
    for k,curve in rig.edges.items():
        p=curve.data.splines[0].points[0].co.xyz
        start=(inv@curve.matrix_world)@p
        parent_id=physical_route(g,k)[-2]
        worst_start=max(worst_start,(start-V(rig.nodes[parent_id])).length)
    for word,head in rig.heads.items():
        tip=(inv@head.matrix_world)@V((0.,0.,1.))
        worst_tip=max(worst_tip,(tip-V(position(g,word))).length)
    errors=dict(tip_error=worst_tip,joint_error=worst_joint,attachment_error=worst_start)
    if max(errors.values())>tolerance:raise ValueError(str(errors))
    return errors

def build(graph,parent=None,profiles=None,name='Word Sphere'):
    return WordSphere(_read(graph),parent=parent,profiles=profiles,name=name)

def save(graph,path):
    Path(path).write_text(json.dumps(graph,ensure_ascii=False,indent=1)+'\n',encoding='utf8')

def read_embedded(root):
    """Read a graph from a saved or appended Blender root without its source file."""
    import bpy
    text=root.get('reference') or bpy.data.texts[root['reference_text']]
    return json.loads(text.as_string())

if __name__=='__main__':
    import argparse,sys
    parser=argparse.ArgumentParser(description='Solve and validate 500 word-space bearings.')
    parser.add_argument('source');parser.add_argument('output')
    args=parser.parse_args()
    graph=solve(args.source)
    print(json.dumps(validate(graph),indent=2))
    save(graph,args.output)
