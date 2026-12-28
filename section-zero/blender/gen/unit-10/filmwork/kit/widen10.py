"""Unit 10, B094.2 — B094.1. The outside view of the same journey.

Distances along the original radius stay registered to the ride, in metres.
Only the local lateral offsets distinguish this projection from the close
one. X in this module points along the boat axis, Y along the borrowed step.
The camera and the diagram both use the single common origin.
"""
from space10 import *
import family08

path_group='08 • The journey from outside'
grid_group='09 • Phantom origins'
tree_group='10 • Other families'
shell_group='11 • The same sphere'
tag_group='12 • Map names'
word_group='13 • Words can be pieces'
# Exact quarter turn. Avoid accumulating any angular error at the endpoint.
BASIS=Matrix(((0.,0.,-1.),(0.,1.,0.),(1.,0.,0.)))
ivory=boost('#fff0b8',1.64)
amber=boost('#ffc262',1.33)
ice=boost('#d6f3ff',1.4)
aqua=boost('#8df7dd',1.15)
# Camera distance, location of true origin on film, yaw, pitch. A gentle
# residual drift remains after the last sample for the next unit to inherit.
outside=[
 (97.,1.13,640+.026*F/1.13,360+.089*F/1.13,pi/2,0.),
 (98.25,2.51,615.,465.,1.328,-.012),
 (99.5,8.52,483.,509.,.736,-.028),
 (101.55,29.7,315.,557.,.331,-.042),
 (104.8,57.5,261.,561.,.052,-.061),
 (109.,60.,263.,535.,-.075,-.088),
 (115.2,65.,282.,496.,-.152,-.033),
 (120.8,74.,320.,435.,-.117,.035),
 (127.,84.,377.,383.,-.054,.081),
 (131.,104.,453.,368.,.016,.058),
 (135.,124.5,547.,358.,.098,.016),
 (140.,128.,561.,355.,.144,-.036),
 (144.,130.,565.,358.,.108,-.065),
 (149.,131.8,566.,362.,.061,-.076),
 (154.5,133.8,566.,365.,.024,-.067),
 (157.,134.54,566.,366.,.012,-.062),
]
# Control perceived speed through the largest scale change.
_path=[(t,math.log(d),x,y,az,el) for t,d,x,y,az,el in outside]
def local_pose(t):
    depth,x,y,az,el=pchip(_path,t)
    q=rot('Y',az)@rot('X',el)
    return q@V(((640-x)/F,(y-360)/F,1.))*math.exp(depth),q
def pose(t):
    v,m=local_pose(t)
    return Q@BASIS@v,Q@BASIS@m
def film_point(t,p):
    v,r=local_pose(t)
    s=r.transposed()@(p-v)
    return V((640-F*s.x/s.z,360+F*s.y/s.z))

# The registered path and its smooth tangent at every family junction.
ids=('origin','noun','idea','invention','boats','boat')
survey=B.spec(str(S),'route')['stations']
assert [row[0] for row in survey]==['boat','invention','idea','noun']
stations=(0.,*[row[1] for row in reversed(survey)],L)
offsets=((0,0),(.302,.078),(.537,-.170),(.189,-.195),(.303,.075),(0,0))
nodes={name:V((d,u*L,v*L)) for name,d,(u,v) in zip(ids,stations,offsets)}
tangents={name:norm(p) for name,p in zip(ids,(
   (-.225,.99,.011),(.832,.671,-.187),(.975,-.024,-.245),
   (.854,.053,.397),(.842,-.312,-.102),(.403,-.925,-.258)))}
nodes.update({n:V(x)*L for n,x in {
   'house':(.539,-.290,.093),'adjectives':(-.506,.305,.123),
   'places':(-.127,.593,-.044),'verbs':(.033,-.501,.091),
   'movement':(-.317,-.189,-.106),'near':(-.623,-.189,-.081),
   'far':(-.414,-.590,.145)}.items()})
links=(
 ('invention','house',(-.25,-.35,-.08),(.08,.28,-.13),117.55,119.8),
 ('origin','adjectives',(-.24,-.011,.01),(.247,-.038,.07),127.3,129.4),
 ('noun','places',(-.09,.009,.082),(.155,-.127,.024),127.7,129.4),
 ('origin','verbs',(.164,-.086,.029),(-.142,.173,-.088),128.39,129.96),
 ('origin','movement',(-.079,-.179,.056),(.078,.023,-.021),128.52,130.11),
 ('movement','near',(-.112,-.034,.043),(.098,.037,.076),129.84,131.01),
 ('movement','far',(-.128,-.049,.103),(.013,.117,-.040),129.88,131.56),
)
# Endpoints of the eight families, in radii. The long registered tip on
# the main route is the seventh boat bearing. Grid axes are never counted.
leaves={
 'boats':[(.916,.365,.147),(.774,.591,.117),(.674,.584,-.085),
          (.795,.109,.177),(.701,.396,.089),(.773,.486,-.152)],
 'house':[(.818,-.184,.049),(.878,-.367,-.087),(.705,-.567,.145),
          (.516,-.567,-.035),(.344,-.542,-.109),(.341,-.283,.199)],
 'adjectives':[(-.459,.716,.205),(-.701,.654,-.119),(-.911,.323,.038),
          (-.917,.146,-.211),(-.731,.211,.176),(-.720,.460,.076),(-.362,.532,-.072)],
 'places':[(-.304,.828,.130),(-.194,.951,-.051),(-.041,.858,.203),
          (.107,.942,-.046),(.107,.771,.127),(-.314,.695,-.086)],
 'idea':[(.301,.893,.104),(.484,.814,-.111),(.606,.743,.097),(.474,.673,.144),(.262,.737,.095)],
 'verbs':[(.315,-.752,-.031),(.184,-.911,.126),(.057,-.899,-.160),
          (-.136,-.908,.102),(-.103,-.682,-.077),(.204,-.622,.241)],
 'near':[(-.745,.049,.096),(-.922,.019,-.117),(-.944,-.116,.127),
          (-.872,-.317,.120),(-.831,-.474,-.041),(-.702,-.419,.073),(-.539,-.402,-.173)],
 'far':[(-.632,-.667,-.173),(-.542,-.781,.13),(-.397,-.885,.097),
          (-.262,-.918,-.044),(-.25,-.759,-.123),(-.210,-.536,.117)]
}
assert 1+sum(map(len,leaves.values()))==50
palette=('#73d5ff','#5de4c1','#ffc471','#eb8ca8','#b7a2ff','#a0db85','#7eb5ef','#ed9773')
names={'boats':('canoe','kayak','yacht'),'house':('house',),'adjectives':('new','useful','clever')}
opening={'boats':121.2,'house':122.5,'adjectives':129.4,'places':129.41,'idea':130.01,
         'verbs':130.53,'near':131.05,'far':131.56}

def bez(a,b,c,d,u):
    h=1.-u
    return a*h**3+b*(3*h*h*u)+c*(3*h*u*u)+d*u**3

def lamp(parent,name,start,end,rad,hero=False):
    # The light at the common origin must remain visibly distinct.
    for j,(multiple,power) in enumerate(((1,1.),(1.37,.42),(1.92,.205),(2.85,.085),(3.92,.028))):
        col=boost('#fff6cd' if not j else '#ffb34b',2.55 if hero else 1.96)
        r=rad*multiple
        o=dot('Atlas lamp | '+name+' '+str(j),grid_group,parent,zero,col,r)
        if hero:
            # Compensate for the change from a near macro shot to the entire sphere.
            size(o,[(t,r*min(1,d/85.)) for t,d,*_ in outside])
            exposed(o,[(start,0),(end,power)])
        else:
            exposed(o,[(start,0),(end,power*.75),(119.8,power),(135,power*.93),(143.1,power*.74)] if end<119.8 else [(start,0),(end,power*.81)])
    return parent

def miniature_grid():
    """Sample the linked grid at the resolution of the distant occurrence.
    Retain the stored colours, masks, reveal and GN screen-width modifier.
    All miniature floors share the same derived point set. At the widest
    scale the entire floor spans just 80 px.
    """
    ga=family08.ga
    name='Atlas • shared grid sample'
    if name in bpy.data.collections:return bpy.data.collections[name]
    lib=ga.link_asset()[ga.COLL_GRID].all_objects[0]
    source=lib.data
    edges=[];ref=[]
    first=0
    for lid,axis,off,k,num,is_axis in ga.og.LINES:
        count=max(2,math.ceil(2*ga.og.half_extent(axis,off)/ga.DS))
        if is_axis or k%2==0:
            i=len(ref)
            ref.extend(first+round(count*j/16) for j in range(17))
            edges.extend((i+j,i+j+1) for j in range(16))
        first+=count+1
    assert first==len(source.vertices)
    data=dict(verts=[source.vertices[i].co[:] for i in ref],edges=edges)
    for key in ('fade','principal','reveal','wtarget','taper','col','col_build'):
        a=source.attributes[key].data
        data[key]=[a[i].color[:3] if key.startswith('col') else a[i].value for i in ref]
    proxy=ga._mesh(name,data,lib.active_material)
    c=bpy.data.collections.new(name)
    c.objects.link(bpy.data.objects.new(name,proxy))
    return c

def lattice(parent,name,start,end,radius,angle=0.,alpha=.9):
    # Same linked, pixel-width-compensated floor as the Unit 8 interior maps.
    turn=rot('Z',angle)@rot('X',-.932)@rot('Z',.17)
    o,=family08.lattice('Local grid | '+name,grid_group,parent,turn@X,turn@Y,
                        radius,start,end,alpha=alpha)
    ga=family08.ga
    md=o.modifiers[ga.MOD_WIDTH]
    md[ga._ident(md.node_group,'Grid')]=miniature_grid()
    family08.grid_fade(o,[(start,0.),(end,1.),(135.3,.68),(141.6,.79)])
    vis(o,[(start,156.)])

def attach(parent,n,txt,p,offset,px,show,tint=pale):
    return title('Map • '+n,txt,parent,p,*show,offset,tag_group,tint,px)

def address(parent,n):
    a=anchor('Occurrence | '+n,nodes[n],grid_group,parent)
    a['station_id']=n
    a['axial_distance']=nodes[n].x
    return a

def register(parent):
    mark={n:address(parent,n) for n in nodes}
    lamp(mark['origin'],'common',97.28,98.5,.695,True)
    for j,n in enumerate(ids[1:-1]):
        t=(100.2,101.9,103.1,104.18)[j]
        lamp(mark[n],n,t,t+.73,.258)
    lamp(mark['house'],'house',119.,119.91,.255)
    # The name follows the lamp. Staged retirements leave room for the
    # comparison and avoid more than four competing labels in the field.
    for n,txt,off,ts in (
        ('noun','noun',(-76,-6),(100.95,101.7,110.57,111.34)),
        ('idea','idea',(-2,-55),(102.78,103.37,111.13,111.93)),
        ('invention','invention',(19,47),(103.44,104.10,111.73,112.53)),
        ('boats','boats',(85,28),(104.36,104.99,111.98,112.77)),
        ('boat','boat',(52,-17),(105.17,105.76,109.55,110.3))):
        attach(mark[n],n,txt,zero,off,42,ts)
    attach(mark['origin'],'anchor','common origin',zero,(-12,-46),41,(111.02,111.81,120.57,121.3),ivory)
    attach(mark['noun'],'local reference','phantom origin',zero,(-165,-4),39,(118.06,118.94,121.35,122.06),aqua)
    attach(mark['boats'],'boat family','boats',zero,(107,11),43,(119.43,120.06,124.23,124.87))
    attach(mark['house'],'dwelling family','houses',zero,(-103,27),41,(120.9,121.58,124.74,125.37))
    attach(mark['boat'],'our bearing','boat',zero,(46,-12),43,(136.01,136.79,143.43,144.23),ivory)
    return mark

def projection(parent,mark):
    all_points=[]
    for i,(a,b) in enumerate(zip(ids,ids[1:])):
        start,end=nodes[a],nodes[b]
        reach=(end-start).length
        c1=start+tangents[a]*reach*(.53 if i in (0,2,3) else .398)
        c2=end-tangents[b]*reach*(.52 if i==2 else .42)
        if i==4:end-=tangents[b]*.594
        all_points.extend(bez(start,c1,c2,end,j/48.) for j in range(48))
    all_points.append(end)
    spine=arc('Boat • through every local frame',path_group,parent,all_points,ivory,.106)
    spine['route']=','.join(ids)
    spine['original_distances']=list(stations)
    exposed(spine,[(98.04,0),(98.79,1),(112.2,1),(117.15,.86),(131,.87),(136.,1.),(145.,.84),(149.5,.64)])
    # The curved path is present before it comes into view. No changing bend.
    keys(spine.data,'bevel_depth',[(97.83,.0026),(99.5,.021),(101.55,.065),(105.,.099),(131.,.14)])
    head=item('Boat • registered tip','Shared head',path_group,parent,nodes['boat']-tangents['boat']*.735,ivory)
    quat(head,tangents['boat']);head.scale=(.292,.292,.735)
    exposed(head,[(103.9,0),(104.56,1.)])
    head['tip_id']='boat'
    # Trace by cumulative distance, so the light never pauses mid-junction.
    length=[0.]
    for a,b in zip(all_points,all_points[1:]):length.append(length[-1]+(b-a).length)
    def onpath(u):
        d=clamp(u)*length[-1]
        i=max(0,min(len(length)-2,bisect_right(length,d)-1))
        return all_points[i].lerp(all_points[i+1],(d-length[i])/(length[i+1]-length[i]))
    for j,(radius,alpha) in enumerate(((.216,1),(.415,.332),(.777,.102))):
        o=dot('Trace on the route • '+str(j),path_group,parent,zero,boost('#adfbff',3.06),radius)
        exposed(o,fade(105.32,105.63,108.43,108.94,alpha))
        keys(o,'location',[(105.32+i/30,onpath(ease(i/105))) for i in range(106)])
    # One additional straight reference joins the exact same two ends.
    for i in range(29):
        a,b=X*(L*(i+.105)/29.),X*(L*(i+.687)/29.)
        o=stick('True bearing • %02d'%i,path_group,parent,a,b,ice,.099)
        exposed(o,fade(136.67+i*.078,137.04+i*.078,143.3,144.4))
    return onpath

def neighboring_bearings(mark):
    # While we still remember each close view, let that same family diverge
    # at the turning point. These are the muted neighboring directions of
    # the local view. They yield to the large-scale census in sequence.
    neighbors={
      'noun': ((-.183,.134,.053),(-.081,.218,-.106),(.033,.206,.158)),
      'idea': ((-.179,.122,.044),(.162,.144,-.078),(.195,.019,.096)),
      'invention': ((-.177,-.098,.014),(-.074,-.257,.142),(.113,-.215,-.143)),
      'boats': ((-.164,.124,.073),(-.080,.224,-.03),(-.004,.206,-.018))}
    bends={'noun':(-.089,.94,.061),'idea':(.14,.87,.082),
           'invention':(-.196,-.87,-.098),'boats':(-.248,.92,.155)}
    for j,(n,spokes) in enumerate(neighbors.items()):
        for i,p in enumerate(spokes):
            t=(102.55,103.6,104.07,104.53)[j]+i*.18
            end=(113.67,115.88,117.95,119.92)[j]
            c=boost(palette[(i+j)%len(palette)],1.24)
            pair=family08.bearing('Neighbors | '+n+' '+str(i+1),path_group,mark[n],
                     V(p)*L,c,.078,t,t+1.23,normal=norm(bends[n]),bend=.325)
            for m,o in enumerate(pair):
                exposed(o,[(t,0),(t+.68,.748+m*.139),(109.,.773+m*.124),
                     (112.5,.429),(end-.29,.395),(end+.731,0.)])

def phantoms(parent,mark,onpath):
    lattice(mark['origin'],'common',110.02,111.94,6.55,.0,.75)
    flight=[('noun',112.19,114.47),('idea',113.93,116.82),('invention',115.72,118.6),
            ('boats',117.31,120.29),('house',118.92,121.9)]
    for j,(n,a,b) in enumerate(flight):
        # Each moving copy leaves the real origin in place. It carries a
        # floor with it so the change of reference itself remains legible.
        base=anchor('Carried frame | '+n,zero,grid_group,parent)
        d=nodes[n]
        sweep=V((-d.y,d.x,.119*L))*(.305 if j!=4 else -.24)
        pts=[(interp(a,b,k/30),bez(zero,d*.213+sweep,d*.812+sweep*.47,d,ease(k/30))) for k in range(31)]
        keys(base,'location',pts)
        lamp(base,n+' copy',a,a+.36,.184)
        lattice(base,n,a,a+.86,(4.7,4.59,4.39,4.78,5.29)[j],(.15,-.123,.06,-.062,-.099)[j],1.06)
        # Hold one marker at each final location rather than two shells.
        for ob in base.children:
            if ob.name.startswith('Atlas lamp'):
                opacity(ob,[(b-.45,ob.color[3]),(b,0)])
                vis(ob,[(a,b)])
    for j,(a,b,c1,c2,begin,end) in enumerate(links):
        pa,pb=nodes[a],nodes[b]
        ps=[bez(pa,pa+V(c1)*L,pb+V(c2)*L,pb,k/48) for k in range(49)]
        stem=arc('Family | '+a+' to '+b,tree_group,parent,ps,boost('#e1b879',.95),.088,begin,end)
        exposed(stem,[(begin,0),(begin+.63,.91),(135.19,.81),(136.99,.42),(144.,.76),(149.3,.53)])
        if b!='house':
            lamp(mark[b],b,end-.31,end+.35,.224)
            lattice(mark[b],b,end-.29,end+.69,4.89,.069 if j%2 else -.084,.851)

def families(parent,mark):
    terminals={'boat':nodes['boat']}
    for j,(name,pts) in enumerate(leaves.items()):
        base=nodes[name]
        d={'adjectives':(-.52,.78,.164),'places':(-.12,.78,-.25),
           'idea':(.221,.63,-.16),'house':(.681,-.991,-.058),
           'verbs':(.18,-.74,.04),'near':(-.98,-.36,.065),'far':(-.28,-.99,.11)}
        initial=norm(d.get(name,(.73,.61,.128)))
        for k,p in enumerate(pts):
            label_id=names[name][k] if k<len(names.get(name,())) else name+' '+str(k+1)
            pt=V(p)*L
            terminals[label_id]=pt
            hub0=mark[name]
            paired=name=='boats' and k<2
            if paired:
                # These two stay close until the difference is explained.
                hub0=anchor('Spread | '+label_id,zero,tree_group,mark[name])
                v=pt-base
                near=V((.934+k*.004,.433+k*.013,.028+k*.013))*L-base
                q=v.rotation_difference(near)
                quatkeys(hub0,[(125.,q),(128.05,Quaternion())])
                size(hub0,[(125.,near.length/v.length),(128.05,1.)])
            c=palette[(j+2*k+(k//3))%len(palette)]
            col=boost(c,1.14 if j<2 else .985)
            if paired:col=boost(('#58eddb','#ffb267')[k],1.45)
            start=opening[name]+k*.105
            if name=='boats' and k>1:start+=5.89
            along=pt-base
            shaft,head=family08.bearing('Bearing | '+label_id,tree_group,hub0,along,col,.091,
                                     start,start+1.11,normal=initial,bend=.238)
            head['tip_id']=label_id
            shaft['family']=name
            base_alpha=1. if paired else (.85 if j==0 else .764)
            for ob in (shaft,head):
                level=.962 if ob==head else .94
                env=[(start,0),(start+.56,base_alpha)]
                if name=='house':env.extend([(124.64,.85),(126.,.29),(130.,.43)])
                if start<129.5:env.extend([(130.48,base_alpha),(131.43,level)])
                else:env.append((start+1.15,level))
                env.extend([(135.72,level),(137.48,.294),(143.87,.29),
                            (145.28,.737),(148.48,.73),(150.9,.38)])
                exposed(ob,env)
            # A small travelling emphasis calls out the finished tips only.
            emphasis=max(start+1.06,130.52+j*.27)
            gain(head,[(emphasis,1.),(emphasis+.329,1.98),(emphasis+1.07,1.19),
                       (135.7,1.45),(137.,1.)])
            if paired:
                attach(hub0,label_id,label_id,along,((82,-7),(61,30))[k],41,
                       (126.49+k*.47,127.17+k*.47,129.66+k*.08,130.52+k*.08),tint(col,.46))
    assert len(terminals)==50
    parent['surface_tip_count']=len(terminals)
    parent['endpoints_json']=json.dumps({n:list(q) for n,q in terminals.items()})
    for k,name in enumerate(('boat','house','new','useful','clever')):
        a=terminals[name]
        b=a+Y*2.15
        s=144.25+k*.503
        beam('Same upward step | '+name,tree_group,parent,a,b,mint,.128,s,s+.87,
             fade(s,s+.62,149.34,150.86),5.6)
    return terminals

def globe(parent):
    # Reuse R7's Fibonacci sequence, seed and palette. Lower the opacity of
    # foreground dots so the interior retains priority during the pullback.
    import bmesh
    rng=random.Random(228031)
    n=11520;phi=pi*(3-sqrt(5))
    hues=('#ffe6a0','#bde5ff','#62edda','#ef98ce','#f7ebcb','#bda9fa')
    vs=[];fs=[];cols=[]
    for i in range(n):
        u=phi*i+rng.uniform(-.009,.009);v=math.asin(1-2*(i+.5)/n)
        d=sphere(u,v)
        j=round(3*sin(4*d.x+2*d.y)+1.5*sin(5*d.z-2*d.y)+sin(7*d.y)+.14*rng.gauss(0,1))%6
        q=rng.random()
        if i%4:continue  # The wider map uses one in four registered bearings.
        base=len(vs)
        r=(.0036+q**3*.0108)*L*(.53 if i%20 else .81)*(1-.77*ramp(d.z,.0,.485))
        vs.extend([d*L+e*r for e in (X,Y,-X,-Y,Z,-Z)])
        for h in range(4):
            fs.extend([(base+h,base+(h+1)%4,base+4),(base+(h+1)%4,base+h,base+5)])
        cols.extend([boost(hues[j],(.52+q*1.65)*(1-.81*ramp(d.z,0.,.485)))]*6)
    m=bpy.data.meshes.new('Map • registered surface tips')
    m.from_pydata(vs,[],fs);m.update()
    attr=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',[e for row in cols for e in row])
    mt=bpy.data.materials.new('Map • Opal field');mt.use_nodes=True
    nt=mt.node_tree;nt.nodes.clear()
    em=nt.nodes.new('ShaderNodeEmission');node=nt.nodes.new('ShaderNodeAttribute');node.attribute_name='Tint'
    nt.links.new(node.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    keys(em.inputs[1],'default_value',[(104.,.032),(108.87,.04),(126.3,.041),(134.7,.064),
        (138.45,.025),(143.9,.026),(146.5,.104),(149.7,.086),(152.,.056)])
    m.materials.append(mt)
    dots=obj('ATLAS • The far hemisphere',m,shell_group,parent)
    vis(dots,[(104.,156.)])
    dots.shape_key_add(name='On the sphere')
    k=dots.shape_key_add(name='At the original points')
    k.data.foreach_set('co',[c for i in range(0,len(vs),6) for j in range(6) for c in (vs[i]+vs[i+2])*.5])
    keys(k,'value',[(104.,1.),(108.4,0.)])
    # R7 petrol glass. A tangent rim reads at a grazing angle, and the
    # centre stays clear, retaining the true origin behind it.
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=144,v_segments=72,radius=L)
    m=bpy.data.meshes.new('One radius from the origin');b.to_mesh(m);b.free()
    for p in m.polygons:p.use_smooth=True
    mt=bpy.data.materials.new('Rim • line of sight');mt.use_nodes=True
    nt=mt.node_tree;nt.nodes.clear()
    new,ln=nt.nodes.new,nt.links.new
    lw=new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
    rr=new('ShaderNodeValToRGB');r=rr.color_ramp
    r.elements[0].color=(.002,.013,.022,1.)
    r.elements[1].color=(.085,.355,.491,1.)
    r.elements.new(.635).color=(.005,.033,.047,1.)
    r.elements.new(.923).color=(.013,.075,.112,1.)
    ln(lw.outputs['Facing'],rr.inputs[0])
    em=new('ShaderNodeEmission');ln(rr.outputs[0],em.inputs[0])
    mix=new('ShaderNodeMixShader')
    ln(new('ShaderNodeObjectInfo').outputs['Alpha'],mix.inputs[0])
    ln(new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    ln(em.outputs[0],mix.inputs[2]);ln(mix.outputs[0],new('ShaderNodeOutputMaterial').inputs[0])
    m.materials.append(mt)
    body=obj('ATLAS • Around the families',m,shell_group,parent)
    exposed(body,[(104.,0),(108.13,.124),(119.,.141),(133.,.272),(143.,.183),(146.9,.389),(153.1,.246)])

def closing(parent,terminals):
    # The measured total and the name occupy the same piece of air. No
    # caption layer or cutaway is required as the sphere opens behind them.
    p=V((1.436,.045,.157))*L
    attach(parent,'total',str(len(terminals)),p,(0,19),89,(133.23,133.95,135.93,136.71),ivory)
    attach(parent,'count','directions',p,(0,-39),42,(133.36,134.18,135.93,136.71))
    attach(parent,'space','token space',p,(0,0),55,(146.05,146.92,149.03,149.93),pale)
    # Lift the miniature off the actual far tip, drawing the resultant once.
    word=anchor('Whole word | boatness',nodes['boat'],word_group,parent)
    destination=V((1.397,-.051,.142))*L
    keys(word,'location',[(148.58,nodes['boat']),(151.83,destination)])
    size(word,[(148.58,.265),(151.83,1.)])
    radius=8.6
    a=V((-.629,-.304,.01))*radius
    b=V((.569,-.304,.01))*radius
    c=V((.569,.442,.01))*radius
    for label_id,start,end,col,u,v in [('boat',a,b,ivory,148.62,149.95),('ness',b,c,mint,149.76,150.83)]:
        beam('Word pieces • '+label_id,word_group,word,start,end,col,.182,u,v,
             fade(u,u+.39,151.64,152.77),6.89)
    beam('Word • one arrow',word_group,word,a,c,ivory,.252,150.89,152.38,
         [(150.89,0),(151.63,1)],7.38)
    # A sphere with fine meridians around the single directional symbol.
    for i in range(9):
        ringrot=rot('Y',pi*i/9)
        pts=[ringrot@V((cos(t*pi/48.),sin(t*pi/48.),0))*radius for t in range(97)]
        r=arc('Word • longitude '+str(i),word_group,word,pts,ice,.064 if i==0 else .033,151.63,153.02)
        exposed(r,[(151.63,0),(152.82,.92 if i==0 else .222)])
    for i in range(-2,3):
        pts=[V((cos(t*pi/48.)*cos(i*.42),sin(i*.42),sin(t*pi/48.)*cos(i*.42)))*radius for t in range(97)]
        r=arc('Word • latitude '+str(i),word_group,word,pts,ice,.031,151.84,153.18)
        exposed(r,[(151.84,0),(153.16,.209)])
    attach(parent,'word','boatness',destination,(0,118),56,(151.26,152.2,155.8,156.),ivory)
    word['definition']='One whole word can now be one piece'
    word['next_cue']='B095'

def create():
    parent=anchor('Outside • shared origin',zero,path_group,road)
    parent.rotation_quaternion=BASIS.to_quaternion()
    parent['same_reference_as']=road.name
    parent['radius']=L
    parent['route']=' > '.join(ids)
    mark=register(parent)
    onpath=projection(parent,mark)
    neighboring_bearings(mark)
    phantoms(parent,mark,onpath)
    tips=families(parent,mark)
    globe(parent)
    closing(parent,tips)
    print('WIDENING',len(tips),'terminal directions',len(mark),'registered locations',flush=True)
