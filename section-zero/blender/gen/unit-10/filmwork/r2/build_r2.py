"""Direction 10 R2 | Blender 4.3.2 blocking study. No sound or editorial lock.
Run layout.cjs first. Work only on a fresh copy of the editable U10 package.
"""
from pathlib import Path
import sys, json, math, os
D = Path(__file__).resolve().parent
PARENT = D.parent
sys.path[:0] = [str(PARENT/'kit'), str(PARENT)]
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
import bmesh
from map_study import BASIS

frames = plan['frames']
pins = plan['pins']
normal = norm(plan['normal'])
assert round(lead*30)+len(frames)==plan['checks']['totalFrames']
duration = len(frames)/30
sc.frame_start, sc.frame_end = 1, len(frames)+round(lead*30)
sc.name = '10 • In through the raised boat map • R2 blocking'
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
                (139,'Pull back'), (158,'One bent path'), (171,'Hand off')):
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
        qlocal=rot('Y',-radians(side))@rot('X',-radians(down))@rot('Z',-radians(bank))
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
        keys(text,'location',[(-lead,off),(.55,off),(4.7,under),(145,under),(153,above)])
        envelope(text,[(-lead,1),(1.54-lead,1),(2.83-lead,0),(-2.2,0),(-1,1),
                       (130,1),(133,0),(154,0),(156,1),(176,1)])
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
        wide=ramp(t,139,157)
        h=interp(interp(interp(h0,.177,a),.052,b),.76,wide)
        w=interp(interp(interp(w0,.059,a),.016,b),.244,wide)
        gauge=interp(interp(interp(r0,.027,a),.010,b),.164,wide)
        go(sh,t,-axis*L)
        go(hd,t,-axis*h)
        last=turn(sh,t,qsh,last)
        key(hd,'rotation_quaternion',t,last)
        key(sh,'scale',t,(gauge,gauge,interp(l0,L-h*.89,a)))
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
    sh.shape_key_add(name='Straight view')
    bend=sh.shape_key_add(name='Reveal the local origins')
    from bisect import bisect_left
    radii=[v.length for v in path]
    assert all(a<b for a,b in zip(radii,radii[1:]))
    for v in bend.data:
        # Use the full circumference of each ring. Transport its cross
        # section with the tangent rather than flattening the elbow.
        x,y,z=v.co
        z0=z*(L-.76*.89)
        j=min(len(path)-1,max(1,bisect_left(radii,z0)))
        h=(z0-radii[j-1])/(radii[j]-radii[j-1])
        pos=path[j-1].lerp(path[j],h)
        tangent=norm(path[j]-path[j-1])
        pos+=Z.rotation_difference(tangent)@V((x*.164,y*.164,0))
        v.co=(pos.x/.164,pos.y/.164,pos.z/(L-.76*.89))
    for t,value in ((0,0),(157,0),(164,1)):
        bend.value=value
        bend.keyframe_insert(data_path='value',frame=frame(t))
    return traveler,sh,hd

def ride_label(name,word,target,xy,px,a,b,c,d,hue=pale):
    return label(name,word,target,xy,px,fade(a,b,c,d),hue,main)

def suffix(traveler):
    end=anchor('Boatness endpoint',Q@gap,main,traveler)
    steel=boost('#ffdc83',1.52)
    # As in Unit 5 the shared direction extends through the raised origin.
    # Only the short amber comparison segment originates at the local hub.
    base=Z*pins[0][1]
    result=beam('The mean we named',main,road,base,Z*L+gap,steel,.008,10.15,14.,
                fade(10.15,11.15,31.2,34),head=7)
    ride_label('Boatness tip','boatness',end,(0,51),51,14,15,32,33.6,steel)
    go(end,12,Q@gap)
    go(end,22.5,Q@gap)
    side=arrow('The carried ending',main,traveler,zero,Q@gap,mint,.0042,.032,.011)
    allparts(side,fade(21,22,171,174))
    for row in rows(21,176):
        t=row[0]
        strength=1+.18*ramp(t,50,52)+.35*ramp(t,72,74)+.52*ramp(t,94,97)
        # Local examples reinforce one displacement. Only the discovery
        # expands the scale, leaving the base anchored at the common center.
        length=plan['height'][source_frame(t)-1]*max(.001,ramp(t,21,22.5))
        v=.0042*strength+.013*ramp(t,126,134)+.064*ramp(t,144,157)
        h=min(length*.3,.031+.095*ramp(t,126,134)+.14*ramp(t,144,157))
        morph(side,t,zero,Q@Y*length,v,h,v*2.55)
        if t>=22.5:go(end,t,Q@Y*length)
    ride_label('Suffix','ness',end,(86,-33),46,21.4,22.6,*view['stepExit'],mint)
    for j,(name,start) in enumerate(view['family']):
        ride_label('Family '+name,name,traveler,(0,-view['familyY'][j]),41,start,start+1.2,*view['familyExit'])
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
    stem=fam.bearing(name+' | '+word,maps,hub,where,c,.004,t0,t0+1.42,normal=Z)
    allparts(stem,fade(t0,t0+.7,meet+.1,meet+1.4))
    track=[V(p.co[:3]) for p in stem[0].data.splines[0].points]+[where]
    foot=anchor('Source | '+word,where,maps,hub)
    tip=anchor('Quality | '+word,gap,maps,foot)
    pair=arrow('Ending | '+word,maps,foot,zero,gap,mint,.004,.027,.012)
    allparts(pair,fade(t0+1.75,t0+2.9,meet+.18,meet+.75))
    route=plan['contacts'][word]
    assert (V(route[0][1:])-where).length<.00001
    for t,x,y,z in route:
        if t<meet:
            u=(len(track)-1)*(1-ramp(t,move,meet))
            j=min(int(u),len(track)-2)
            assert (track[j].lerp(track[j+1],u-j)-V((x,y,z))).length<.0003
        # Follow the carrier after contact so the fading step cannot split off.
        go(foot,t,V((x,y,z)))
    # Keep the spoke's name at its original tip until the moving step departs.
    mark=anchor('Source word | '+word,where,maps,hub)
    ride_label('Name '+word,word,mark,(0,-36),36,t0+1,t0+1.6,move-.12,move+.54)
    ride_label('Form '+word,derived,tip,(0,28),34,t0+2.45,t0+3.14,stop-.85,stop,mint)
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
        go(h,157,Z*z)
        go(h,164,BASIS@V(graph['nodes'][k]['xyz']))
        stations.append(h)
        landmark(name,h,[6.4,56.4,77,98,112][j],t+(.55 if j<4 else 11))
    boat,build,idea,noun,center=stations
    for j,(word,x,y,z,cc) in enumerate(fleet):
        c=tuple(E['active'][cc]['arrow']['shaft']['rgba'])
        tip=V((x*.95,y*.72,z*.95))
        a=7.75+.118*((j*7)%13)
        parts=fam.bearing('Fleet | '+word,maps,boat,tip,boost(c,2.05),.0047,a,a+1.45,normal=Z)
        allparts(parts,[(a,0),(a+.66,1),(16,1),(22,.38),(34,.38),(42,1),(51.5,1),(53.4,0)])
        reverse_light(parts[0],boat,45.4+.16*(j%7),51)
        if word in ('canoe','kayak','houseboat'):
            at=anchor('Fleet name | '+word,tip,maps,boat)
            _,source,(left,up),start,stop=next(v for v in view['fleet'] if v[0]==word)
            assert (V(source)-V((x,y,z))).length<1e-5
            ride_label('Fleet '+word,word,at,(left,up),38,start,start+.72,stop-.5,stop,tint(c,.8))
    arrival('Invention',build,'house','houseness',V(plan['readings'][0][2]),59,66.5,73,view['formExit'][0],boost('#ffbd76',1.4))
    for i,(word,_,point,read,move) in enumerate(plan['readings'][1:]):
        arrival('Describing an idea',idea,word,word+'ness',V(point),read-2.45,move,96,
                view['formExit'][i+1],boost('#89dcbb',1.4))
    # Familiar examples spread from the subsequent horizons. Keep grammar
    # roles at the center distinct from the noun examples at the noun hub.
    for h,t0,t1,words in [(build,57,73,['bridge','wheel','tool','ship']),
                            (idea,78,96,['plan','question','design']),
                            (noun,99,110,['person','place','thing']),
                            (center,113,124,['adverbs','verbs','adjectives','pronouns',
                                          'determiners','prepositions','conjunctions','interjections'])]:
        for j,w in enumerate(words):
            phi=2*pi*(j+.13)/len(words)
            p=V((.65*cos(phi),.27*sin(phi),.14*sin(2*phi)))
            if h in (build,idea):
                p.y=abs(p.y)+.04
            col=boost(['#7bdfff','#f5c482','#ec987a','#96d7bb'][j%4],1.1)
            u=t0+.22*j
            part=fam.bearing('Other bearing | '+w,maps,h,p,col,.003,u,u+1.8,normal=Z)
            allparts(part,fade(u,u+1.2,t1+.15,t1+1.15,.66))
            reverse_light(part[0],h,t1-3.8,t1)
            if h==center and j in (1,2):
                name,index,off=view['roles'][j-1]
                assert name==w and index==j
                endpoint=anchor('Role | '+w,p,maps,h)
                ride_label('Grammar '+w,w,endpoint,off,36,118.5+(j-1)*.5,119.5+(j-1)*.5,123.8,125,col)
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
    tree=ws.build(graph,parent=world,name='Word Sphere')
    primary=ws.physical_route(graph,'boat')
    house=ws.physical_route(graph,'house')
    assert len(primary)==6 and primary[:4]==house[:4]
    assert len(tree.heads)==500
    # Suppress the asset's own boat ink. The inherited shaft, head and
    # landmarks supply this path in every shot, including the outside view.
    for k,o in tree.elements():
        if k in primary:
            o.hide_render=True
            o.hide_viewport=True
            continue
        level=graph['nodes'][k]['level']
        select=k in house
        a=164 if select else 165+.68*level
        v=1 if select else .44 if level==5 else .31
        if select:o.color=boost('#61dfd0',1.65)
        if o.type=='CURVE':
            o.data.bevel_depth*=.56 if not select else 1.13
            keys(o.data,'bevel_factor_end',[(a,.0001),(a+1.67,1)])
        else:
            a+=1.4
        opacity(o,[(a,0),(a+.83,v),(172,v),(174,v if select else v*.51)])
        vis(o,[(a,176)])
    # Move the same origin lamps onto the registered bend before the other
    # branches become visible. There is no dissolve to a separate sphere.
    for j,h in enumerate(stations):
        o=byname[pins[j][0]+' | origin 0']
        earlier=pins[j][2]+(.55 if j<4 else 11)
        begin=[6.4,56.4,77,98,112][j]
        if j<4:
            envelope(o,[(begin,0),(begin+1,1),(earlier,1),(earlier+1.3,0),(152,0),(155,1),(176,1)])
            vis(o,[(begin,earlier+1.3),(152,176)])
        else:
            envelope(o,[(begin,0),(begin+1,1),(176,1)])
            vis(o,[(begin,176)])
        size(o,[(0,.015),(138,.015),(156,.34),(164,.38)])
    a=byname['Source word | house']
    target=BASIS@V(graph['nodes'][house[-1]]['xyz'])-BASIS@V(graph['nodes'][primary[3]]['xyz'])
    assert (BASIS@V(graph['nodes'][house[-1]]['xyz'])-V(plan['house'])).length<.001
    go(a,145,a.location.copy())
    go(a,164,target)
    for part in ('Text','Shade'):
        o=byname[part+' | Name house']
        gain0=1. if part=='Text' else .84
        envelope(o,[(60,0),(60.6,gain0),(66.38,gain0),(67.04,0),(165,0),(166,gain0),(174,gain0),(176,0)])
        vis(o,[(60,67.04),(165,176)])
        v=o.location.copy()
        dx,dy=view['houseWide']
        keys(o,'location',[(145,v),(164,v+V((dx,dy+36,0))/36)])
    return tree

def native_checks(shell,traveler,sh,hd,stations):
    # Check native relationships before saving the silent proof. Render review
    # is still required: opacity, occlusion, haze, pacing, text and sound.
    from bpy_extras.object_utils import world_to_camera_view
    assert len([o for o in sc.objects if o.type=='CAMERA'])==1
    grids=[o for o in sc.objects if o.get('grid_asset') and not o.get('english_return')]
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
            assert shell.hide_render
            for word in E['active']:
                base=byname['Concept | '+word+' · shaft']
                assert not base.hide_render and (base.matrix_world.translation-(O+R0@prev.C)).length<.0002
        if 11.8<=at<=13.1:
            assert not shell.hide_render and not english_grid.hide_render
        if at<=16:
            pivot=byname['Tip | boat'].matrix_world.translation
            assert (pivot-(O+R0@home)).length<.0001
        assert (cam.matrix_world.translation-shell.matrix_world.translation).length>shell.scale.x
    def assert_labels():
        boxes=[]
        for o in labels:
            if o.hide_render or o.color[3]<.16:continue
            b=[pixel3(o.matrix_world@V(v)) for v in o.bound_box]
            x1,x2=min(v.x for v in b),max(v.x for v in b)
            y1,y2=min(v.y for v in b),max(v.y for v in b)
            assert min(v.z for v in b)>0 and min(x1,y1,1280-x2,720-y2)>10,(sc.frame_current,o.name,x1,x2,y1,y2)
            for name,l,r,u,d in boxes:
                assert x2<=l or x1>=r or y2<=u or y1>=d,(sc.frame_current,name,o.name)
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
        if name in ('invention','idea'):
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
    prev_side=True
    events=[]
    for i,entry in enumerate(frames):
        t=entry[0]
        sc.frame_set(frame(t))
        assert_labels()
        assert not sh.hide_render and not hd.hide_render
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
        if 40<=t<=115:
            left=world_to_camera_view(sc,cam,sh.matrix_world.translation)
            right=world_to_camera_view(sc,cam,hd.parent.matrix_world.translation)
            assert left.z>0 and left.x<0 and (right.z<0 or right.x>1),(t,left,right)
            assert not byname['Text | Home'].hide_render
    assert len(events)==2 and abs(events[0]-56.6)<.08 and abs(events[1]-144.87)<.08,events
    for i in range(round(lead*30)):
        sc.frame_set(i+1)
        assert_labels()
    print('R2 native camera crossings in unit seconds',[t+lead for t in events])
    sc.frame_set(1)

def build():
    graph=ws.solve(S/'words.json',L)
    ws.validate(graph)
    surface=camera_and_shell()
    horizon()
    traveler,sh,hd=hero(graph)
    suffix(traveler)
    stations=local_maps(graph)
    endings(stations[-1])
    tree=widen(graph,stations)
    native_checks(surface,traveler,sh,hd,stations)
    dest=D/'Direction-10-R2-Blocking.blend'
    if dest.exists():
        raise FileExistsError('Keep the previous proof. Build in a fresh copy.')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    print('Silent R2 blocking •',dest,len(tree.heads),'reference words')
if __name__=='__main__':
    build()
