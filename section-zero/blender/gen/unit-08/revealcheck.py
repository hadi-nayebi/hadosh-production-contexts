"""Survey a saved Unit 8 reveal, from the end of the chart to the final frame.

blender -b --factory-startup --disable-autoexec -t 2 Picture-08-GEN.blend \
    --python-exit-code 1 -P revealcheck.py -- evidence/reveal.json

Uses the native evaluated camera, geometry, compositor graph and phrase clock.
Distances are projected at 1280 x 720. These are geometry checks. Inspect
emitted frames for antialiasing, colour, glare and occlusion as well.
"""
from pathlib import Path
from itertools import combinations
from statistics import median
from math import hypot, sqrt, degrees, atan2, dist, acos
import argparse
import hashlib
import json
import sys

W,H=1280.,720.
EXAMPLES=('boat','house','sport')
RECALL=('boat','house','patrol','sport','transport')

def bounds(pts):
    x,y=zip(*pts)
    return min(x),min(y),max(x),max(y)

def margin(box):
    return min(box[0],box[1],W-box[2],H-box[3])

def separation(a,b):
    return hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))

def clearance(pts,box):
    """Conservative signed distance from projected geometry to type bounds."""
    from mathutils import Vector,geometry
    hull=[pts[k] for k in geometry.convex_hull_2d([Vector(p) for p in pts])]
    a,b,c,d=box
    q,r,s,t=bounds(pts)
    gap=max(a-s,b-t,q-c,r-d)
    for (x,y),(u,v) in zip(hull,hull[1:]+hull[:1]):
        h=hypot(y-v,u-x)
        if h<1.e-6:continue
        i,j=(y-v)/h,(u-x)/h
        p=[i*X+j*Y for X,Y in hull]
        q=[i*X+j*Y for X,Y in ((a,b),(a,d),(c,b),(c,d))]
        gap=max(gap,min(q)-max(p),min(p)-max(q))
    return gap

def lens_graph(scene):
    # Follow the sockets that actually feed the enabled composite.
    def source(socket,kind):
        n=socket.links[0].from_node
        if n.type!=kind or n.mute:raise ValueError('Expected enabled '+kind+' in the live image path')
        return n
    output,=[n for n in scene.node_tree.nodes if n.type=='COMPOSITE' and not n.mute]
    sw=source(output.inputs[0],'SWITCH')
    original=source(sw.inputs[0],'GLARE')
    source(original.inputs[0],'R_LAYERS')
    mix=source(sw.inputs[1],'MIX_RGB')
    gate=source(mix.inputs[0],'MATH')
    blur=source(gate.inputs[0],'BLUR')
    disc=source(blur.inputs[0],'ELLIPSEMASK')
    place=source(mix.inputs[2],'TRANSLATE')
    scale=source(place.inputs[0],'SCALE')
    center=source(scale.inputs[0],'TRANSLATE')
    if (source(center.inputs[0],'GLARE')!=original or source(mix.inputs[1],'GLARE')!=original
        or not center.use_relative or not place.use_relative or scale.space!='RELATIVE'
        or gate.operation!='MULTIPLY' or not scene.render.use_compositing):
        raise ValueError('Magnified and unmodified images must use the same active render')
    def sample():
        k,l=[q.default_value for q in scale.inputs[1:3]]
        a,b=[q.default_value for q in center.inputs[1:3]]
        x,y=[q.default_value for q in place.inputs[1:3]]
        return dict(enabled=sw.check,alpha=gate.inputs[1].default_value,
                    scale=(k,l),source=((.5-a)*W,(.5+b)*H),target=((.5+x*k)*W,(.5-y*l)*H),
                    circle=(disc.x*W,(1-disc.y)*H),radius=disc.mask_width*W/2.)
    return sample

def gather(start):
    import bpy
    import numpy as np
    from mathutils import Vector as V, Matrix
    sc=bpy.context.scene
    path=Path(bpy.data.filepath)
    if start<sc.frame_start or start>sc.frame_end:raise ValueError("Survey start outside scene")
    specs=path.parent.parent/'unit8-build'/'spec'
    def load(name):
        return json.loads((specs/(name+'.json')).read_text(encoding='utf-8'))
    mp=load('map')
    rail=load('camera')['reveal']
    rail.update(json.loads(sc['delivery_rail']))
    timing=load('timing')
    entrance=load('entrance')
    center=V(entrance['origin'])
    radius=entrance['radius']
    axis=(Matrix(mp['map_basis'])@V((0,0,1))).normalized()
    seeds={row['id']:V(row['tip']) for row in entrance['rays']}
    mean=sum(seeds.values(),V((0,0,0)))/len(seeds)
    far=center-axis*(mp['reach']*radius)
    fps=sc.render.fps/sc.render.fps_base
    obs=sc.objects
    lens=lens_graph(sc)
    labels=[o for o in obs if o.type=='FONT' and o.name.startswith('Text | ')]
    grids=[o for o in obs if o.get('grid_asset') and 'world_size' in o and o.name.startswith('Origin grid | ')]
    dots=obs['ATLAS • Surface dots']
    mesh=dots.data
    # Each original octahedron contracts to its own surface address.
    coarse=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    closed=coarse.copy()
    mesh.shape_keys.key_blocks['Points'].data.foreach_get('co',coarse)
    mesh.shape_keys.key_blocks['Only the map'].data.foreach_get('co',closed)
    coarse=coarse.reshape(-1,6,3)
    closed=closed.reshape(-1,6,3)
    centers=coarse.mean(axis=1)
    sphere=dict(count=len(centers),expected=mp['points'],
                contraction_drift=float(np.max(np.abs(closed-centers[:,None,:]))),
                radial_error=float(np.max(np.abs(np.linalg.norm(centers,axis=1)-1))),
                maximum_radius=float(np.max(np.linalg.norm(coarse,axis=2))))
    del coarse,closed,centers
    Z=V((0,0,1))
    X=V((1,0,0))
    data=[]
    meshes={}
    for f in range(start,sc.frame_end+1):
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        def ev(n):
            return obs[n].evaluated_get(dg)
        def M(n):
            return ev(n).matrix_world
        def present(o):
            return not o.hide_render and o.color[3]>=.12
        cam=sc.camera.evaluated_get(dg)
        world=cam.matrix_world.normalized()
        inv=world.inverted()
        proj=cam.calc_matrix_camera(dg,x=1280,y=720)
        view=proj@inv
        def px(v):
            p=view@v.to_4d()
            if p.w<=0:return None
            return W/2*(1+p.x/p.w),H/2*(1-p.y/p.w)
        def silhouette(v,r):
            # Tangents to the sphere in each camera plane.
            a,b,z=inv@v
            d=-z
            if d<=r:return None
            def extent(x):
                h=r*sqrt(d*d+x*x-r*r)
                return ((d*x-h)/(d*d-r*r),(d*x+h)/(d*d-r*r))
            l,h=extent(a)
            k,t=extent(b)
            return (W/2*(1-proj[0][2]+l*proj[0][0]),H/2*(1+proj[1][2]-t*proj[1][1]),
                    W/2*(1-proj[0][2]+h*proj[0][0]),H/2*(1+proj[1][2]-k*proj[1][1]))
        atlas=ev('ATLAS • Concept sphere')
        anchor=atlas.matrix_world.translation
        tail=M('Origin | apparent to distant').translation
        screen=px(center)
        hub=px(tail)
        ref=px(mean)
        delta=tail-center
        row=dict(f=f,center=screen,hub=hub,mean=ref,heading=list(world.to_quaternion()),lens=cam.data.lens,
                 view_axis=degrees((-(world.to_3x3()@Z)).angle(-axis)),
                 camera_distance=(world.translation-center).length/radius,
                 field=atlas['Point field'] if not dots.hide_render else 0.,
                 dot_contract=mesh.shape_keys.key_blocks['Only the map'].value,
                 outline=silhouette(center,radius),
                 outer=silhouette(center,radius*sphere['maximum_radius']),radius_error=abs(atlas.matrix_world.to_scale().x-radius),
                 origin_distance=delta.length/radius,depth_perp=delta.cross(axis).length,
                 center_error=(anchor-center).length,far_error=(tail-far).length,
                 mean_error=(M('Arithmetic mean of 13').translation-mean).length,
                 lens_crop=lens(),grids={},tips={},labels={},links={},contacts={})
        for o in grids:
            if o.hide_render:continue
            g=o.evaluated_get(dg)
            m=g.matrix_world
            p,q=px(m@(-X)),px(m@X)
            if not p or not q:continue
            name=o.name.split(' | ')[1]
            row['grids'][name]=dict(alpha=o['grid_alpha'],open=o['grid_reveal'],
                linked=any(t.type=='NODES' and t.node_group and t.node_group.library for t in g.modifiers),
                error=(m.translation-(center if name=='English map' else tail)).length,
                tilt=degrees(atan2(q[1]-p[1],q[0]-p[0])))
        for o in labels:
            if not present(o):continue
            q=o.evaluated_get(dg)
            pts=[px(q.matrix_world@V(v)) for v in q.bound_box]
            name=o.name.split(' | ')[1]
            if None in pts:raise ValueError('Text behind eye at frame '+str(f)+' '+name)
            card=dict(box=bounds(pts),alpha=q.color[3],body=q.data.body)
            row['labels'][name]=card
            if name.startswith(('Recall ','Example ')) or name in ('English','common origin'):
                target=(tail if name=='common origin' else mean if name=='English' else seeds[name.split()[-1]])
                card['anchor_error']=(M('Tag | '+name).translation-target).length
        for n in ['Reading line • lens']+['Reader • '+n for n in EXAMPLES]:
            if not present(obs[n]):continue
            o=ev(n)
            row['links'][n]=[px(o.matrix_world@p.co.to_3d()) for p in o.data.splines[0].points]
        def touch(name,points):
            if None in points:return
            box=bounds(points)
            for k,c in row['labels'].items():
                if separation(box,c['box'])>40:continue
                gap=clearance(points,c['box'])
                row['contacts'][k+' / '+name]=gap
        for n,points in row['links'].items():
            touch(n,points)
        def profile(o):
            if o.data not in meshes:
                meshes[o.data]=[v.co.copy() for v in o.data.vertices]
            return [px(o.matrix_world@v) for v in meshes[o.data]]
        def ray(name,target,base=None):
            head=ev(name+' · head')
            shaft=ev(name+' · shaft')
            out={}
            if not head.hide_render:
                tip=head.matrix_world@Z
                out.update(apex=px(tip),end_error=(tip-target).length)
                if row['labels']:touch(name+' head',profile(head))
                if not shaft.hide_render:
                    foot=shaft.matrix_world.translation
                    join=shaft.matrix_world@Z
                    line=target-base if base is not None else target-tail
                    out.update(foot=px(foot),
                               gap=max(0.,(head.matrix_world.translation-join).dot(line.normalized())),
                               overlap=max(0.,(join-head.matrix_world.translation).dot(line.normalized())))
                    if base is None:
                        out.update(retracted=(foot-tail).length/line.length,
                                   offset=(foot-tail).cross(line.normalized()).length)
                    else:
                        out.update(fraction=(tip-base).dot(line)/line.length_squared,
                                   start_error=(foot-base).length,offset=(tip-base).cross(line.normalized()).length)
                    if row['labels']:touch(name+' shaft',profile(shaft))
            return out
        for n,p in seeds.items():
            tip=M('Tip | '+n).translation
            t=row['tips'][n]=dict(point=px(tip),error=(tip-p).length)
            opal=ev('Opal | '+n)
            if not opal.hide_render:
                r=opal.matrix_world.to_scale().x
                t.update(opal_error=(opal.matrix_world.translation-p).length,opal_radius=r/radius,
                         opal_box=silhouette(tip,r))
            if n in EXAMPLES and present(obs['Recall highlight | '+n]):
                glow=ev('Recall highlight | '+n)
                t.update(spot_error=(glow.matrix_world.translation-p).length,spot=glow.color[3],
                         spot_box=silhouette(tip,glow.matrix_world.to_scale().x))
            t.update(ray('Concept | '+n,p))
        row['gold']=ray('English • mean',mean,far)
        if f%300==0:print('Surveyed',f,flush=True)
        data.append(row)
    with path.open('rb') as stream:
        digest=hashlib.file_digest(stream,'sha256').hexdigest()
    return dict(frames=[start,sc.frame_end],fps=fps,sha256=digest,sphere=sphere,
                rail=rail,cues={c['id']:c['words'] for c in timing['cues'] if c['id'].startswith('B082')},
                reach=mp['reach'],data=data)
def streaks(frames):
    out=[]
    for f in frames:
        if not out or f>out[-1][-1]+1:out.append([f,f])
        else:out[-1][-1]=f
    return out

def extremes(measures):
    vals=list(measures)
    if not vals:return {}
    low,high=min(vals),max(vals)
    return dict(min=round(low[0],8),min_frame=low[1],max=round(high[0],8),max_frame=high[1])

def center_of(box):
    return (box[0]+box[2])/2,(box[1]+box[3])/2

def speed(rows,key):
    return extremes((dist(a[key],b[key]),b['f']) for a,b in zip(rows,rows[1:])
                    if a[key] is not None and b[key] is not None)

def survey(raw):
    data=raw['data']
    fps=raw['fps']
    by_frame={r['f']:r for r in data}
    fail=[]
    report={k:raw[k] for k in ('frames','fps','sha256','sphere')}
    report['method']=('Measured at 1280 x 720. Camera tangents bound the unit sphere. Physical transforms are '
        'evaluated at every frame. Text tests use projected type bounds at 12% or more opacity and '
        'conservative convex profiles of visible heads, shafts and leaders. Inspect rendered frames separately.')
    def check(value,why):
        if not value:fail.append(why)
    def at(t):
        return round(fps*t)+1
    def span(a,b):
        return [r for r in data if at(a)<=r['f']<=at(b)]
    def seconds(runs):
        return round(max([b-a+1 for a,b in runs]+[0])/fps,3)
    def word(cue,term,which=0):
        entries=[w for w in raw['cues'][cue] if w['word'].lower().strip('.,!?:')==term]
        rec=entries[which]
        return span(rec['start'],rec['end'])
    def over(rows,key):
        return extremes((r[key],r['f']) for r in rows)
    def smallest(group):
        return dict(zip(('px','frame','pair'),min(group))) if group else {}
    def join(n):
        return [(t,r['f']) for r in data for t in r['tips'].values() if n in t]
    def tips_stat(n):
        return extremes((t[n],f) for t,f in join(n))
    def within(val,hi,label):
        check(bool(val) and val['max']<=hi,label)
    rail=raw['rail']
    hold=span(*rail['hold'])
    orbit=span(*rail['orbit'])
    side=span(*rail['side'])
    back=span(*rail['return'])
    end=data[-1]
    check(data[0]['f']<=at(raw['cues']['B082.2'][-1]['start']) and len(data)==end['f']-data[0]['f']+1,
          'Include the end of the plural comparison and the full pullback')
    shape=report['sphere']
    check(shape['count']==shape['expected'] and shape['radial_error']<2.e-5 and shape['contraction_drift']<2.e-5,
          'Point identities or their radii changed during contraction')
    drift={k:over(data,k) for k in ('center_error','mean_error','radius_error','depth_perp')}
    for k in ('error','opal_error','spot_error','end_error','offset','gap'):
        drift['tip_'+k]=tips_stat(k)
    for k,v in drift.items():
        within(v,.0002,'Registration drift in '+k)
    report['registration']=drift
    check(all(len(r['tips'])==13 for r in data),'Check the thirteen incoming concepts')
    opacity=extremes((r['field'],r['f']) for r in data)
    active=[r for r in data if r['field']>=.12]
    complete=[r for r in active if r['outline'] and margin(r['outline'])>=0]
    windows=streaks(r['f'] for r in complete)
    shape['visible_intervals']=windows
    shape['full_sphere_s']=seconds(windows)
    shape['field_weight']=opacity
    shape['framed_margin']=extremes((margin(r['outline']),r['f']) for r in complete)
    # The chart starts in close-up. Time the complete reveal from the
    # first frame with genuine breathing room around the whole point field.
    safe=[r for r in complete if r['outer'] and margin(r['outer'])>=32.]
    shape['outer_margin_32px']=streaks(r['f'] for r in safe)
    shape['safe_full_sphere_s']=seconds(shape['outer_margin_32px'])
    check(shape['safe_full_sphere_s']>=1.7,'Insufficient room or exposure for the complete sphere')
    shape['opacity_at_peak_size']=max((r['field'] for r in complete),default=0.)
    # Probe each physical opal during the transition to its matching cone.
    opals=[r for r in data if all(t.get('opal_radius',0)>.009 for t in r['tips'].values())]
    onscreen=[r for r in opals if all(t.get('opal_box') and margin(t['opal_box'])>0 for t in r['tips'].values())]
    shape['opal_hold']=streaks(r['f'] for r in onscreen)
    shape['opal_to_trace']=streaks(r['f'] for r in onscreen if all('retracted' in t for t in r['tips'].values()))
    for k in ('opal_hold','opal_to_trace'):
        check(seconds(shape[k])>.5,'Disconnected opals during '+k)
    full_trace=[r for r in data if all('retracted' in t for t in r['tips'].values())]
    progress=[(1.-max(t['retracted'] for t in r['tips'].values()),r['f']) for r in full_trace]
    shape['trace_progress']=extremes(progress)
    shape['trace_delta']=extremes((b-a,f) for (a,_),(b,f) in zip(progress,progress[1:]))
    shape['trace_drawing']=streaks(f for fraction,f in progress if .025<fraction<.995)
    check(progress and progress[0][0]<.06 and progress[-1][0]>.9999 and
          shape['trace_delta']['min']>-.0001,'The concepts must trace inward continuously')
    check(seconds(shape['trace_drawing'])>1.3,'Tracing the thirteen rays goes too fast')
    # During the first three frames of contraction a short shaft may still
    # lie inside its cone. Measure actual separation independently.
    shape['shaft_overlap']=tips_stat('overlap')
    shape['trace_with_apex']=streaks(r['f'] for r in full_trace if
        all(t.get('opal_radius',0)>.01 and 'apex' in t for t in r['tips'].values()))
    check(seconds(shape['trace_with_apex'])>.75,'Lost the physical tips during the trace')
    grids=report['grids']={}
    for name in ('English map','Language space'):
        visible=[(r['grids'][name],r['f']) for r in data if name in r['grids']]
        stable=[(g,f) for g,f in visible if g['alpha']>.3]
        g=grids[name]=dict(linked=bool(visible) and all(t['linked'] for t,f in visible),
                    window=streaks(f for t,f in visible),full=streaks(f for t,f in stable if t['open']>.99),
                    absolute_roll_deg=extremes((abs(t['tilt']),f) for t,f in stable),
                    maximum_drift=extremes((t['error'],f) for t,f in visible))
        check(g['linked'] and seconds(g['full'])>=1,'Grid asset, duration or reveal for '+name)
        within(g['maximum_drift'],.0001,'Grid detached from '+name)
        within(g['absolute_roll_deg'],.2,'Tilt in '+name)
    cards=[(name,label,r['f']) for r in data for name,label in r['labels'].items() if 'anchor_error' in label]
    contacts=report['clearances']={}
    contacts['edge']=smallest((margin(c['box']),f,n) for n,c,f in cards)
    contacts['between_labels']=smallest((separation(c['box'],d['box']),r['f'],n+' / '+m)
        for r in data for (n,c),(m,d) in combinations(r['labels'].items(),2) if 'anchor_error' in c)
    contacts['over_geometry']=smallest((v,r['f'],n) for r in data for n,v in r['contacts'].items())
    contacts['tips']=smallest((separation(c['box'],t['point']*2),f,name+' / '+n) for name,c,f in cards
        for n,t in by_frame[f]['tips'].items() if t['point'])
    for k,d in contacts.items():
        check(bool(d) and d['px']>0,'Inspect a possible type collision at '+k+' '+str(d))
    for k in ('edge','tips','between_labels'):check(contacts[k]['px']>=5.,'Small gap at '+k)
    # Dense, foreshortened tip clusters are part of this view. A close
    # approach by two independent tips is not a label crossing. Report
    # the pair separately and check each leader against its own endpoint.
    def segment_distance(p,a,b):
        x,y=p[0]-a[0],p[1]-a[1]
        dx,dy=b[0]-a[0],b[1]-a[1]
        k=min(1.,max(0.,(x*dx+y*dy)/max(1.e-8,dx*dx+dy*dy)))
        return hypot(x-k*dx,y-k*dy)
    leaders=report['leaders']={}
    for n in EXAMPLES:
        k='Reader • '+n
        name='Example '+n
        rows=[r for r in data if k in r['links'] and name in r['labels']]
        d=leaders[n]=dict(
            illuminated=streaks(r['f'] for r in rows if r['tips'][n].get('spot',0.)>.85),
            attached_px=extremes((dist(r['links'][k][0],r['tips'][n]['point']),r['f']) for r in rows),
            type_gap_px=extremes((separation(r['links'][k][-1]*2,r['labels'][name]['box']),r['f']) for r in rows),
            nearest_tip=smallest((dist(t['point'],r['tips'][n]['point']),r['f'],n+' / '+q)
                  for r in rows for q,t in r['tips'].items() if q!=n),
            nearest_other_leader_tip=smallest((segment_distance(t['point'],p,q),r['f'],n+' / '+u)
                  for r in rows for u,t in r['tips'].items() if u!=n
                  for p,q in zip(r['links'][k],r['links'][k][1:])))
        within(d['attached_px'],8.,'Leader left the '+n+' tip')
        within(d['type_gap_px'],22.,'Leader left the '+n+' label')
        check(d['type_gap_px']['min']>4. and seconds(d['illuminated'])>=1.,
              'Endpoint light or leader clearance on '+n)
    label=report['type']={}
    for n in sorted({n for n,c,f in cards}):
        held=[(c,f) for name,c,f in cards if name==n]
        a=label[n]=dict(visible=streaks(f for c,f in held),
          opaque=streaks(f for c,f in held if c['alpha']>.999),
          height=extremes((c['box'][3]-c['box'][1],f) for c,f in held),
          anchor=extremes((c['anchor_error'],f) for c,f in held),
          motion=extremes((dist(center_of(u['box']),center_of(v['box'])),g)
                  for (u,f),(v,g) in zip(held,held[1:]) if g==f+1))
        within(a['anchor'],.0001,'Label left its origin: '+n)
        check(a['height']['min']>=15.,'Small type: '+n)
        within(a['motion'],5.,'Label moves too fast: '+n)
    together=report['groups']={}
    for prefix,names,minimum in [('Recall ',RECALL,2.),('Example ',EXAMPLES,1.)]:
        frames=streaks(r['f'] for r in data if
            all(r['labels'].get(prefix+n,{}).get('alpha',0.)>.999 for n in names))
        together[prefix.strip()]=dict(full=frames,seconds=seconds(frames))
        check(seconds(frames)>=minimum,'Restore time for the '+prefix.strip()+' labels')
    # Watch the highlighted endpoints and the letters when the words are
    # spoken, not just at the center of an editorial hold.
    speech=report['words']={}
    for noun in EXAMPLES+('English','English again'):
        is_en=noun.startswith('English')
        key='English' if is_en else 'Example '+noun
        rows=word('B082.8','english',int(noun=='English again')) if is_en else word('B082.6a',noun)
        window=speech[noun]=dict(frames=[rows[0]['f'],rows[-1]['f']],
            alpha=extremes((r['labels'].get(key,{}).get('alpha',0.),r['f']) for r in rows))
        if not is_en:
            window['spot']=extremes((r['tips'][noun].get('spot',0.),r['f']) for r in rows)
            window['linked']=all('Reader • '+noun in r['links'] for r in rows)
            check(window['spot']['min']>.5 and window['linked'],'Missing highlighted endpoint for '+noun)
        check(window['alpha']['min']>=.55 and window['alpha']['max']>.98,'Check the fade at '+noun)
    live=[r for r in data if r['lens_crop']['enabled'] and r['lens_crop']['alpha']>.2]
    mask=report['side_lens']={}
    mask['window']=streaks(r['f'] for r in live)
    mask['at_full_level']=streaks(r['f'] for r in live if r['lens_crop']['alpha']>.999)
    mask['source_error']=extremes((dist(r['center'],r['lens_crop']['source']),r['f']) for r in live)
    mask['scale']=extremes((x,r['f']) for r in live for x in r['lens_crop']['scale'])
    mask['correspondence']=all('Reading line • lens' in r['links'] for r in live)
    def crop_margin(r):
        c=r['lens_crop']
        def enlarged(pt):
            return [dst+(val-src)*gain for val,src,dst,gain in zip(pt,c['source'],c['target'],c['scale'])]
        return min(c['radius']-dist(c['circle'],enlarged(t['point'])) for t in r['tips'].values())
    mask['tip_margin']=extremes((crop_margin(r),r['f']) for r in live)
    check(seconds(mask['at_full_level'])>1.7 and mask['correspondence'],'Missing lens or its connector')
    within(mask['source_error'],.25,'Lens no longer tracks the side pose')
    check(mask['scale']['min']>=2.99 and mask['scale']['max']<=3.01,'Check the magnification')
    check(mask['tip_margin']['min']>=0,'An enlarged tip is outside the lens')
    motion=report['motion']={}
    def qstep(a,b):
        u,v=a['heading'],b['heading']
        # q and -q are equivalent. Use the shorter arc of the two.
        chord=min(dist(u,v),dist(u,[-x for x in v]))
        from math import asin
        return degrees(4.*asin(min(.5*chord,1.)))*fps
    turns=[(qstep(u,v),v['f']) for u,v in zip(data,data[1:])]
    motion['rotation_deg_s']=extremes(turns)
    motion['rotation_change_deg_s2']=extremes((abs(y-x)*fps,f) for (x,_),(y,f) in zip(turns,turns[1:]))
    motion['local_axis_deg']=over(hold,'view_axis')
    motion['side_axis_deg']=over(side,'view_axis')
    motion['camera_clearance_r']=over(data,'camera_distance')
    def along(s,key,coord):
        return extremes((v[key][coord]-u[key][coord],v['f']) for u,v in zip(s,s[1:]))
    motion['orbit_hub_x_delta']=along(orbit,'hub',0)
    motion['return_hub_x_delta']=along(back,'hub',0)
    motion['return_mean_x_delta']=along(back,'mean',0)
    motion['depth_delta']=extremes((v['origin_distance']-u['origin_distance'],v['f']) for u,v in zip(orbit,orbit[1:]))
    motion['side_hub_motion']=speed(side,'hub')
    motion['side_mean_motion']=speed(side,'mean')
    visible=[r for r in data if r['f']>=hold[0]['f']]
    motion['hub_margin']=extremes((margin(r['hub']*2),r['f']) for r in visible)
    motion['hub_speed']=speed(visible,'hub')
    motion['mean_speed']=speed(visible,'mean')
    motion['tip_margin']=extremes((margin(t['point']*2),r['f']) for r in visible for t in r['tips'].values())
    check(motion['hub_margin']['min']>=40. and motion['tip_margin']['min']>=25.,'Hub or tip near the edge')
    check(motion['camera_clearance_r']['min']>1.,'Camera goes inside the sphere')
    within(motion['local_axis_deg'],.1,'The restored local view tilts away')
    check(max(abs(motion['side_axis_deg'][k]-90.) for k in ('min','max'))<.05,'Missing the orthogonal view')
    for k in ('side_hub_motion','side_mean_motion'):within(motion[k],.02,'Drift during the locked side view')
    check(motion['depth_delta']['min']>=-.0001,'The common origin moves backwards')
    # The common origin must land monotonically, within subpixel noise.
    motion['side_settle_px']=round(orbit[-1]['hub'][0]-min(r['hub'][0] for r in orbit),4)
    check(motion['side_settle_px']<.02 and motion['orbit_hub_x_delta']['max']<.02 and motion['hub_speed']['max']<4.,
          'Excess travel before the side lock')
    within(motion['rotation_deg_s'],30.,'Abrupt change of camera heading')
    within(motion['rotation_change_deg_s2'],45.,'Abrupt camera acceleration')
    within(motion['hub_speed'],10.,'Origin jumps')
    within(motion['mean_speed'],10.,'Concept center jumps')
    check(motion['return_hub_x_delta']['min']>=-.025
          and motion['return_mean_x_delta']['max']<=.025,'Origin or mean doubles back during its move')
    gold=report['english']={}
    moving=[r for r in data if 'fraction' in r['gold']]
    gold['start_drift']=extremes((r['gold']['start_error'],r['f']) for r in moving)
    gold['line_drift']=extremes((r['gold']['offset'],r['f']) for r in moving)
    gold['world_fraction']=extremes((r['gold']['fraction'],r['f']) for r in moving)
    gold['final_error']=end['gold']['end_error']
    def progress(r):
        x,y=r['hub']
        u,v=r['mean']
        p,q=r['gold']['apex']
        d,e=u-x,v-y
        return ((p-x)*d+(q-y)*e)/(d*d+e*e),abs((p-x)*e-(q-y)*d)/hypot(d,e)
    for r in moving:
        r['pursuit'],r['projected_offset']=progress(r)
        r['apex']=r['gold']['apex']
    gold['projected_lateral_error_px']=over(moving,'projected_offset')
    gold['apex_speed']=speed(moving,'apex')
    gold['projected_progress_delta']=extremes((v['pursuit']-u['pursuit'],v['f']) for u,v in zip(moving,moving[1:]))
    gold['world_progress_delta']=extremes((v['gold']['fraction']-u['gold']['fraction'],v['f']) for u,v in zip(moving,moving[1:]))
    gold['draw_range']=streaks(r['f'] for r in moving if .001<r['gold']['fraction']<.999)
    gold['draw_duration_s']=seconds(gold['draw_range'])
    gold['full_read_s']=seconds(label['English']['opaque'])
    gold['final_hold_s']=round((end['f']-at(rail['return'][-1])+1)/fps,3)
    check(gold['draw_duration_s']>=4. and gold['full_read_s']>=3. and gold['final_hold_s']>=3.,
          'Too little preparation or reading time for English')
    check(gold['world_fraction']['min']>=-.00001 and gold['world_fraction']['max']<=1.00001 and
          min(gold['projected_progress_delta']['min'],gold['world_progress_delta']['min'])>=-.0001,
          'The English arrow overshoots or doubles back')
    within(gold['start_drift'],.0001,'The English arrow leaves the common origin')
    within(gold['apex_speed'],9.,'Gold arrow jumps')
    within(gold['line_drift'],.0002,'The English arrow does not follow the original bearing')
    within(gold['projected_lateral_error_px'],.01,'A kink in the projected arrow')
    check(gold['final_error']<.0001 and end['far_error']<.0001,'Final endpoint differs from the shared geometry')
    check(set(end['labels'])=={'common origin','English'} and
          all(c['body']==n and c['alpha']>.999 for n,c in end['labels'].items()),'Incorrect final wording')
    check(all(set(r['labels'])=={'common origin','English'} and r['labels']['English']['alpha']>.99
          for r in data if r['f']>=speech['English']['frames'][1]),
          'English should stay clear through the final frame')
    report.update(ok=not fail,issues=fail)
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path,help='Save a portable JSON report to this path.')
    parser.add_argument('--start',type=int,default=2198,help='Frame to start the pullback survey.')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    result=survey(gather(args.start))
    args.output.parent.mkdir(exist_ok=True,parents=True)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    if not result['ok']:raise ValueError(' | '.join(result['issues']))
    print('Checked the reveal at frames',*result['frames'],'from the chart through English.')

if __name__=='__main__':main()
