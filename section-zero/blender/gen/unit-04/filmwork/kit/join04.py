"""Continue the Unit 3 tray and carry the same origin into the speed lift."""
import bpy,json
from mathutils import Vector
import grid_asset as G,leader_rig as L

def shown(o,first,last):
    for f,v in [(1,first>1),(first,False),(last,False),(last+1,True)]:
        o.hide_render=v
        o.keyframe_insert('hide_render',frame=f)
    for k in o.animation_data.action.fcurves.find('hide_render').keyframe_points:k.interpolation='CONSTANT'

def grid(s,start,ink):
    O=s.objects
    s.frame_set(1)
    holder=O['B037 | Suspended XY']
    # Carry the support height of the GEN heads into the initial pose.
    height=start['hub'][2]-holder.matrix_world.translation.z
    for frame,offset in ((1,height),(128,height),(194,0)):
        holder.delta_location.z=offset
        holder.keyframe_insert('delta_location',index=2,frame=frame)
    hub=bpy.data.objects.new('Hub | tray',None)
    s.collection.objects.link(hub);hub.empty_display_size=.085
    c=hub.constraints.new('COPY_LOCATION');c.name='Suspended plane';c.target=holder
    names=[o for o in O if o.name.startswith('Vector | ')]
    assert len(names)==13
    for root in names:
        c=root.constraints.new('COPY_LOCATION');c.name='Shared origin';c.target=hub
    s.frame_set(1);bpy.context.view_layer.update()
    assert (hub.matrix_world.translation-Vector(start['hub'])).length<1e-6
    # One linked asset replaces the old subdivisions and the later overlay.
    for o in O:
        if o.name.startswith(('Size division','History division','Major axis','Scale notch','Time notch','B037 | Parallel to ')):
            o.hide_render=True;o.hide_viewport=True
    occ=G.Occurrence('Size, history and speed','tray',start['hub'],start['grid_scale'],-60,1862,open_len=32,exit_len=17,env='workshop',reason='Inherit the tray. Lift its origin with the suspended plane.')
    made=G.place(occ,hub,G.link_asset(),s.camera)
    ob=made['grid'];md=ob.modifiers[G.MOD_WIDTH];nt=md.node_group
    ident=lambda name:G._ident(nt,name)
    mk=ident('Material')
    mat=md[mk].copy();mat.name='Teal ink to suspended grid'
    tree=mat.node_tree
    em=next(x for x in tree.nodes if x.type=='EMISSION')
    tint=tree.nodes.new('ShaderNodeMixRGB')
    tint.blend_type='MULTIPLY';tint.inputs[2].default_value=ink['grid_ink']
    tree.links.new(em.inputs[0].links[0].from_socket,tint.inputs[1]);tree.links.new(tint.outputs[0],em.inputs[0])
    for f,v in [(1,1),(108,1),(184,.10)]:
        tint.inputs[0].default_value=v;tint.inputs[0].keyframe_insert('default_value',frame=f)
    md[mk]=mat;md[ident('Floor px')]=ink['grid_floor']
    for f,v in [(1,1),(82,1),(149,.68),(435,.68),(535,.30),(1845,.30)]:
        ob['grid_alpha']=v;ob.keyframe_insert('["grid_alpha"]',frame=f)
    # The visible top of the brass axis grows into the keyframed speed pointer.
    sp=made['z'][0]
    for f,v in [(1,start['grid_scale']),(17,start['grid_scale']),(57,1.)]:
        sp.scale=(v,)*3;sp.keyframe_insert('scale',frame=f)
    shown(sp,1,57)
    shown(ob,1,1862)
    for name in ('Tag | SIZE','Tag | EARLIER','Tag | RECENT','Ink | smaller'):
        obj=O[name]
        dz=start['opening'][name][2]-obj.matrix_world.translation.z
        obj.delta_location.z+=dz
    # Keep the pins seated while the ground-level origins converge.
    for o in O:
        if o.name.startswith('Map pin | '):
            for f,h in [(1,0.),(69,.004),(128,.004),(194,0.)]:
                o.delta_location.z=h;o.keyframe_insert('delta_location',index=2,frame=f)
    s.frame_set(1);bpy.context.view_layer.update()
    return hub

def labels(s,base,start):
    O=s.objects
    items=json.loads((base/'unit3-build/spec/leaders.json').read_text())['items']
    for spec in items:
        name=spec['id']
        if name not in ('Leader thread | houseboat','Leader thread | carrack','B035 | Copper line'):continue
        old=O[name];col=old.users_collection[0]
        old.name='Reference • '+name;old.hide_render=True;old.hide_viewport=True
        args=dict(spec);to=dict(spec['to'])
        old_word=O[to['obj']]
        if old_word.name in ['Word | speedboat','Word | houseboat','Word | carrack']:
            to['local']=[v/max(.01,old_word.matrix_world.to_scale().x) for v in to['local']]
        args['to']=to
        line,a,b,_=L.build_leader(bpy,args,O,col)
        line.data.materials.append(old.active_material)
        end=15 if 'carrack' in name else 46
        for f,v in [(1,1.),(end-10,1.),(end,.03)]:
            line.scale=(v,1,v);line.keyframe_insert('scale',index=0,frame=f);line.keyframe_insert('scale',index=2,frame=f)
        shown(line,1,end)
    s.frame_set(1);bpy.context.view_layer.update()
    for n,point in start['opening'].items():
        assert n in O,n
        diff=(O[n].matrix_world.translation-Vector(point)).length
        if diff>.0001:print('OPENING OFFSET',n,diff,flush=True)
    assert max(abs(a-b)for row,r in zip(start['camera'],s.camera.matrix_world)for a,b in zip(row,r))<.0001
    s['Previous local frame']=4084;s['preceding frames']=8188

def apply(scene,base,start):
    grid(scene,start,json.loads((base/'start03.json').read_text()))
    labels(scene,base,start)

def contrast(s):
    # Keep the original brown pigment at tray level. As the support lifts,
    # let the same pigment emit enough light to read against the cabinets.
    O=s.objects
    mats=set()
    for o in O:
        if o.name.startswith(('Shaft | ','Filament | ','Glaze | ','Rim | ')) and o.active_material:
            mats.add(o.active_material)
        if o.name.startswith(('Shaft | ','Filament | ')):
            width=1.19 if o.name.startswith('Shaft') else 1.65
            for f,v in [(1,1.),(109,1.),(191,width)]:
                o.delta_scale.x=o.delta_scale.y=v
                for i in (0,1):o.keyframe_insert('delta_scale',index=i,frame=f)
    for m in mats:
        e=next((x for x in m.node_tree.nodes if x.type=='EMISSION'),None)
        if e is None:continue
        power=e.inputs['Strength']
        target=1.98 if ' | line' in m.name else (.64 if ' | tablet' in m.name else .45)
        for f,v in [(1,power.default_value),(108,power.default_value),(188,target)]:
            power.default_value=v;power.keyframe_insert('default_value',frame=f)
    s.frame_set(1)

def clearance(s):
    # Move the patrol model into the free space to the right of the cutter
    # card, mirroring the home model on the left. Its wake follows its parent.
    O=s.objects
    course=O['B043 | Patrol course']
    course.delta_location.x+=.995
    course.delta_location.z-=.715
    line=O['Connection | Patrol']
    line.active_material=line.active_material.copy()
    e=next(x for x in line.active_material.node_tree.nodes if x.type=='EMISSION')
    e.inputs['Color'].default_value=(.003,.12,.11,1)
    e.inputs['Strength'].default_value=.6
    line.delta_scale.x=line.delta_scale.y=2.
    # Side clearance for both the changing coordinate and the rising model.
    lift=O['Word | speedboat • lift']
    for f,v in [(1,0.),(78,0.),(160,.165),(240,.19),(326,.20),(510,.20),(611,0.)]:
        lift.delta_location.x=v
        lift.keyframe_insert('delta_location',index=0,frame=f)
    # Use the plane of the writing, then the plane of the 13 names.
    dof=s.camera.data.dof
    for f,focus,aperture in [(97,4.16,1.1),(481,4.16,1.1),(561,5.1,.95),(1842,5.1,.95)]:
        dof.focus_distance=focus;dof.aperture_fstop=aperture
        for prop in ('focus_distance','aperture_fstop'):
            s.camera.data.keyframe_insert('dof.'+prop,frame=f)
    s.frame_set(1)

def continue_arrows(s,start):
    # V7 locates a head by its base. GEN measures to the cone's very tip.
    # Use their world coordinates at the join and allow the tips to advance
    # to the pins during the single shallow tilt. Leave the lift untouched.
    O=s.objects;s.frame_set(1)
    for name,pt in start['apices'].items():
        root=O['Vector | '+name]
        head=O['Head | '+name]
        cone=next(c for c in head.children if c.type=='MESH')
        length=O['Length | '+name]
        assert length.parent==head.parent==root
        inv=root.matrix_world.inverted()
        coords=[(inv @ (cone.matrix_world @ v.co)).x for v in cone.data.vertices]
        diff=(inv @ Vector(pt)).x-max(coords)
        assert abs(diff+.072)<.00001,(name,diff)
        for f,alpha in [(1,1.),(9,1.),(97,0.)]:
            head.delta_location.x=diff*alpha
            head.keyframe_insert('delta_location',index=0,frame=f)
            length.delta_scale.x=1+alpha*(max(min(coords)+.006,length.scale.x)+diff-length.scale.x)/length.scale.x
            length.keyframe_insert('delta_scale',index=0,frame=f)
    s.frame_set(1)
