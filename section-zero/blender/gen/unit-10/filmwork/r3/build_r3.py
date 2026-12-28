"""Unit 10. Single-camera production revision. Run in a new private package copy."""
from pathlib import Path
import sys, json, math, os
D = Path(__file__).resolve().parent
PARENT = D.parent
sys.path[:0] = [str(D),str(PARENT/'kit'), str(PARENT)]
plan = json.loads((D/'blocking.json').read_text())
assert plan['fps'] == 30 and len(plan['frames']) == 5280
from space10 import *
import space10 as shared
# Keep the archived ride timings editable in their own clock. The new
# opening precedes that clock. Shift key creation, never Unit 9.
opening=plan['first']
lead=opening['lead']
view=plan['view']
source_frame=shared.frame
def frame(t):return source_frame(t+lead)
shared.frame=frame
import approach10 as prev
import family08 as fam
import word_sphere as ws
import bmesh, tree_r3 as tr, outward
from map_study import BASIS

frames = plan['frames']
pins = plan['pins']
normal = norm(plan['normal'])
assert round(lead*30)+len(frames)==plan['checks']['totalFrames']
duration = len(frames)/30
sc.frame_start, sc.frame_end = 1, len(frames)+round(lead*30)
sc.name = '10 • In through the raised boat map • R3'
for marker in list(sc.timeline_markers):
    sc.timeline_markers.remove(marker)
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.resolution_percentage = 100
sc.render.fps = 30
sc.render.fps_base = 1
assert abs(L-frames[0][1]) < 1e-4 and abs(E['radius']-frames[0][2]) < 1e-4
assert (home-en-offset).length < 1e-4 and abs(cam.data.lens-35) < .01
for name, z, t in pins:
    sc.timeline_markers.new('Pass • '+name, frame=frame(t))
for t, name in ((-lead,'09 R2 + 1 frame'), (5.25-lead,'English end-on'),
                (7.2-lead,'English grid'), (10.5-lead,'English sphere'),
                (12-lead,'Find boat'), (6,'Lift'), (22,'Compare tips'), (34,'Follow boat'),
                (56.6,'Through the shell'), (126,'The quality of being'),
                (145.2,'Looking out'), (150,'Widening'), (158,'Fork'), (164.56,'Local copies'), (169,'Axes'), (171.35,'Projection'), (175,'Hand off')):
    sc.timeline_markers.new(name,frame=frame(t))
cam['source']='09 R2 • 4f26979 • last four rail knots • 35 mm'
byname=bpy.data.objects
main='10 • The same boat'
maps='11 • Local origins'
endgroup='12 • Endings'
gap=Y*.178
def rows(a,b):
    return frames[max(0,source_frame(a)-1):min(len(frames),source_frame(b))]
def envelope(o,seq):
    # Remove a review unit's old visibility keys before extending a lifetime.
    if o.animation_data and o.animation_data.action:
        act=o.animation_data.action
        for f in list(act.fcurves):
            if f.data_path in ('hide_render','hide_viewport') or (f.data_path=='color' and f.array_index==3):
                act.fcurves.remove(f)
    exposed(o,seq if seq[-1][1]==0 else [*seq,(duration+1,0)])
def qblend(a,b,f):
    return a.to_quaternion().slerp(b.to_quaternion(),f).to_matrix()
def go(o, t, p):
    key(o,'location',t,p)
def turn(o,t,q,prior):
    v=q.to_quaternion()
    if prior is not None and v.dot(prior)<0:
        v.negate()
    key(o,'rotation_quaternion',t,v)
    return v
def show(o,begin,stop):
    if o.animation_data and o.animation_data.action:
        action=o.animation_data.action
        for fc in list(action.fcurves):
            if fc.data_path in ('hide_render','hide_viewport'):
                action.fcurves.remove(fc)
    for field in ('hide_render','hide_viewport'):
        keys(o,field,[(begin-1/30,True),(begin,False),(stop,True)])

def inherit_english():
    """Replay the spatial operation in Unit 8 in reverse at the Unit 9 exit.
    The mean of the 13 tips and the center of the chart differ. They must
    coincide optically before the small translation to the local origin.
    """
    import hubgrid
    sc.frame_set(frame(0))
    assert (V(opening['mean'])-en).length<.0001
    assert (V(opening['C'])-prev.C).length<.0001
    ref=obj('English map | apparent origin',None,prev.RECALL,None,O+R0@prev.C)
    ref['stabilized_common_grid']=True
    bpy.context.view_layer.update()
    # Same linked geometry, two depth rulers, size and reveal as reveal08.
    occurrence=hubgrid.occurrence(sc,ref,.798*prev.R,dict(
        name='English map',window=[frame(7.2-lead),frame(14.2-lead)],
        open=56,exit=45,level=.72,z_axis=True,
        reason='Return from the aligned English direction to its original map'))
    ref.rotation_quaternion=(R0@Matrix(opening['grid'])).to_quaternion()
    occurrence['english_return']=True
    for role in ('shaft','head'):
        mean=byname['English • mean · '+role]
        mean.animation_data_clear()
        show(mean,-lead,6.6-lead)
        mean.color=E['languages']['English'][role]['rgba']
        gain(mean,[(-lead,.55),(.6-lead,.55),(2.35-lead,1.05),(5.4-lead,1.21)])
        opacity(mean,[(-lead,1),(5.8-lead,1),(6.6-lead,0)])
    label('Return to English','English',byname['Arithmetic mean of 13'],(136,-56),43,
          fade(2.1-lead,2.9-lead,5.2-lead,6.48-lead),tint(gold),prev.RECALL)
    # Transport the real origin glow along the collapsed mean onto the
    # apparent local center. Inherit all seven radii at the first sample.
    for record in [E['distant_marker']]+E['glow']:
        o=byname[record['name']]
        s=o.scale.copy()
        o.animation_data_clear()
        o.color=record['rgba']
        show(o,-lead,15.2-lead)
        level=record['rgba'][3]
        opacity(o,[(-lead,level),(11.1-lead,level),(15.2-lead,0)])
        for k in opening['points']:
            t=k['t']
            if t>15.2:break
            go(o,t-lead,R0@V(k['tail']))
            v=interp(1,.83,ramp(t,.6,5.35))*interp(1,.16,ramp(t,5.35,6.6))
            key(o,'scale',t-lead,s*v)
    # Keep the same original yacht and word attachment as the preceding
    # unit. Give up the label only during the search, then find it again.
    vessel_root=byname['Yacht | English return']
    vessel_root.animation_data_clear()
    vessel_root.scale=(128,)*3
    vessel_root.location=(0,54,3)
    for child in vessel_root.children:
        child.animation_data_clear()
        show(child,-lead,16.5-lead)
        opacity(child,[(-lead,1),(1.24-lead,1),(2.74-lead,0),(11.8-lead,0),
                       (12.85-lead,1),(15.3-lead,1),(16.5-lead,0)])
    return occurrence

def incoming_bearings():
    """Retain all 13 actual tip pivots. Repin their tails only after alignment."""
    sc.frame_set(frame(0))
    for name,entry in E['active'].items():
        if name=='boat':continue
        tip=loc(entry['tip'])
        sh,hd=[byname['Concept | '+name+' · '+role] for role in ('shaft','head')]
        r,w,h,l=sh.scale.x,hd.scale.x,hd.scale.z,sh.scale.z
        ori=sh.rotation_quaternion.to_matrix()
        for role,o in [('shaft',sh),('head',hd)]:
            o.animation_data_clear()
            o['d10_word']=name
            o.color=entry['arrow'][role]['rgba']
            show(o,-lead,16.6-lead)
            gain(o,[(-lead,2.60),(.6-lead,2.60),(3.1-lead,1.16),(8.4-lead,1.30),(12-lead,1.04)])
            opacity(o,[(-lead,1),(11.7-lead,1),(14.1-lead,.52),(16.6-lead,0)])
        old=None
        for k in opening['points']:
            t=k['t']
            if t>16.6:break
            a=t-lead
            v=tip-V(k['tail'])
            axis=norm(v)
            q=(norm(tip).rotation_difference(axis).to_matrix()@ori)
            old=turn(sh,a,q,old)
            key(hd,'rotation_quaternion',a,old)
            u=ramp(t,.6,6.6)
            h1=interp(h,.054,u)
            g=interp(r,.006,u)
            b=interp(w,.018,u)
            go(sh,a,-v)
            go(hd,a,-axis*h1)
            key(sh,'scale',a,(g,g,interp(l,v.length-h1*.89,u) if t<=5.35 else v.length-h1*.89))
            key(hd,'scale',a,(b,b,h1))

def opening_hero(sh,hd,q0,r0,w0,h0,l0):
    old=None
    for k in opening['points']:
        t=k['t']
        a=t-lead
        tail=V(k['tail']) if t<17 else V(k['origin'])
        v=home-tail
        axis=norm(v)
        q=hz.rotation_difference(axis).to_matrix()@q0
        # Circular profile. Resolve its remaining roll before the side ride.
        if t>17:
            relative=Matrix(opening['points'][17*30]['chart']).transposed()@hz.rotation_difference(prev.N).to_matrix()@q0
            q=Matrix(k['chart'])@qblend(relative,Matrix.Identity(3),ramp(t,17,20))
        old=turn(sh,a,q,old)
        key(hd,'rotation_quaternion',a,old)
        u=ramp(t,.6,6.6)
        zoom=ramp(t,17,20)
        h=interp(interp(h0,.054,u),.177,zoom)
        w=interp(interp(w0,.018,u),.059,zoom)
        g=interp(interp(r0,.006,u),.027,zoom)
        go(sh,a,-v)
        go(hd,a,-axis*h)
        key(sh,'scale',a,(g,g,interp(l0,v.length-h*.89,u) if t<=5.35 else v.length-h*.89))
        key(hd,'scale',a,(w,w,h))
    return old

def camera_and_shell():
    # Keep the 13 addresses at the inherited coordinates until the camera has
    # isolated boat. Register the local chart about that point. Rotating the
    # camera by the same basis cancels the re-registration in the projection.
    prev.recall()
    prev.surface()
    inherit_english()
    incoming_bearings()
    root=byname['ATLAS • English']
    paper=byname['English • fixed shell']
    envelope(paper,[(-3.5,0),(-1.1,.75),(6,.74),(14,.64),(27,.47),(45,.5),
                    (51,.46),(53.2,.32),(55.6,.075),(56.6,0),(147,0),(157,.29),(176,.21)])
    vis(paper,[(-3.5,56.6),(147,176)])
    for o in root.children:
        if o.name.startswith('Map of English | '):
            material=o.material_slots[0].material
            tree=material.node_tree
            tree.animation_data_clear()
            strength=tree.nodes['Chart exposure'].outputs[0]
            level=.94 if 'lines' in o.name else 1.24
            for t,a in [(-3,0),(-.76,1),(9,1),(17,.64),(27,.44),(49,.6),(52,.47),(55.9,0)]:
                strength.default_value=a*level
                strength.keyframe_insert(data_path='default_value',frame=frame(t))
            if o.animation_data and o.animation_data.action:
                action=o.animation_data.action
                for fc in list(action.fcurves):
                    if fc.data_path in ('hide_render','hide_viewport'):
                        action.fcurves.remove(fc)
            vis(o,[(-3,56)])
        if o.name.startswith('Surface tips | '):
            envelope(o,[(-3.23,0),(-.80,.83),(2.9,.44),(5.6,0)])
    lastcam=lastsphere=None
    for k in opening['points']:
        t=k['t']-lead
        go(root,t,V(k['origin']))
        lastsphere=turn(root,t,Matrix(k['chart']),lastsphere)
        key(root,'scale',t,(k['r'],)*3)
        go(cam,t,O+R0@V(k['p']))
        lastcam=turn(cam,t,R0@Matrix(k['q']),lastcam)
    for row in frames:
        t,s,r,hubz,x,y,d,side,down,bank,*eye=row
        if t<=6:continue
        go(root,t,zero)
        lastsphere=turn(root,t,Q,lastsphere)
        key(root,'scale',t,(r,)*3)
        qlocal=outward.rotation(row)
        p,q=Q@V(eye),Q@qlocal
        go(cam,t,O+R0@p)
        lastcam=turn(cam,t,R0@q,lastcam)
    # The beginning, seam and later optically checked poses are frame samples.
    for fc in cam.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation='LINEAR'
    return root

def horizon():
    # Continue the shell's cool grazing light into the original dark world.
    # Low-frequency variation stays behind the typography and the near shaft.
    nt=sc.world.node_tree
    add,ln=nt.nodes.new,nt.links.new
    bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
    src=bg.inputs[0].links[0].from_socket
    coord=add('ShaderNodeTexCoord')
    radius=add('ShaderNodeVectorMath')
    radius.operation='DISTANCE'
    ln(coord.outputs['Window'],radius.inputs[0])
    radius.inputs[1].default_value=(.025,.59,0)
    mask=add('ShaderNodeMapRange')
    ln(radius.outputs['Value'],mask.inputs[0])
    for i,v in enumerate((0.,.63,1.,0.),1):
        mask.inputs[i].default_value=v
    noise=add('ShaderNodeTexNoise')
    noise.noise_dimensions='4D'
    ln(coord.outputs['Window'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=3.8
    noise.inputs['Detail'].default_value=3.
    peak=add('ShaderNodeValue').outputs[0]
    for t,v in [(0,0),(14,0),(31,.22),(50,.29),(56.6,.85),(64,.54),(113,.55),(124,.22),(139,0)]:
        peak.default_value=v
        peak.keyframe_insert(data_path='default_value',frame=frame(t))
    w=noise.inputs['W']
    for a in rows(31,124)[::3]:
        w.default_value=.038*(L-a[1])
        w.keyframe_insert(data_path='default_value',frame=frame(a[0]))
    def times(x,y):
        p=add('ShaderNodeMath')
        p.operation='MULTIPLY'
        ln(x,p.inputs[0])
        ln(y,p.inputs[1])
        return p.outputs[0]
    blend=add('ShaderNodeMixRGB')
    ln(times(peak,times(mask.outputs[0],noise.outputs['Fac'])),blend.inputs[0])
    ln(src,blend.inputs[1])
    blend.inputs[2].default_value=(.044,.20,.229,1)
    ln(blend.outputs[0],bg.inputs[0])

def depth_on(o):
    # Give the original cylindrical shaft a pearl core, darker shoulders and
    # distance falloff. Keep the exact Unit 9 ink at the seam.
    mat=o.data.materials[0].copy()
    o.data.materials[0]=mat
    nt=mat.node_tree
    new,link=nt.nodes.new,nt.links.new
    em=next(n for n in nt.nodes if n.type=='EMISSION')
    original=em.inputs[0].links[0].from_socket
    depth=new('ShaderNodeCameraData').outputs[1]
    fog=new('ShaderNodeMapRange')
    link(depth,fog.inputs[0])
    for i,v in enumerate((1.4,6.7,1.,.115),1):
        fog.inputs[i].default_value=v
    facing=new('ShaderNodeLayerWeight').outputs['Facing']
    rim=new('ShaderNodeValToRGB')
    rim.color_ramp.elements[0].color=(.12,.23,.29,1)
    rim.color_ramp.elements[1].color=(1.,.98,.89,1)
    rim.color_ramp.elements.new(.47).color=(.74,.82,.80,1)
    rim.color_ramp.elements.new(.78).color=(1.34,1.29,1.13,1)
    link(facing,rim.inputs[0])
    shade=new('ShaderNodeMixRGB')
    shade.blend_type='MULTIPLY'
    shade.inputs[0].default_value=1.
    link(rim.outputs[0],shade.inputs[1])
    link(fog.outputs[0],shade.inputs[2])
    mix=new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    link(original,mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    link(mix.outputs[0],em.inputs[0])
    for t,v in [(0,0),(3,0),(12,.65),(31,1),(136,1),(146,0)]:
        mix.inputs[0].default_value=v
        mix.inputs[0].keyframe_insert(data_path='default_value',frame=frame(t))

# All reveal controls use the same interpolation samples. They can be
# conformed to speech without changing their order or their relative phase.
def projection_keys():
    for j in range(172):
        t=150+j/30
        yield t,ramp(t,150,155.7)

def hero(graph):
    # Use the actual incoming shaft, its actual head and attached name. Make
    # only the mesh local for the bend. No edits to shared library datablocks.
    sc.frame_set(frame(0))
    sh,hd=[byname['Concept | boat · '+k] for k in ('shaft','head')]
    assert sh.parent==hd.parent and (sh.parent.location-home).length<1e-4
    for o in (sh,hd):
        o.animation_data_clear()
        o.hide_render=o.hide_viewport=False
        o['continuity_id']='English/boat'
        o['d10_word']='boat'
    q0=sh.rotation_quaternion.to_matrix()
    assert ((q0@Z)-hz).length<.001
    r0=sh.scale.x
    w0,h0=hd.scale.x,hd.scale.z
    l0=sh.scale.z
    sh.data=sh.data.copy()
    bm=bmesh.new()
    bm.from_mesh(sh.data)
    long=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.92]
    assert long,'Check the shared shaft longitudinal edges'
    bmesh.ops.subdivide_edges(bm,edges=long,cuts=191,use_grid_fill=True)
    bm.to_mesh(sh.data)
    bm.free()
    sh.data.update()
    depth_on(sh)
    # The name travels with the foot. Its glyphs and measured outline remain
    # those of the inherited boat. Only their offset changes while we approach.
    traveler=byname['Word | English']
    for part in ('Text','Shade'):
        text=byname[part+' | Home']
        off=text.location.copy()
        under=off+V((144,-104,0))/56
        above=under+V((view['boatWide'][0],view['boatWide'][1]+52,0))/56
        center=under-V((0,10,0))/56
        keys(text,'location',[(-lead,off),(.55,off),(4.7,under),(125.7,under),
                              (127.4,center),(133,center),(145,under),(153,above)])
        envelope(text,[(-lead,1),(1.54-lead,1),(2.83-lead,0),(-2.2,0),(-1,1),
                       (130,1),(133,0),(155.6,0),(156.5,1),(176,1)])
        show(text,-lead,176)
    go(byname['Tag | Home'],133,zero)
    go(byname['Tag | Home'],153,home)
    last=opening_hero(sh,hd,q0,r0,w0,h0,l0)
    for row in frames:
        t,s,r,hubz,x,y,d,side,down,bank,ex,ey,ez=row
        go(traveler,t,Q@Z*s)
        if t<=6:continue
        qsh=Q
        axis=qsh@Z
        a=ramp(t,.64,5.7)
        b=ramp(t,14,24)
        wide=ramp(t,150,155.7)
        h=interp(interp(interp(h0,.177,a),.052,b),.76,wide)
        w=interp(interp(interp(w0,.059,a),.016,b),.244,wide)
        # A second scale curve on the object would also scale every
        # transverse displacement of the shape key, detaching the hubs.
        gauge=interp(interp(r0,.027,a),.010,b)
        shaft_h=interp(interp(h0,.177,a),.052,b)
        go(sh,t,-axis*L)
        go(hd,t,-axis*h)
        last=turn(sh,t,qsh,last)
        key(hd,'rotation_quaternion',t,last)
        key(sh,'scale',t,(gauge,gauge,interp(l0,L-shaft_h*.89,a)))
        key(hd,'scale',t,(w,w,h))
    # Sample the original physical route. The suffix and the common origin
    # stay fixed while the SAME white shaft opens into its bent projection.
    route=ws.physical_route(graph,'boat')
    path=[]
    for k in route[1:]:
        pts=[BASIS@V(p) for p in ws.edge_points(graph,k,steps=96,physical=True)]
        path.extend(pts[1:] if path else pts)
    assert (path[-1]-Z*L).length<.0001 and path[0].length<.0001
    # End on the straight neck inside the original cone. A cut at the
    # same radius along the curved route would miss the cone sideways.
    neck=Z*(L-.76*.89)
    path=[p for p in path if p.length<neck.z-.65]+[neck-.2*Z,neck]
    assert abs(path[-1].z-(L-.76*.89))<1e-5
    # Reserve one whole cross section at each real joint. The straight
    # mesh stays cylindrical, including during the opening and the ride.
    straight=L-.052*.89
    rings={}
    for v in sh.data.vertices:
        rings.setdefault(round(v.co.z,5),[]).append(v.index)
    assert len(rings)>=193 and min(rings)==0 and max(rings)==1
    transition=V(graph['nodes'][route[-2]]['xyz']).length
    pivots={}
    for k in route[1:-1]:
        point=BASIS@V(graph['nodes'][k]['xyz'])
        z=point.length/straight
        ring=rings[min(rings,key=lambda x:abs(x-z))]
        assert len(ring)>=6
        for i in ring:
            sh.data.vertices[i].co.z=z
            pivots[i]=point
        sh['ring:'+k]=ring
    sh.data.update()
    sh.shape_key_add(name='Straight view')
    bend=sh.shape_key_add(name='Reveal the local origins')
    from bisect import bisect_left
    radii=[v.length for v in path]
    assert all(a<b for a,b in zip(radii,radii[1:]))
    for i,v in enumerate(bend.data):
        # Use the full circumference of each ring. Transport its cross
        # section with the tangent rather than flattening the elbow.
        x,y,z=v.co
        z0=min(z*straight,neck.z)
        if z*straight>transition:
            z0=interp(transition,neck.z,(z*straight-transition)/(straight-transition))
        j=min(len(path)-1,max(1,bisect_left(radii,z0)))
        h=(z0-radii[j-1])/(radii[j]-radii[j-1])
        pos=pivots[i].copy() if i in pivots else path[j-1].lerp(path[j],h)
        tangent=norm(path[j]-path[j-1])
        pos+=Z.rotation_difference(tangent)@V((x*.164,y*.164,0))
        v.co=(pos.x/.010,pos.y/.010,pos.z/straight)
    for t,value in [(0,0),*projection_keys()]:
        bend.value=value
        bend.keyframe_insert(data_path='value',frame=frame(t))
    return traveler,sh,hd

def ride_label(name,word,target,xy,px,a,b,c,d,hue=pale):
    return label(name,word,target,xy,px,fade(a,b,c,d),hue,main)

def suffix(traveler):
    end=anchor('Boatness endpoint',Q@gap,main,traveler)
    steel=boost('#ffdc83',1.52)
    # As in Unit 5 the shared direction extends through the raised origin.
    # Start at the raised lamp only once it has reached its surveyed position.
    base=Z*pins[0][1]
    result=beam('The mean we named',main,road,base,Z*L+gap,steel,.008,11.,14.,
                fade(11.,11.7,31.2,34),head=7)
    ride_label('Boatness tip','boatness',end,(0,51),51,14,15,32,33.6,steel)
    go(end,12,Q@gap)
    go(end,22.5,Q@gap)
    side=arrow('The carried ending',main,traveler,zero,Q@gap,mint,.0042,.032,.011)
    allparts(side,fade(21,22,140,141.45))
    for row in rows(21,176):
        t=row[0]
        strength=1+.35*ramp(t,72.95,73.45)+.62*ramp(t,124,124.55)
        # Local examples reinforce one displacement. Only the discovery
        # expands the scale, leaving the base anchored at the common center.
        length=plan['height'][source_frame(t)-1]*max(.001,ramp(t,21,22.5))
        # Compensate for the camera widening as grammar comes into view.
        # Preserve the displacement. Only the optical radius changes.
        optical=interp(1.,row[6]/1.35,ramp(t,108,110)*(1-ramp(t,126,131)))
        v=.0042*strength*optical+.013*ramp(t,126,134)+.064*ramp(t,144,157)
        h=min(length*.3,.031+.095*ramp(t,126,134)+.14*ramp(t,144,157))
        morph(side,t,zero,Q@Y*length,v,h,v*2.55)
        if t>=22.5:go(end,t,Q@Y*length)
    ride_label('Suffix','ness',end,(86,-33),46,21.4,22.6,*view['stepExit'],mint)
    for j,(name,start) in enumerate(view['family']):
        # A name belongs to its approaching junction until the meeting.
        # The same label then moves with boat for the rest of the ride.
        word,z,meet=pins[j+1]
        assert word==name
        tag=anchor('Inheritance | '+name,Z*z,main,road)
        for row in rows(start-1,126):
            t=row[0]
            go(tag,t,Z*(z if t<meet else row[1]))
        ride_label('Family '+name,name,tag,(0,-view['familyY'][j]),41,
                   start,start+(.42 if j==1 else .34),*view['familyExit'])
    return side

# Previous boat-family spokes, in the same order and color relationships.
fleet=[
  ('canoe',-.486,.136,.151,'water'),('kayak',-.417,.243,.052,'size'),
  ('longship',-.256,.325,-.067,'sport'),('coracle',-.354,.028,-.090,'wood'),
  ('runabout',-.542,-.045,.066,'age'),('speedboat',.173,.337,.143,'speed'),
  ('galleon',.435,.226,-.125,'transport'),('yacht',.538,.072,.107,'water'),
  ('hovercraft',.466,-.021,-.024,'patrol'),('houseboat',.238,-.050,.139,'house'),
  ('cutter',.267,.062,.024,'sport'),('carrack',.287,.269,-.163,'brick'),
  ('trireme',.107,.163,-.218,'stone')]
def reverse_light(obj,at,begin,arrive):
    # A moving highlight samples the actual Bezier-derived polyline. None of
    # the inherited tips is removed ahead of the highlighted junction.
    points=[V(p.co[:3]) for p in obj.data.splines[0].points]
    o=dot('Return | '+obj.name,maps,at,points[-1],boost('#fff0ca',2),.009)
    for t,*_ in rows(begin,arrive):
        u=(len(points)-1)*(1-ramp(t,begin,arrive))
        i=min(int(u),len(points)-2)
        go(o,t,points[i].lerp(points[i+1],u-i))
    exposed(o,fade(begin,begin+.34,arrive,arrive+.4))
def landmark(name,hub,first,last):
    for i,(rad,value) in enumerate(((.015,1),(.024,.3),(.038,.11),(.054,.04))):
        lamp=dot(name+' | origin '+str(i),maps,hub,zero,boost('#ffca76',1.85),rad)
        exposed(lamp,fade(first,first+1,last,last+1.3,value))
    right=norm(normal.cross(Z))
    forward=normal.cross(right)
    grid,=fam.lattice('Local map | '+name,maps,hub,right,forward,1.34,first,first+2.7,.64)
    if name=='boat':
        env=[(first,0),(first+2,1),(16,1),(23,.48),(33,.52),(41,1),(51,1),(54,0)]
    else:
        env=fade(first,first+2,last,last+1.7)
    fam.grid_fade(grid,env)
    vis(grid,[(first,env[-1][0])])
    return grid

def arrival(name,hub,word,derived,where,t0,move,meet,stop,c):
    # Each contrasting word has its own real support, step and result.
    # Slide the step along the supporting bearing all the way to the lamp.
    stem=fam.bearing(name+' | '+word,maps,hub,where,c,.004,t0,t0+(.85 if word!='house' else 1.42),normal=Z)
    allparts(stem,fade(t0,t0+.7,meet+.1,meet+1.4))
    track=[V(p.co[:3]) for p in stem[0].data.splines[0].points]+[where]
    foot=anchor('Source | '+word,where,maps,hub)
    tip=anchor('Quality | '+word,gap,maps,foot)
    pair=arrow('Ending | '+word,maps,foot,zero,gap,mint,.004,.027,.012)
    read=next(row[3] for row in plan['readings'] if row[0]==word)
    lead_in=.10 if word=='new' else .34
    allparts(pair,fade(read-lead_in,read+.1,meet+.18,meet+.75))
    route=plan['contacts'][word]
    # Three adjective steps return over their individual branch and then
    # the same common adjective stem. Keys include the last few coincident frames.
    if word!='house':where0=V(plan['adj'])
    else:where0=zero
    assert (V(route[0][1:])-where-where0).length<.00005
    previous=None
    for t,x,y,z in route:
        if t<meet and word=='house':
            u=(len(track)-1)*(1-ramp(t,move,meet))
            j=min(int(u),len(track)-2)
            assert (track[j].lerp(track[j+1],u-j)-V((x,y,z))).length<.0003
        # Follow the carrier after contact so the fading step cannot split off.
        destination=V((x,y,z))-where0
        if previous is not None:assert (destination-previous).length<.11
        previous=destination
        go(foot,t,destination)
    # Keep the spoke's name at its original tip until the moving step departs.
    mark=anchor('Source word | '+word,where,maps,hub)
    ride_label('Name '+word,word,mark,(0,-36),36,t0+1,t0+1.28,move-.22,move+(.54 if word=='house' else -.03))
    ride_label('Form '+word,derived,tip,(0,28),34,read,read+.3,stop-(.85 if word=='house' else .19),stop,mint)
    return foot

def local_maps(graph):
    route=ws.physical_route(graph,'boat')
    stations=[]
    for j,(name,z,t) in enumerate(pins):
        h=anchor('Landmark | '+name,Z*z,maps,road)
        k=route[4-j]
        h['sphere_id']=k
        assert abs(V(graph['nodes'][k]['xyz']).length-z)<.0001
        if j==0:
            for a in rows(6,11):
                go(h,a[0],Z*a[3])
        for at,u in projection_keys():
            go(h,at,(Z*z).lerp(BASIS@V(graph['nodes'][k]['xyz']),u))
        stations.append(h)
        landmark(name,h,[6.4,56.4,77,98,112][j],t+(.55 if j<4 else 11))
    boat,build,idea,noun,center=stations
    for j,(word,x,y,z,cc) in enumerate(fleet):
        c=tuple(E['active'][cc]['arrow']['shaft']['rgba'])
        tip=V((x*.95,y*.72,z*.95))
        a=7.75+.118*((j*7)%13)
        parts=fam.bearing('Fleet | '+word,maps,boat,tip,boost(c,2.05),.0047,a,a+1.45,normal=Z)
        parts[0]['d10_word']=word
        allparts(parts,[(a,0),(a+.66,1),(16,1),(22,.38),(34,.38),(42,1),(51.5,1),(53.4,0)])
        reverse_light(parts[0],boat,45.4+.16*(j%7),51)
        if word in ('canoe','kayak','houseboat'):
            at=anchor('Fleet name | '+word,tip,maps,boat)
            _,source,(left,up),start,stop=next(v for v in view['fleet'] if v[0]==word)
            assert (V(source)-V((x,y,z))).length<1e-5
            # The same endpoint, lettering and shadow are seen on both passes.
            first,last,dx,dy=view['recall'][word]
            px=view['fleetSize']
            title('Fleet '+word,word,at,zero,first,first+.33,last-.43,last,
                  (dx,dy),main,tint(c,.96 if word=='canoe' else .8),px,(start,start+.72,stop-.5,stop))
            for layer in ('Text','Shade'):
                obj=byname[layer+' | Fleet '+word]
                before=obj.location.copy()
                go(obj,last,before)
                go(obj,start,before+V(((left-dx)/px,(up-dy)/px,0)))
    arrival('Invention',build,'house','houseness',V(plan['readings'][0][2]),59,66.5,73,view['formExit'][0],boost('#ffbd76',1.4))
    # Unnamed inventions share the light at the same meeting as house.
    examples=['bridge','wheel','tool','engine']
    paths={r['word']:r['path'] for r in json.loads((D/'tree_data.json').read_text())['words']}
    for i,w in enumerate(examples):
        assert paths[w]==['nouns','idea','invention',w],w
        p=V([(-.33,.24,.16),(.08,.29,-.24),(.46,.146,.052),(-.56,.16,-.27)][i])
        u=57+.28*i
        c=boost(('#efae76','#7bdfff','#ffcb83','#84cdb7')[i],1.4)
        part=fam.bearing('Invention | '+w,maps,build,p,c,.003,u,u+1.23,normal=Z)
        part[0]['d10_word']=w
        allparts(part,fade(u,u+1.2,73.12,74.2,.8))
        reverse_light(part[0],build,69+.2*i,73)
    # The 3D adjective neighborhood descends from its own branch.
    # The line near that grid lies on the same bearing as its global joint.
    adjective=anchor('Adjective family',V(plan['adj']),maps,center)
    grid,=fam.lattice('Adjective grid',maps,adjective,norm(normal.cross(Z)),
                     normal.cross(norm(normal.cross(Z))),1.47,113,114.68,.59)
    grid['subgrid']=True
    fam.grid_fade(grid,fade(113,114.5,121.6,122.85))
    vis(grid,[(113,122.85)])
    lamp=dot('Adjective origin',maps,adjective,zero,boost('#9be8c3',2),.019)
    exposed(lamp,fade(113,114.1,122,123.3))
    for i,(word,_,point,read,move) in enumerate(plan['readings'][1:],1):
        arrival('Adjectives',adjective,word,word+'ness',V(point)-V(plan['adj']),
                113.45+i*.32,move,124,view['formExit'][i],boost('#89dcbb',1.4))
    for j,row in enumerate(plan['details']):
        word,z,tip,begin,end,px,*xy=row
        h=idea if j<3 else noun if j<6 else center
        first=begin-1.38
        meet=96 if j<3 else 110 if j<6 else 124
        if j==6:first=112.0
        tint0=boost(['#8bd8ec','#fab982','#96d7bb'][j%3],1.45)
        part=fam.bearing('Meeting | '+word,maps,h,V(tip),tint0,.004,first,first+1.26,normal=Z)
        if j>=6:
            axis=BASIS@V(graph['nodes']['grammar:'+word]['xyz'])
            assert (norm(V(tip))-norm(axis)).length<1.e-5,word
        fall=(118,118.62) if word=='verbs' else (meet+.11,meet+.84)
        allparts(part,fade(first,first+.75,*fall,.81))
        if j<6:
            part[0]['d10_word']=word
            reverse_light(part[0],h,end-.75,meet)
        tag=anchor('Meeting label | '+word,V(tip),maps,h)
        ride_label('Meet '+word,word,tag,tuple(xy or (0,34)),px,begin,begin+.33,end-.32,end,tint0)
        if 3<=j<=5:
            tag['family']=['person','place','thing'][j-3]
        if j==7:
            for k,v in enumerate(((-.23,.023,.029),(.18,.093,.105))):
                stem=fam.bearing(('Build','Sail')[k],maps,tag,V(v),tint0,.0035,116.3+k*.26,117.12+k*.26,normal=Z)
                stem[0]['d10_word']=('build','sail')[k]
                allparts(stem,fade(116.3,117,118,118.62,.8))
    return stations

def endings(center):
    # A local view of morphology. Keep suffixes off the 500-word index.
    for word,h,t,dx in view['kinds']:
        p=anchor('On the same suffix | '+word,Y*h,endgroup,center)
        bulb=dot('Join | '+word,endgroup,p,zero,mint,.021)
        exposed(bulb,fade(t,t+.65,139,142))
        ride_label('Kind '+word,word,p,(dx,0),34,t,t+.75,*view['kindExit'])
    for j,(word,offset) in enumerate(view['peers']):
        a=Y*.78
        b=a+V(offset)
        t=134.1+1.19*j
        pair=fam.bearing('Ending '+word,endgroup,center,b-a,boost('#71d9c4',1.1),.009,
                         t,t+1.34,normal=Y)
        node=anchor('Same branch '+word,a,endgroup,center)
        for o in pair:o.parent=node
        allparts(pair,fade(t,t+.6,*view['peerExit']))
        mark=anchor('Sibling '+word,b,endgroup,center)
        ride_label('Ending name '+word,word,mark,(37,24),36,t+1,t+1.65,*view['peerExit'],mint)

def widen(graph,stations):
    world=anchor('Reference sphere',zero,'13 • The word sphere',road)
    world.rotation_quaternion=BASIS.to_quaternion()
    tree=tr.build(graph,parent=world,name='Word Sphere')
    tr.verify_native(tree)
    primary=outward.animate(tree,frame,external=True)
    for parent,k in zip(primary,primary[1:]):
        a,b=V(tree.nodes[parent]),V(tree.nodes[k])
        delta=V((b.length-a.length,0,0))
        for at,u in projection_keys():
            go(tree.joints[k],at,delta.lerp(b-a,u))
    house=ws.physical_route(graph,'house')
    assert len(tree.heads)==500 and len(tree.spurs)==len(graph['pruned'])
    # The continuous white arrow has its own near and far tip controls.
    at=anchor('Far point on the same shaft',Z*L,maps,road)
    ride_label('Into depth','boat',at,(0,45),38,145.2,145.6,149.18,149.8)
    for j,h in enumerate(stations):
        o=byname[pins[j][0]+' | origin 0']
        earlier=pins[j][2]+(.55 if j<4 else 11)
        begin=[6.4,56.4,77,98,112][j]
        if j<4:
            envelope(o,[(begin,0),(begin+1,1),(earlier,1),(earlier+1.3,0),(142,0),(144,1),(176,1)])
            vis(o,[(begin,earlier+1.3),(142,176)])
        else:
            envelope(o,[(begin,0),(begin+1,1),(176,1)])
            vis(o,[(begin,176)])
        # While the dashed reference recedes, lead the eye from the common
        # center back through the same four junctions. These are the actual
        # amber markers from the ride, with no second road or extra labels.
        peak=161.03+(4-j)*.125
        size(o,[(0,.015),(138,.015),(148,.025 if j==4 else .056),(155.7,.34),
                (peak-.105,.34),(peak,.515),(peak+.135,.38),(164,.38)])
    # A thin radial chord and small moving copies of the root explain
    # what is being projected. They never supply another word direction.
    c=boost('#b9cfdc',1.45)
    for j in range(36):
        p=Z*((j+.08)*L/36)
        o=stick('Chord %02d'%j,maps,road,p,p+Z*L/72,c,.054)
        exposed(o,[(160,0),(161,.58),(162.4,0),(170.12,0),(170.4,.95),(171.43,.95),(172.53,0)])
    def copy_lamp(keys0,first,last,n):
        lamp=dot('Phantom | '+n,maps,road,zero,boost('#ffcd77',2.6),.42)
        points=[zero.copy()]
        if keys0==primary:
            # Trace the actual edited shaft, including its shorter neck.
            shaft=byname['Concept | boat · shaft']
            shapes=shaft.data.shape_keys.key_blocks
            stem=shapes['Straight view'].data
            final=shapes['Reveal the local origins'].data
            sections={}
            for i,v in enumerate(stem):
                sections.setdefault(round(v.co.z,5),[]).append(final[i].co)
            for z,ring in sorted(sections.items()):
                if not z:continue
                p=sum(ring,V((0,0,0)))/len(ring)
                points.append(V((p.x*.010,p.y*.010,p.z*(L-.052*.89))))
            assert (points[-1]-Z*(L-.76*.89)).length<.001
            points.append(Z*L)
        else:
            for k in keys0[1:]:
                points.extend(BASIS@V(p) for p in tr.edge_points(graph,k)[1:])
        # Subframe path keys prevent consecutive points collapsing onto a
        # single integer edit tick before the narration stretches the move.
        for i,p in enumerate(points):
            pos=interp(frame(first),frame(last),i/(len(points)-1))
            lamp.location=p
            lamp.keyframe_insert(data_path='location',frame=pos)
        for curve in lamp.animation_data.action.fcurves:
            if curve.data_path=='location':
                for pt in curve.keyframe_points:pt.interpolation='LINEAR'
        exposed(lamp,fade(first,first+.11,last+.09,last+.38))
    copy_lamp(primary[:-1],164.53,165.37,'boat')
    # The second origin belongs to the local map, not the individual word.
    house_hub,=[k for k in tr.maps(graph) if k.endswith('/house')]
    assert graph['nodes'][house_hub]['parent']==house[-2] and house_hub!=house[-1]
    copy_lamp([*house[:-1],house_hub],166.02,166.46,'house')
    copy_lamp(primary,171.3,172.36,'complete route')
    for j,(k,axes) in enumerate(tr.maps(graph).items()):
        # Disjoint coordinate triples. Reuse the linked chart around these
        # family pivots and reveal the selected axes from that point.
        h=tree.joints[k]; basis=[V(d) for d in graph['nodes'][k]['frame']]
        a=165.27 if k==primary[-2] else 166.04 if k.endswith('/house') else 166.54+.08*j
        grid,=fam.lattice('Axes chart %02d'%j,maps,h,basis[0],basis[1],5.1,a,a+.35,.34)
        grid['subgrid']=True
        fam.grid_fade(grid,fade(a,a+.34,169.96,170.44))
        vis(grid,[(a,170.44)])
        for v,idx in zip(basis,axes):
            length=2.46 if j<5 else 1.96
            for s in (-1,1):
                for u in (.09,.44,.79):
                    o=stick('Axis %02d'%idx,maps,h,v*length*u*s,v*length*(u+.17)*s,c,.043)
                    o['chart_axis']=idx
                    # Light the corresponding triple with its number.
                    hit=(5055+2*j)/30
                    exposed(o,[(a,0),(a+.34,.22),(hit-2/30,.22),(hit,1.),
                               (hit+3/30,.7),(169.99,.67),(170.49,0)])
    # Count distinct axes, not words or copies of the same axis. One
    # numeric counter in negative space, never a sentence on the image.
    choices=list(tr.maps(graph).values())
    assert sorted(x for q in choices for x in q)==list(range(1,52))
    for j in range(len(choices)):
        a=(5055+2*j)/30
        b=a+2/30 if j<16 else 170.31
        # Make the handover exclusive, even when the speech clock stretches it.
        name='Axis tally %02d'%j
        ride_label(name,str(3*j+3),stations[-1],(-501,226),46,a-1/30,a,b,b+1/30,c)
        for layer in ('Text','Shade'):show(byname[layer+' | '+name],a,b)
    a=byname['Source word | house']
    target=BASIS@V(graph['nodes'][house[-1]]['xyz'])-BASIS@V(graph['nodes'][primary[3]]['xyz'])
    assert (BASIS@V(graph['nodes'][house[-1]]['xyz'])-V(plan['house'])).length<.001
    go(a,145,a.location.copy())
    go(a,155.7,target)
    for part in ('Text','Shade'):
        o=byname[part+' | Name house']
        gain0=1. if part=='Text' else .84
        envelope(o,[(60,0),(60.6,gain0),(66.38,gain0),(67.04,0),(158,0),(158.44,gain0),(174,gain0),(176,0)])
        vis(o,[(60,67.04),(158,176)])
        v=o.location.copy()
        dx,dy=view['houseWide']
        keys(o,'location',[(145,v),(155.7,v+V((dx,dy+36,0))/36)])
    for label,hub,arrival in [('house',house_hub,166.46),('boat',primary[-2],165.37)]:
        sc.frame_set(frame(arrival))
        gap=(byname['Phantom | '+label].matrix_world.translation-tree.joints[hub].matrix_world.translation).length
        assert gap<.0002,(label,hub,gap)
    print('Two copied origins arrived at the linked grid hubs')
    return tree

def native_checks(shell,traveler,sh,hd,stations,tree):
    # Check native relationships before saving the silent proof. Render review
    # is still required: opacity, occlusion, haze, pacing, text and sound.
    from bpy_extras.object_utils import world_to_camera_view
    assert len([o for o in sc.objects if o.type=='CAMERA'])==1
    grids=[o for o in sc.objects if o.get('grid_asset') and o.name.startswith('Local map | ')]
    rulers=[o for o in sc.objects if o.get('grid_asset') and 'Screen dash' in o.modifiers]
    assert len(rulers)==2 and all(o.modifiers['Screen dash'].node_group.library for o in rulers)
    english_grid,=[o for o in sc.objects if o.get('english_return')]
    def pixel3(where):
        u=world_to_camera_view(sc,cam,where)
        return V((u.x*1280,(1-u.y)*720,u.z))
    for sample in opening['points']:
        at=sample['t']
        sc.frame_set(1+round(30*at))
        p0=O+R0@en
        if at<=.60:
            p,q=pose09(90+at)
            assert (cam.matrix_world.translation-(O+R0@p)).length<.00015
            assert all((cam.matrix_world.to_3x3()[j]-(R0@q)[j]).length<.0001 for j in range(3))
        if 5.25<=at<=6.6:
            assert (pixel3(p0)-pixel3(O)).xy.length<.02
        if 9.15<=at<=10.4:
            assert not english_grid.hide_render and english_grid['grid_alpha']>.25
            assert byname['English • fixed shell'].hide_render
            for word in E['active']:
                base=byname['Concept | '+word+' · shaft']
                assert not base.hide_render and (base.matrix_world.translation-(O+R0@prev.C)).length<.0002
        if 11.8<=at<=13.1:
            assert not byname['English • fixed shell'].hide_render and not english_grid.hide_render
        if at<=16:
            pivot=byname['Tip | boat'].matrix_world.translation
            assert (pivot-(O+R0@home)).length<.0001
        assert (cam.matrix_world.translation-shell.matrix_world.translation).length>shell.scale.x
    issues={}
    def report(name,box):
        if name not in issues:
            print('Native label error',sc.frame_current,name,box,flush=True)
            issues[name]=[sc.frame_current,sc.frame_current]
        issues[name][1]=sc.frame_current
    def assert_labels():
        boxes=[]
        for o in labels:
            if o.hide_render or o.color[3]<.16:continue
            b=[pixel3(o.matrix_world@V(v)) for v in o.bound_box]
            x1,x2=min(v.x for v in b),max(v.x for v in b)
            y1,y2=min(v.y for v in b),max(v.y for v in b)
            if min(v.z for v in b)<=0 or min(x1,y1,1280-x2,720-y2)<=10:
                report(o.name,(x1,x2,y1,y2))
            for name,l,r,u,d in boxes:
                if not (x2<=l or x1>=r or y2<=u or y1>=d):
                    report(name+' vs '+o.name,(l,r,u,d,x1,x2,y1,y2))
            boxes.append((o.name,x1,x2,y1,y2))
    labels=[o for o in sc.objects if o.type=='FONT' and o.name.startswith('Text | ')]
    assert len(grids)==len(stations)
    assert sum(o.parent==stations[0] for o in grids)==1
    for i,(name,z,t) in enumerate(pins):
        sc.frame_set(frame(t))
        p=traveler.matrix_world.translation
        assert (stations[i].matrix_world.translation-p).length<.0002
        mark=byname['Local map | '+name]
        assert not mark.hide_render and mark['grid_alpha']>.18
        if name in ('invention','common'):
            for word in (['house'] if name=='invention' else ['new','useful','clever']):
                obj=byname['Source | '+word]
                assert (obj.matrix_world.translation-p).length<.0002
                assert not byname['Ending | '+word+' · head'].hide_render
            # Keep the incoming bases coincident through their entire fade.
            for i0 in range(1,24):
                sc.frame_set(frame(t)+i0)
                for word in (['house'] if name=='invention' else ['new','useful','clever']):
                    foot=byname['Source | '+word]
                    assert (foot.matrix_world.translation-traveler.matrix_world.translation).length<.0002
    # Check the actual deformed white cylinder against the true branch
    # pivots and the bright local markers, including between speech cues.
    joints=[(k,tree.joints[k],list(sh['ring:'+k]),hub)
            for hub in stations[:-1] for k in [hub['sphere_id']]]
    def attached():
        shaft=sh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        vertices=shaft.data.vertices
        worst=0.
        for k,joint,indices,hub in joints:
            v=sum((vertices[i].co for i in indices),V((0,0,0)))/len(indices)
            pos=shaft.matrix_world@v
            gap=max((pos-p.matrix_world.translation).length for p in (joint,hub))
            assert gap<.001,(sc.frame_current,k,gap,tuple(pos),tuple(joint.matrix_world.translation))
            worst=max(worst,gap)
        return worst
    inherits=[byname['Inheritance | '+name] for name,unused in view['family']]
    carried=byname['The carried ending · shaft']
    widths=[]
    prev_side=True
    bend_gaps=[]
    events=[]
    for i,entry in enumerate(frames):
        t=entry[0]
        sc.frame_set(frame(t))
        assert_labels()
        assert not sh.hide_render and not hd.hide_render
        if 150<=t<=155.7:bend_gaps.append(attached())
        if 11<=t<=14:
            mean=byname['The mean we named · shaft']
            assert (mean.matrix_world.translation-stations[0].matrix_world.translation).length<.0003
        for j,(_,start) in enumerate(view['family'],1):
            if start<=t<=124:
                target=stations[j] if t<pins[j][2] else traveler
                assert (inherits[j-1].matrix_world.translation-target.matrix_world.translation).length<.0003
        if 74<=t<=123:
            depth=pixel3(carried.matrix_world.translation).z
            widths.append(2*carried.scale.x*(1280*35/36)/depth)
        if 122.6<=t<=123.4:
            xs=[pixel3(byname['Source | '+w].matrix_world.translation).x for w in ('new','useful','clever')]
            assert min(xs[1]-xs[0],xs[2]-xs[1])>28,(t,xs)
        outside=(cam.matrix_world.translation-shell.matrix_world.translation).length>shell.scale.x
        if outside!=prev_side:
            events.append(t)
        prev_side=outside
        if 157<=t<=175:
            assert not byname['Text | Home'].hide_render and not byname['English • fixed shell'].hide_render
            for name,_,_ in pins:
                assert not byname[name+' | origin 0'].hide_render
        if 7<=t<=52:
            for layer in ('lines','wash'):
                assert not byname['Map of English | '+layer].hide_render
        if 6<=t<=51:
            u=world_to_camera_view(sc,cam,stations[0].matrix_world.translation)
            assert u.z>0 and .06<u.x<.94 and .06<u.y<.94,(t,u)
        if 40<=t<=111:
            left=world_to_camera_view(sc,cam,sh.matrix_world.translation)
            right=world_to_camera_view(sc,cam,hd.parent.matrix_world.translation)
            assert left.z>0 and left.x<0 and (right.z<0 or right.x>1),(t,left,right)
            assert not byname['Text | Home'].hide_render
    assert min(widths)>10 and max(widths)<11,(min(widths),max(widths))
    print('Verified family pickup, fleet launch and three separate steps. Carried width',min(widths),max(widths))
    assert len(bend_gaps)==172,len(bend_gaps)
    print('Verified shaft at four joints in',len(bend_gaps),'poses, maximum gap',max(bend_gaps),flush=True)
    assert len(events)==2 and abs(events[0]-56.6)<.08 and abs(events[1]-152.43)<.08,events
    for i in range(round(lead*30)):
        sc.frame_set(i+1)
        assert_labels()
    assert not issues,issues
    print('R3 native camera crossings in unit seconds',[t+lead for t in events])
    sc.frame_set(1)


    def verify_retime(clock):
        # Sample the evaluated Blender scene with its new clock. A cue can
        # land between frames. Also inspect the frames a viewer will see.
        m=clock['map']
        samples=set()
        for i,(name,_,t) in enumerate(pins):
            pos=m[frame(t)-1]
            key=math.floor(pos)
            sc.frame_set(key,subframe=pos-key)
            p=traveler.matrix_world.translation
            assert (stations[i].matrix_world.translation-p).length<.0005,(name,pos)
            mark=byname['Local map | '+name]
            assert not mark.hide_render and mark['grid_alpha']>.18
            words={'invention':['house'],'common':['new','useful','clever']}.get(name,[])
            for word in words:
                assert (byname['Source | '+word].matrix_world.translation-p).length<.0005,(word,pos)
            samples.update(range(key-4,key+6))
        for t in (9.55,11.14,12.9,14,15.6,56.6,113.6,145.2,150,152.43,155.7,158,161.45,171.35):
            pos=round(m[frame(t)-1])
            samples.update(range(pos-3,pos+4))
        start=m[frame(168.5)-1]
        stop=m[frame(170.31)-1]
        tally=[o for o in labels if o.name.startswith('Text | Axis tally ')]
        assert len(tally)==17
        axes=[o for o in sc.objects if 'chart_axis' in o]
        assert len(axes)==17*3*6
        for j in range(17):
            at=m[frame(168.5+2*j/30)-1]
            sc.frame_set(math.floor(at),subframe=at-math.floor(at))
            # Count only the three incoming axes, not every settled line.
            lit={o['chart_axis'] for o in axes if o.color[3]>.97}
            assert lit=={3*j+1,3*j+2,3*j+3},(j,lit)
        print('Verified all 17 chart pulses against their 51 axes')
        samples.update(range(math.floor(start)-1,math.ceil(stop)+2))
        first,last=math.ceil(m[frame(150)-1]),math.floor(m[frame(155.7)-1])
        samples.update(range(first,last+1))
        maximum=0.
        for f in sorted(samples):
            sc.frame_set(f)
            assert_labels()
            if first<=f<=last:maximum=max(maximum,attached())
            if start+.01<f<stop-.01:
                active=[o.name for o in tally if not o.hide_render and o.color[3]>.16]
                assert len(active)==1,(f,active)
        assert not issues,issues
        print('Retimed shaft',last-first+1,'poses, maximum gap',maximum,flush=True)
        print('Checked all five retimed contacts and',len(samples),'display frames')
        sc.frame_set(1)
    return verify_retime

def conform_actions(clock):
    from array import array
    m=clock['map']
    assert len(m)==5701 and all(math.isfinite(x) for x in m)
    assert all(y-x>.01 for x,y in zip(m,m[1:]))
    assert all(abs(m[i]-i-1)<.0001 for i in range(19))
    assert abs(m[-1]-clock['totalFrames']-1)<.0001
    for _,_,t in pins:
        expected=clock['frames'][str(t)]
        assert abs(m[frame(t)-1]-expected)<=.50001,(t,expected)
    for t,s in clock['knots']:
        if abs(t*30-round(t*30))<.0001:
            assert abs(m[frame(t)-1]-1-30*s)<.0001,(t,s)
    def when(f):
        if f<=1:return f
        if f>=len(m):return m[-1]+f-len(m)
        i=int(f)
        return interp(m[i-1],m[i],f-i)
    # Retiming happens once, on the fresh unit actions, before adding sound.
    # This preserves the keys at the joins and the relative placement of
    # every occurrence, linked-grid control, material, head and shape key.
    for action in bpy.data.actions:
        if action.library or not action.users:continue
        for fcu in action.fcurves:
            pts=fcu.keyframe_points
            if not pts:continue
            for keyname in ('co','handle_left','handle_right'):
                xy=array('f',[0.])* (2*len(pts))
                pts.foreach_get(keyname,xy)
                for i in range(0,len(xy),2):xy[i]=when(xy[i])
                pts.foreach_set(keyname,xy)
            fcu.update()
    # Long narration intervals must not turn name recognition into a
    # multi-second dim fade. Leave the word onsets, holds and exits intact.
    shortened=0
    for obj in sc.objects:
        if obj.type!='FONT' or not obj.name.startswith(('Text | Family ','Shade | Family ',
            'Text | Name house','Shade | Name house','Text | Form house','Shade | Form house',
            'Text | Meet ','Shade | Meet ')):continue
        if not obj.animation_data or not obj.animation_data.action:continue
        for curve in obj.animation_data.action.fcurves:
            if curve.data_path!='color' or curve.array_index!=3:continue
            keys=curve.keyframe_points
            for a,b in zip(keys,keys[1:]):
                if a.co.y>.001 or b.co.y<.8:continue
                if b.co.x-a.co.x>11:
                    b.co.x=a.co.x+11
                    shortened+=1
            curve.update()
            for a,b in zip(keys,keys[1:]):
                if a.co.y<=.001 and b.co.y>=.8:
                    assert b.co.x-a.co.x<11.01
    print('Limited slow label fades',shortened)
    for marker in sc.timeline_markers:marker.frame=round(when(marker.frame))


def bind_audio(folder,fixture=False):
    clock=json.loads((folder/'clock.json').read_text())
    speech=json.loads((folder/'speech.json').read_text())
    assert clock['fps']==speech['fps']==30
    assert clock['totalFrames']==speech['totalFrames']
    if fixture:
        assert (D.parent.parent/'public-survey.json').is_file()
        assert speech['mode']=='synthetic' and speech['rawLockBlob'] is None
        assert all(len(p['words'])==1 and p['words'][0]['word']=='Pulse' for p in speech['paragraphs'])
    else:
        assert speech['rawLockBlob']=='b90c27c0f6ad69bd83305180d5096703aaddfdc8'
    assert len(clock['paragraphs'])==len(speech['paragraphs'])==83
    for c,p in zip(clock['paragraphs'],speech['paragraphs']):
        assert all(c[k]==p[k] for k in ('id','start','end'))
    assert speech['mixSHA256']==digest(folder/'mix.wav')
    conform_actions(clock)
    for p in clock['paragraphs']:
        sc.timeline_markers.new(p['id'],frame=1+round(p['start']*30))
    sc.frame_end=clock['totalFrames']
    sc['alignment']=speech['mode']+' • 83 paragraphs'
    sc['review_only']=bool(fixture or speech['mode']=='automatic timing review')
    sc['mix_sha256']=speech['mixSHA256']
    sc['source_clock']=json.dumps(clock['knots'])
    edit=sc.sequence_editor_create()
    audio=edit.sequences.new_sound('Unit 10 • Stereo',str(folder/'mix.wav'),1,1)
    assert abs(audio.frame_final_duration-sc.frame_end)<=1
    audio.sound.pack()
    assert audio.sound.packed_file
    sc.render.use_sequencer=False
    sc.frame_set(1)
    return clock

def continuity_links(scene,tree,wire=False):
    """Connect close-ups to actual full-tree tip objects, even after moving the file."""
    expected=set(E['active'])|{f[0] for f in fleet}|{'bridge','wheel','tool','engine','build','sail'}
    expected.update(row[0] for row in plan['details'][:6])
    assert len(E['active'])==len(fleet)==13
    seen=set()
    for o in scene.objects:
        w=o.get('d10_word')
        if not w: continue
        tip=tree.heads[w]
        if wire: o['d10_word_tip']=tip
        assert o['d10_word_tip']==tip,(o.name,w)
        assert tree.graph['nodes']['word:'+w]['featured'],w
        seen.add(w)
    assert seen==expected,(seen^expected)
    for w,*_ in fleet:
        assert tree.graph['nodes']['word:'+w]['parent']==ws.BOAT_LOCAL,w
    if not wire:
        print('Reopened all 13 English bearings, 13 boats and 4 inventions with native links')

def match_exit(previous):
    """Compare the picture delivered by the previous edit with our first frame."""
    from bpy_extras.object_utils import world_to_camera_view
    sc.frame_set(1)
    c=previous['camera']
    nxt=c['next_sample']
    assert previous['schema']=='direction.language-exit.v1' and previous['fps']==30
    assert nxt['frame']==previous['frames']+1 and c['sensor_fit']==cam.data.sensor_fit
    assert abs(c['sensor_width']-cam.data.sensor_width)<.0001 and abs(nxt['lens']-cam.data.lens)<.0001
    delta=max(abs(cam.matrix_world[i][j]-nxt['optical_world'][i][j])
              for i in range(4) for j in range(4))
    assert delta<.00025,('Check preceding camera',delta)
    assert (V(previous['world_origin'])-O).length<.0002
    assert (V(previous['english_mean'])-V(E['english_mean'])).length<.0002
    assert (V(previous['boat_step_world'])-V(E['transfer']['idea_offset_world'])).length<.0002
    assert set(previous['active'])==set(E['active'])
    for name,row in previous['active'].items():
        assert (V(row['tip'])-byname['Tip | '+name].matrix_world.translation).length<.0002,name
    target=V(previous['english_mean'])+V(previous['boat_step_world'])
    p=world_to_camera_view(sc,cam,target)
    gap=(V((1280*p.x,720*(1-p.y)))-V(nxt['boat_pixel'])).length
    assert p.z>0 and gap<.08,('Projected start mismatch',gap)
    print('Verified next optical sample and 13 English tips. Pixel gap',gap)


def test_exit_check():
    # A source-only handoff witness. Do not mistake it for a prior performance.
    from bpy_extras.object_utils import world_to_camera_view
    sc.frame_set(1)
    p,q=pose09(90)
    world=(R0@q).to_4x4()
    world.translation=O+R0@p
    tip=V(E['english_mean'])+V(E['transfer']['idea_offset_world'])
    u=world_to_camera_view(sc,cam,tip)
    sample=dict(frame=2701,lens=35,optical_world=[list(v) for v in world],
                boat_pixel=[u.x*1280,720*(1-u.y)])
    stub=dict(schema='direction.language-exit.v1',frames=2700,fps=30,
              world_origin=list(O),english_mean=E['english_mean'],active=E['active'],
              boat_step_world=E['transfer']['idea_offset_world'],
              camera=dict(next_sample=sample,sensor_width=36,sensor_fit='HORIZONTAL'))
    match_exit(stub)
    sample['optical_world'][0][3]+=.01
    try: match_exit(stub)
    except AssertionError: pass
    else: raise AssertionError('Unregistered camera accepted')


def check_reopened_wide(scene,tree,clock=None):
    """Read the real tip parents after reopening, including the closest pass."""
    from bpy_extras.object_utils import world_to_camera_view as project
    old=scene.frame_current
    margin=1280.
    poses=[155.9,158,161,162.5,163,164,165,166,167,168,169,172,175.5]
    for t in poses:
        source=frame(t)
        at=round(clock['map'][source-1]) if clock is not None else source
        scene.frame_set(at)
        for name,head in tree.heads.items():
            p=project(scene,scene.camera,head.parent.matrix_world.translation)
            gap=min(p.x*1280,(1-p.x)*1280,p.y*720,(1-p.y)*720)
            assert gap>=28 and p.z>0,(at,name,gap)
            margin=min(margin,gap)
    scene.frame_set(old)
    print('Reopened wide camera',len(poses),'poses with all 500 tips. Edge margin',round(margin,2))

def build():
    if '--' not in sys.argv:raise RuntimeError('Provide alignment directory or --survey')
    args=sys.argv[sys.argv.index('--')+1:]
    prior=None
    if len(args)==3 and args[1]=='--prior-exit':
        prior=json.loads(Path(args[2]).read_text())
        args=args[:1]
    if len(args)!=1:raise RuntimeError('Expected audio directory or --survey and optional --prior-exit')
    survey=args[0]=='--survey'
    dest=D/('Direction-10-R3-Survey.blend' if survey else 'Direction-10-R3.blend')
    if dest.exists():raise FileExistsError('Preserve previous cuts. Use a fresh working copy.')
    graph=tr.solve(radius=L)
    tr.validate(graph)
    surface=camera_and_shell()
    horizon()
    traveler,sh,hd=hero(graph)
    suffix(traveler)
    stations=local_maps(graph)
    endings(stations[-1])
    tree=widen(graph,stations)
    continuity_links(sc,tree,wire=True)
    if prior is not None: match_exit(prior)
    elif survey: test_exit_check()
    verify_retime=native_checks(surface,traveler,sh,hd,stations,tree)
    sc['clock']='Unvoiced geometry survey' if survey else 'R3 conformed'
    if not survey:
        audio_dir=Path(args[0]).resolve()
        if json.loads((audio_dir/'speech.json').read_text()).get('mode')=='automatic timing review':
            dest=D/'Direction-10-R3-Voice-Review.blend'
            if dest.exists(): raise FileExistsError(dest)
            sc['clock']='R3 automatic timing review'
        edit_clock=bind_audio(audio_dir)
        verify_retime(edit_clock)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    # Exercise the same clock change on the disposable open copy. Discard
    # those changes by reloading the untouched silent survey from disk.
    if survey and os.environ.get('DIRECTION_TEST_CLOCK'):
        assert (D.parent.parent/'public-survey.json').is_file()
        trial=json.loads(Path(os.environ['DIRECTION_TEST_CLOCK']).read_text())
        conform_actions(trial)
        verify_retime(trial)
    if survey and os.environ.get('DIRECTION_TEST_MIX'):
        assert not os.environ.get('DIRECTION_TEST_CLOCK')
        test_clock=bind_audio(Path(os.environ['DIRECTION_TEST_MIX']).resolve(),fixture=True)
        verify_retime(test_clock)
        sc['clock']='Synthetic join verification only'
        trial=D/'Synthetic-check.blend'
        if trial.exists():raise FileExistsError(trial)
        bpy.ops.wm.save_as_mainfile(filepath=str(trial),compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(trial),load_ui=False)
        test=bpy.context.scene
        assert test['review_only'] and test.sequence_editor.sequences[0].sound.packed_file
        assert not any(lib.is_missing for lib in bpy.data.libraries)
        check_reopened_wide(test,tr.Tree.from_root(bpy.data.objects['Word Sphere | Common origin']),test_clock)
        print('Verified synthetic audio after reopen',test.frame_end)
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
    scene=bpy.context.scene
    assert not any(lib.is_missing for lib in bpy.data.libraries)
    reopened=tr.Tree.from_root(bpy.data.objects['Word Sphere | Common origin'])
    assert len(reopened.heads)==500 and len(reopened.spurs)==775
    continuity_links(scene,reopened)
    check_reopened_wide(scene,reopened,None if survey else edit_clock)
    if not survey:
        assert scene.sequence_editor.sequences[0].sound.packed_file
    print('Reopened',dest,scene.frame_end,'frames and',len(reopened.heads),'words')
if __name__=='__main__':
    build()
