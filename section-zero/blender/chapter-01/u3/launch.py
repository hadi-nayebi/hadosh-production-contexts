"""World-space dictionary flights. Controls use the 960 × 540 camera projection."""
import bpy, json
from mathutils import Vector
import motion

def _project(scene):
    cam=scene.camera
    return cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=960,y=540)@cam.matrix_world.inverted()

def _px(m,v):
    p=m@v.to_4d()
    return (480+480*p.x/p.w,270-270*p.y/p.w)

def _activation(root,begin,cutoff):
    # Keep viewport and rendered visibility synchronized at launch.
    for o in [root,*root.children_recursive]:
        if not o.animation_data or not o.animation_data.action:continue
        for c in o.animation_data.action.fcurves:
            if c.data_path not in ('hide_render','hide_viewport'):continue
            first=next((p for p in c.keyframe_points if p.co.y<.5 and p.co.x<=cutoff),None)
            if first is None:continue
            if first.co.x<=1:continue
            for p in c.keyframe_points:
                if p.co.x<first.co.x and p.co.x>1 and p.co.x>=begin:
                    p.co.x=begin-1
            first.co.x=begin
            c.update()
            assert c.evaluate(begin-1)>.5 and c.evaluate(begin)<.5,(o.name,c.data_path,begin)

def _before(o,path,start,end,vals):
    ac=o.animation_data.action
    for i in range(3):
        c=ac.fcurves.find(path,index=i)
        if not c:c=ac.fcurves.new(path,index=i)
        keep=bool(start+len(vals)-1==end and any(k.co.x==end for k in c.keyframe_points))
        for k in list(c.keyframe_points)[::-1]:
            if k.co.x<end or (not keep and k.co.x==end):
                c.keyframe_points.remove(k,fast=True)
        for k,v in enumerate(vals[:-1] if keep else vals):
            p=c.keyframe_points.insert(start+k,v[i],options={'FAST'})
            p.interpolation='LINEAR'
        c.update()

def _arc(src,dst,count,projection,top,bend):
    # Solve against the actual animated camera while keeping the path in
    # world space. Both endpoints are fixed, with constant acceleration.
    def calc(rise):
        up=Vector((bend if isinstance(bend,(int,float)) else 0,0,rise))
        points=motion.arc_points(src,dst,count,up,8./(count*count))
        pix=[_px(m,v)for m,v in zip(projection,points)]
        return points,pix
    lo=0.;hi=2.
    for _ in range(18):
        mid=(lo+hi)*.5
        if min(y for x,y in calc(mid)[1])<top:hi=mid
        else:lo=mid
    points,pix=calc(lo)
    apex=min(range(len(pix)),key=lambda k:pix[k][1])
    assert 0<apex<count and abs(pix[apex][1]-top)<.1,(src,dst,top,apex,pix[apex])
    # The three low destinations bank around the two rows of existing type.
    # Height still follows the same constant-acceleration solution.
    if isinstance(bend,tuple):
        a,b,c=bend
        for i,v in enumerate(points):
            t=i/count
            v.x+=4*t*(1-t)*(a+b*(t-.5)+c*(t-.5)**2)
        pix=[_px(m,v)for m,v in zip(projection,points)]
    return points,apex,pix

def _shift_keys(obj,delta):
    if not obj.animation_data or not obj.animation_data.action:return
    for c in obj.animation_data.action.fcurves:
        for pt in c.keyframe_points:
            if not 2490<=pt.co.x<=2598:continue
            for part in (pt.co,pt.handle_left,pt.handle_right):part.x+=delta
        c.update()

def _map_entrances(s):
    O=s.objects
    # Keep point and plaque entrances together without moving the data.
    for boat,old,new in [('longship',2529,2616),('trireme',2539,2608),
                         ('carrack',2549,2598),('houseboat',2569,2586)]:
        delta=new-old
        objects=set()
        for prefix in ['Vector','Map pin','Word']:
            src=O[prefix+' | '+boat]
            objects.update([src,*src.children_recursive])
        for ob in objects:_shift_keys(ob,delta)
    # Leave a clear landing space on the outside of the returning names.
    # Their reference positions are restored during the ensuing settle.
    for n,shift,a,b in [('yacht',-.34,2559,2576),('kayak',-.13,2579,2596)]:
        o=O['Word | '+n]
        x=o.delta_location.x
        o.keyframe_insert('delta_location',index=0,frame=2476)
        o.delta_location.x=x+shift
        o.keyframe_insert('delta_location',index=0,frame=2496)
        o.keyframe_insert('delta_location',index=0,frame=a)
        o.delta_location.x=x
        o.keyframe_insert('delta_location',index=0,frame=b)
    # Coracle touches down on the clear left edge beside the canoe and
    # advances to its final seat during the diminishing hops.
    o=O['Word | coracle']
    f=o.animation_data.action.fcurves.find('location',index=0)
    p=f.keyframe_points[-1]
    assert p.co.x==2519
    x=p.co.y
    for h in (p.co,p.handle_left,p.handle_right):h.y-=.38
    p.interpolation='BEZIER'
    p.handle_right=(2525.333,x-.231)
    k=f.keyframe_points.insert(2538,x)
    k.handle_left_type='FREE';k.handle_left=(2531.667,x)
    f.update()
    # Keep all settling bounces below the occupied row above them.
    for n,contact,amount in [('coracle',2519,.125),('hovercraft',2559,.25),
                            ('speedboat',2579,.36),('houseboat',2586,.32)]:
        f=O['Word | '+n].animation_data.action.fcurves.find('location',index=2)
        for k in f.keyframe_points:
            if contact<=k.co.x<=contact+19:
                for h in (k.handle_left,k.handle_right):h.y=k.co.y+amount*(h.y-k.co.y)
        f.update()


def _opening_legibility(sc):
    # Slip SIZE to the right of the galleon on descent. The world height,
    # both endpoints and the timing of the flight stay untouched.
    o=sc.objects['Tag | SIZE']
    sc.frame_set(161)
    inv=(o.parent.matrix_world@o.matrix_parent_inverse).to_3x3().inverted()
    M=o.animation_data.action.fcurves
    for i,k in enumerate(inv @ Vector((5.89,0.,0.))):
        if k==0.:continue
        c=M.find('location',index=i)
        for key in c.keyframe_points:
            if 140<key.co.x<161:
                t=(key.co.x-140)/21.
                key.co.y+=k*t*t*(1.-t)*(1.45-t)
        c.update()
    # Give SMALLER a temporary warm backing while it crosses the dark book.
    o=sc.objects['Ink | smaller']
    from math import sin,cos,pi
    sc.frame_set(155)
    data=bpy.data.meshes.new('R3 | SMALLER backing')
    r=.16
    x0,x1=min(p[0]for p in o.bound_box)-.18,max(p[0]for p in o.bound_box)+.18
    y0,y1=min(p[1]for p in o.bound_box)-.13,max(p[1]for p in o.bound_box)+.13
    v=[]
    for j,(x,y) in enumerate([(x1-r,y1-r),(x0+r,y1-r),(x0+r,y0+r),(x1-r,y0+r)]):
        for i in range(9):
            a=(j+i/8.)*pi/2
            v.append((x+r*cos(a),y+r*sin(a),0.))
    data.from_pydata(v,[],[list(range(len(v)))])
    cream=bpy.data.materials.new('R3 | Parchment')
    cream.use_nodes=True
    nt=cream.node_tree
    nt.nodes.clear()
    em=nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(1.,.83,.52,1.)
    em.inputs[1].default_value=1.21
    nt.links.new(em.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    data.materials.append(cream)
    border=bpy.data.objects.new('R3 | SMALLER backing',data)
    sc.collection.objects.link(border)
    border.parent=o
    border.location=(0.,0.,-.01)
    for p in ('visible_shadow','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter'):
        setattr(border,p,False)
    for f,k in [(166,1.),(170,.83)]:
        border.scale=(k,k,1.)
        border.keyframe_insert('scale',frame=f)
    for f,hidden in [(1,True),(140,False),(171,True)]:
        border.hide_render=border.hide_viewport=hidden
        border.keyframe_insert('hide_render',frame=f)
        border.keyframe_insert('hide_viewport',frame=f)


def install(sc,settings,controls):
    assert settings['projection']==[960,540]
    poses=settings['solo']
    O=sc.objects
    home=sc.frame_current
    manifest=[]
    _map_entrances(sc)
    for name,first,land,top,focus,bend in poses:
        o=O[name]
        target=land
        if isinstance(top,str): top=controls[top]
        sc.frame_set(target)
        # The registration is read from the angled cover itself. The point
        # remains on the red board, just inside the gilt edge.
        b=O['Dictionary | Right board']
        cover=[b.matrix_world@Vector(c)for c in b.bound_box]
        src=cover[0].lerp(cover[3],.085).lerp(cover[4].lerp(cover[7],.085),.074)
        src.z+=.016
        if name=='B022 | Label galleon':
            # Its old parent is collapsed until f195. The word has its own
            # copy of that exact registration, so it can leave the book early.
            p=bpy.data.objects.new('B022 | Dictionary departure',None)
            sc.collection.objects.link(p)
            p.matrix_world=o.parent.matrix_world.copy()
            o.parent=p
            bpy.context.view_layer.update()
        marker=O[focus] if focus else o
        dst=marker.matrix_world.translation.copy()
        offset=dst-o.matrix_world.translation
        at_land=o.scale.copy()
        R=(o.parent.matrix_world@o.matrix_parent_inverse).inverted()
        base=o.delta_location.copy()
        n=land-first
        if first<=155:
            projected=[]
            for f in range(first,land+1):
                sc.frame_set(f)
                projected.append(_project(sc))
            sc.frame_set(target)
        else:projected=[_project(sc)]*(n+1)
        points,apex,pix=_arc(src,dst,n,projected,top,bend)
        sizes=motion.grow_profile(n,apex)
        _activation(o,first,target)
        loc=[R@(v-offset*a)-base for v,a in zip(points,sizes)]
        assert (loc[-1]-o.location).length<.0001,(name,loc[-1],o.location)
        _before(o,'location',first,target,loc)
        _before(o,'scale',first-1,target,[Vector((0,0,0))]+[at_land*a for a in sizes])
        manifest.append([name,first,first+apex,land])
        o['Dictionary launch']=first
        o['Dictionary contact']=land
        o['Dictionary apex']=first+apex
        print('BOOK',name,first,land,first+apex,tuple(round(x) for x in pix[0]),tuple(round(x) for x in pix[-1]),flush=True)
    _opening_legibility(sc)
    _groups(sc,manifest,settings)
    # Match the flight index order independent of the solver's grouping.
    order=[row[0] for row in poses]+list(settings['landing'])
    assert len(manifest)==len(order)==len(set(order))
    sc['R4 | Dictionary']=json.dumps(sorted(manifest,key=lambda row:order.index(row[0])))
    sc.frame_set(home)

def _curves(o):
    a=o.animation_data
    return a.action.fcurves if a and a.action else ()

def _clear(c,lo,hi):
    for k in list(c.keyframe_points)[::-1]:
        if lo<=k.co.x<=hi:
            c.keyframe_points.remove(k,fast=True)
    c.update()

def _put(c,f,v,mode='LINEAR'):
    k=c.keyframe_points.insert(f,v,options={'FAST'})
    k.interpolation=mode

def _shift_arrow(scene,name,old,contact):
    objects=set()
    for prefix in ('Vector','Map pin'):
        obj=scene.objects[prefix+' | '+name]
        objects.update((obj,*obj.children_recursive))
    for obj in objects:
        for c in _curves(obj):
            for pt in c.keyframe_points:
                if old-21<=pt.co.x<=old+9:
                    for h in (pt.co,pt.handle_left,pt.handle_right):h.x+=contact-old
            c.update()

def _groups(sc,index,settings):
    import math
    PAIR,MAP=settings['pairs'],settings['map']
    a,b=settings['departure']
    O=sc.objects
    for first,group,prefix in [(a,PAIR,'Caption | '),(b,MAP,'Word | ')]:
        for name,n,x0,y0,top,bank,sweep,flare in group:
            word=O[prefix+name]
            old=settings['landing'][word.name]
            last=first+n
            sc.frame_set(old)
            cam=sc.camera
            m=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=960,y=540)@cam.matrix_world.inverted()
            inv=m.inverted()
            eye=cam.matrix_world.translation
            marker=O['Tag | '+name.upper()] if group is PAIR else word
            # The motion is defined at the centre of each plaque, even when
            # the original pivot was set off-centre for the sticker.
            dst=marker.matrix_world.translation.copy()
            off=dst-word.matrix_world.translation
            world_to_local=(word.parent.matrix_world@word.matrix_parent_inverse).inverted()
            d=m@dst.to_4d()
            x1,y1=480+480*d.x/d.w,270-270*d.y/d.w
            peak=(math.sqrt(y0-top)+math.sqrt(y1-top))**2
            board=O['Dictionary | Right board']
            corner=board.matrix_world@Vector(board.bound_box[0])
            ray=inv@Vector((x0/480-1,1-y0/270,0.,1.))
            ray=ray.to_3d()/ray.w-eye
            src=eye+ray*((corner.z+.016-eye.z)/ray.z)
            b=board.matrix_world.inverted()@src
            assert all(min(q[i]for q in board.bound_box)<=b[i]<=max(q[i]for q in board.bound_box) for i in (0,1)),(name,b)
            distance=(m@src.to_4d()).w
            length=d.w
            init=word.scale.copy()
            path=[];scales=[];heights=[]
            for i in range(n+1):
                t=i/n
                u=t*(1-t)
                x=x0+(x1-x0)*t+4*u*(bank+sweep*(t-.5)+flare*(t-.5)**2)
                y=y0+(y1-y0)*t-u*peak
                heights.append(y)
                z=distance+(length-distance)*t-u*1.4
                q=inv@Vector((x/480-1,1-y/270,0.,1.))
                route=eye+(q.to_3d()/q.w-eye)*(z*q.w)
                # Allow equal spacing on the cover before the types grow.
                # The far-right landing clears the size plate and yacht.
                r=min(1.,t/.44)
                compact,at=(.855,.65) if group is PAIR or name in ('longship','trireme','carrack') else ((.625,.885) if name=='hovercraft' else (.71,.60))
                grow=.035+compact*(1.-(1.-r)**2)+(.965-compact)*max(0.,(t-at)/(1-at))**2
                fac=grow*z/length
                path.append(world_to_local@(route-off*fac)-word.delta_location)
                scales.append(init*fac)
            assert (path[-1]-word.location).length<.002,(name,path[-1],word.location)
            # Reuse the already-checked seating bounces without introducing
            # a tangent from the new flight into the subsequent map motion.
            for c in _curves(word):
                if c.data_path not in ('location','scale'):continue
                vals=path if c.data_path=='location' else scales
                tail=[c.evaluate(old+i) for i in range(20)]
                _clear(c,0,old+19)
                if c.data_path=='scale':_put(c,first-1,0.)
                for i,p in enumerate(vals[:-1]):_put(c,first+i,p[c.array_index])
                for i,v in enumerate(tail):_put(c,last+i,v)
                c.update()
            _activation(word,first,old)
            if group is MAP:_shift_arrow(sc,name,old,last)
            apex=first+heights.index(min(heights))
            index.append([word.name,first,apex,last])
            word['Dictionary launch']=first
            word['Dictionary apex']=apex
            word['Dictionary contact']=last
    sc['R4 | Shared departures']=json.dumps(settings['departure'])
