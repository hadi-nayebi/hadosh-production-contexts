"""R7 local plot invariant. Walk the actual Blender graph from the incoming shot.

The tests reconstruct the coordinates from the illustrative scores, independently
of the keyframe generator. Inspect the painted tips, shafts and all four strokes
of each incoming drawing on every local frame. An optional -- path writes JSON.
"""
from pathlib import Path
import bpy
import hashlib
import itertools
import math
import statistics
import sys
from mathutils import Vector as V, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from balance07 import (Ray, angle, average, camera, frame, loc, measured_table,
                       objects, read, scene, spec, visible, write_report)

indices = range(12)
pairs = tuple(itertools.combinations(indices, 2))
strokes = ('rim','line','detail','gold')


def identified():
    """Reject a substituted, cloned or unrelated local map before sampling."""
    homes = read('entrance')['next_entrance']['homes']
    assert len(homes) == 12
    replay = ('Associated | ', 'Associated word | ', 'Bundle | ', 'Home tie ', 'Home pin ')
    assert not any(o.name.startswith(replay) for o in objects), 'alternative material drawings'
    rays = [Ray(f'House {i:02}') for i in indices]
    details = []
    for i, (ray, row) in enumerate(zip(rays, homes, strict=True)):
        name = row['id']
        assert name == f'Home {i:02}'
        tip = objects['Tip | '+name]
        drawing = objects[name+' | building']
        assert ray.head.parent == tip and tip['word'] == row['word']
        assert ray.shaft.parent == objects['House spread | tail']
        assert drawing.parent == tip and ray.head.visible_camera and ray.shaft.visible_camera
        lines = [objects[name+' | '+s] for s in strokes]
        for obj, part in zip(lines, strokes, strict=True):
            assert obj.type=='CURVE' and obj.parent==drawing and obj.data.splines, obj.name
            assert obj['headword']==row['word'] and obj['stroke']==part and obj.visible_camera, obj.name
            assert obj.data.name == f"Dwelling | {row['word']} | {part}", obj.data.name
            assert not obj.modifiers and not obj.data.shape_keys, obj.name
        details.append(lines)
    members = {p for lines in details for p in lines}
    assert len(members)==len({o.data for o in members})==48
    assert {o for o in objects if o.type=='CURVE' and ('headword' in o or
            o.data.name.startswith('Dwelling | '))}==members, 'duplicate dwelling strokes'
    assert len({r.head for r in rays})==len({r.shaft for r in rays})==12
    fleet=scene.view_layers[0].layer_collection.children['02 • Fleet']
    assert scene.view_layers[0].use and not fleet.exclude and not fleet.collection.hide_render
    for part in members | {o for ray in rays for o in (ray.head,ray.shaft)}:
        assert part.name in fleet.collection.objects and part.active_material is not None, part.name
    return rays, details


def projector(graph):
    matrix = camera.calc_matrix_camera(graph, x=1280, y=720) @ camera.matrix_world.inverted()

    def point(p):
        q = matrix @ V((*p,1))
        assert q.w>0 and -q.w<=q.z<=q.w, (scene.frame_current, 'clip', p, q)
        return V(((1+q.x/q.w)*640, (1-q.y/q.w)*360))

    def box(obj):
        m = matrix @ obj.matrix_world
        corners = [m @ V((*p,1)) for p in obj.bound_box]
        assert all(q.w>0 and -q.w<=q.z<=q.w for q in corners), (scene.frame_current,obj.name,'clip')
        x = [(1+q.x/q.w)*640 for q in corners]
        y = [(1-q.y/q.w)*360 for q in corners]
        return min(x),max(x),min(y),max(y)
    return point,box


def gap(a,b):
    return max(a[0]-b[1], b[0]-a[1], a[2]-b[3], b[2]-a[3])


def union(boxes):
    return (min(a[0]for a in boxes),max(a[1]for a in boxes),
            min(a[2]for a in boxes),max(a[3]for a in boxes))


def center(box):
    return V(((box[0]+box[1])/2,(box[2]+box[3])/2))


def line_gap(a,b,box):
    """Signed SAT gap for a projected shaft against a rectangle."""
    x0,x1,y0,y1=box
    c=center(box)
    v=(b-a).normalized()
    return max(x0-max(a.x,b.x),min(a.x,b.x)-x1,y0-max(a.y,b.y),min(a.y,b.y)-y1,
               abs((c-a).cross(v))-(abs(v.x)*(y1-y0)+abs(v.y)*(x1-x0))/2)


def sweep(rays,details,last,stats):
    """Read every mesh through the material hold. Record closest approaches."""
    graph=bpy.context.evaluated_depsgraph_get()
    labels=[o for o in objects if o.type=='FONT']
    track=read('entrance')['next_entrance']
    records=read('homes')['rows']
    hub=Matrix(track['world']).translation
    previous=None
    flat=math.floor(frame(15.26))
    settled=math.ceil(frame(25.26))
    end=math.floor(read('map')['cues']['B076']*30)
    def nearest(key,x,*detail):
        if key not in stats or x<stats[key][0]:
            stats[key]=[round(x,5),f,*detail]
    def largest(key,x,*detail):
        if key not in stats or x>stats[key][0]:
            stats[key]=[round(x,5),f,*detail]
    for f in range(1,last+1):
        scene.frame_set(f)
        assert scene.camera==camera and not scene.render.use_sequencer
        assert (loc('Hub | house map')-hub).length<2e-6
        point,box=projector(graph)
        names={o.name:box(o)for o in labels if not o.hide_render and o.color[3]>.25}
        art=[]; tips=[]; cones=[]
        pivot=point(hub)
        for i,ray in enumerate(rays):
            root,tip=ray.sample(.145)
            assert (tip-loc(f'Tip | Home {i:02}')).length<1e-6,(f,i,'detached head')
            assert (point(root)-pivot).length<.1,(f,i,'detached shaft')
            if f>=80:
                assert (root-hub).length<2e-6,(f,i,'local origin drift')
            for p in details[i]:
                visible(p.name,.095)
                assert p.data.bevel_factor_end-p.data.bevel_factor_start>.99 and p.data.bevel_depth>0, (f,p.name)
            icon=union([box(p) for p in details[i]])
            cone=box(ray.head)
            tip_px=point(tip)
            art.append(icon); cones.append(cone); tips.append(tip_px)
            for kind,rect in (('icon',icon),('head',cone)):
                margin=min(rect[0],1280-rect[1],rect[2],720-rect[3])
                nearest(kind+'_frame_margin',margin,i)
                assert margin>1,(f,i,kind,'off screen',rect)
            nearest('drawing_min_side',min(icon[1]-icon[0],icon[3]-icon[2]),i)
            nearest('drawing_alpha',min(p.color[3] for p in details[i]),i)
            nearest('arrow_alpha',min(ray.head.color[3],ray.shaft.color[3]),i)
            nearest('tip_radius',(tip_px-pivot).length,i)
            largest('art_offset',(tip_px-center(icon)).length,i)
            if previous:
                largest('icon_speed',(center(icon)-center(previous[0][i])).length,i)
                largest('tip_speed',(tip_px-previous[1][i]).length,i)
        if f>=1146:
            for i,row in enumerate(records):
                word=row['word']
                tag='Type | word '+word
                assert tag in names and objects[tag].data.body==word,(f,word,'word lost')
                caption=center(names[tag])
                offset=caption-center(art[i])
                assert abs(offset.x)<10 and 31<offset.y<63,(f,word,'word moved off its drawing',offset)
                if 1281<=f<=1311:
                    name='Type | score '+word
                    assert name in names and objects[name].data.body==str(row['wood']), (f,word,'score')
                    number=center(names[name])
                    nearest_art=min(indices,key=lambda j:(center(art[j])-number).length)
                    assert nearest_art==i and abs(number.y-center(art[i]).y)<9,(f,word,'ambiguous score')
        previous=(art,tips)
        for i,j in pairs:
            nearest('drawing_gap',gap(art[i],art[j]),i,j)
            # Castle and palace coincide on purpose until the wood lift.
            if (i,j)!=(0,2) or f>=settled:
                nearest('tip_gap',(tips[i]-tips[j]).length,i,j)
            if f>=end:
                nearest('settled_tip_gap',(tips[i]-tips[j]).length,i,j)
                nearest('settled_angle_deg',math.degrees((tips[i]-pivot).angle(tips[j]-pivot)),i,j)
                nearest('settled_cone_gap',gap(cones[i],cones[j]),i,j)
        for a,b in itertools.combinations(names,2):
            nearest('text_gap',gap(names[a],names[b]),a,b)
        for i in indices:
            for tag,rect in names.items():
                nearest('text_art_gap',gap(rect,art[i]),tag,i)
                nearest('text_cone_gap',gap(rect,cones[i]),tag,i)
                if f>=flat:
                    nearest('text_shaft_gap',line_gap(pivot,tips[i],rect),tag,i)
            for j in indices:
                nearest('icon_cone_gap',gap(art[i],cones[j]),i,j)
                if f>=flat:
                    nearest('icon_shaft_gap',line_gap(pivot,tips[j],art[i]),i,j)
        yield f,tips,pivot


def material_data():
    """Calculate local coordinates and centers from scores, never from delta."""
    old,_,_,_=measured_table()
    plot=read('material-examples')
    incoming=read('entrance')['next_entrance']
    basis=Matrix(incoming['world']).to_3x3()
    axes=plot['axes']
    scale=plot['scale']
    assert axes==['brick','stone','wood'] and len(scale)==3
    assert scale[0]>0 and scale[1]<0 and scale[2]==old['scale'][2]
    words=[v['word'] for v in old['rows']]
    assert set(plot['words'])==set(words) and len(words)==12, 'material plot lost vocabulary'
    records=[plot['words'][name] for name in words]
    scores=[item['scores'] for item in records]
    assert all(len(seq)==3 and all(math.isfinite(t) and 0<=t<=10 for t in seq) for seq in scores)
    means=[statistics.fmean(column) for column in zip(*scores,strict=True)]
    assert max(abs(a-b) for a,b in zip(means,plot['mean'],strict=True))<1e-9
    groups={k:[] for k in axes}
    local=[];world=[]
    for i,(item,score) in enumerate(zip(records,scores,strict=True)):
        assert score[2]==old['rows'][i]['wood'], (words[i], 'wood score changed')
        winner=axes[score.index(max(score))]
        assert max(score)>sorted(score)[-2] and item['example']==winner, (words[i],score,item['example'])
        groups[winner].append(i)
        p=V([(x-u)*d for x,u,d in zip(score,means,scale,strict=True)])
        local.append(p);world.append(basis @ p)
        assert (world[-1]-V(item['delta'])).length<1e-6, (words[i],world[-1],item['delta'])
    assert all(len(group)==4 for group in groups.values()),groups
    assert average(world).length<1e-7
    centers={k:average([world[i]for i in members])for k,members in groups.items()}
    links=read('map')['word_links']
    for k,indices0 in groups.items():
        assert words.index(links[k]) in indices0 and centers[k].length>.001
        assert (centers[k]-V(read('map')['illustration'][k])).length<1e-6, (k,'wrong concept direction')
        for i in indices0:
            assert min(centers,key=lambda t:angle(centers[t],world[i]))==k,(words[i],'ambiguous direction')
    assert {words.index(n)for n in ('cabin','hut')}.issubset(groups['wood'])
    return dict(groups=groups,centers=centers,words=words,scores=scores,
                means=means,scale=scale,axes=axes,local=local,world=world)


def return_curves(rays,hold):
    """No missing frame between a straight shaft and its curved continuation."""
    bends=[objects[f'Home {i:02} | approach'] for i in indices]
    assert len(set(bends))==12
    first={};last={};gap_error=alpha_error=0.
    for f in range(hold,1861):
        scene.frame_set(f)
        for i,(ray,curve) in enumerate(zip(rays,bends,strict=True)):
            def alpha(o):
                return o.color[3] if o.visible_camera and not o.hide_render and not o.hide_viewport else 0.
            tip,rod,bend=map(alpha,(ray.head,ray.shaft,curve))
            if f<1629:
                assert tip>.1 and rod>.1 and bend<.001,(f,i,'premature withdrawal',tip,rod,bend)
                ray.sample(.1)
                continue
            assert rod<.001, (f,i,'second shaft')
            if bend>.05 or tip>.05:
                assert min(bend,tip)>.001, (f,i,'head and curve separated',bend,tip)
                first.setdefault(i,f)
                if i in last:
                    assert last[i]+1==f,(f,i,'curve blink')
                last[i]=f
                assert (ray.tip()-loc(f'Tip | Home {i:02}')).length<1e-6
                a,b=curve.data.splines[0].bezier_points
                root,neck=curve.matrix_world@a.co,curve.matrix_world@b.co
                gap_error=max(gap_error,(root-loc('House spread | tail')).length,(neck-ray.neck()).length)
                alpha_error=max(alpha_error,abs(tip-bend))
    assert len(first)==len(last)==12 and set(first.values())=={1629}
    assert 1660<min(last.values()) and max(last.values())<1860, last
    assert gap_error<3e-6 and alpha_error<.025, (gap_error,alpha_error)
    return dict(return_curves=len(first),first_curve_frame=1629,last_curve_frames=last,
                max_neck_or_root_error=gap_error,peak_head_curve_opacity_difference=alpha_error)


def verify():
    assert scene.get('unit_revision')=='R8-candidate' and scene.frame_start==1 and scene.frame_end==3160
    assert (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(1280,720,100)
    rays,art=identified()
    numeric=material_data()
    _,_,old,inv=measured_table()
    last=math.floor(read('map')['cues']['B071']*30)+1
    assert last==1620
    start=math.floor(read('map')['cues']['B070']*30)
    end=math.floor(read('map')['cues']['B076']*30)
    assert (start,end)==(1319,1455)
    hold=math.ceil(frame(25.26))
    for i,word in enumerate(numeric['words']):
        tip=objects[f'Tip | Home {i:02}']
        assert tip['material_example']==next(k for k,g in numeric['groups'].items() if i in g)
        assert tip['score_order']==', '.join(numeric['axes'])
        assert list(tip['association_scores'])==numeric['scores'][i], (word,'stale or swapped scores')
    targets=numeric['local']
    delta=[b-a for a,b in zip(old,targets)]
    norm=sum(v.length_squared for v in delta)
    assert norm>0 and max(abs(v.z)for v in delta)<1e-7
    peak_target=peak_path=peak_wood=peak_center=0.
    transition=[];stats={}
    layer=scene.view_layers[0].layer_collection.children['Origin grid']
    active=layer.exclude
    grid=objects[read('entrance')['next_entrance']['grid']['name']]
    group_angles={}
    try:
        layer.exclude=False
        for f,tips,pivot in sweep(rays,art,last,stats):
            assert grid['grid_alpha']>.85 and not grid.hide_render,(f,'dropped grid')
            assert (loc(grid.name)-loc('Hub | house map')).length<2e-6
            if f<hold:
                continue
            actual=[inv@ray.tip() for ray in rays]
            peak_center=max(peak_center,average(actual).length)
            peak_wood=max(peak_wood,max(abs(a.z-b.z) for a,b in zip(actual,old)))
            if f<start:
                continue
            fraction=sum((p-a).dot(v) for p,a,v in zip(actual,old,delta))/norm
            transition.append(fraction)
            peak_path=max(peak_path,max((a+v*fraction-p).length for a,v,p in zip(old,delta,actual)))
            if f<end:
                continue
            peak_target=max(peak_target,max((p-b).length for p,b in zip(actual,targets)))
            if f==end:
                ia,ib=(numeric['words'].index(w) for w in ('cabin','hut'))
                cabin_angle=math.degrees((tips[ia]-pivot).angle(tips[ib]-pivot))
                actual_angle=angle(actual[ia],actual[ib])
                assert 7<cabin_angle<22 and 7<actual_angle<22, (cabin_angle,actual_angle)
                hues=[]
                for k,group in numeric['groups'].items():
                    color=V(rays[group[0]].head.color[:3])
                    hues.append(tuple(round(v,3) for v in color))
                    for i in group:
                        assert all((V(o.color[:3])-color).length<.001 for o in (rays[i].head,rays[i].shaft)), (k,i,'color disagrees with score')
                    marker=objects['Mean mark | '+k]
                    center=loc('Hub | house map')+numeric['centers'][k]
                    assert marker.parent==objects['Mean of words | '+k]
                    assert (loc(marker.parent.name)-center).length<2e-6,(k,'anchor misses arithmetic center')
                    offsets=[tips[i]-pivot for i in group]
                    bearing=sum(offsets,V((0.,0.)))/len(offsets)
                    deg=[math.degrees(v.angle(bearing)) for v in offsets]
                    group_angles[k]=max(deg)
                    assert max(deg)<45,(k,'dispersed group',deg)
                assert len(set(hues))==3
    finally:
        layer.exclude=active
    # Blender does not evaluate hidden children. Check each actual ring
    # once its own visibility interval has begun, against the same center.
    ring_frames={'wood':1620,'stone':1808,'brick':1837}
    for k,f in ring_frames.items():
        scene.frame_set(f)
        marker=visible('Mean mark | '+k,.2)
        center=loc('Hub | house map')+numeric['centers'][k]
        assert (loc(marker.parent.name)-center).length<2e-6
        anchor=loc('Hub | house map')
        actual=loc(marker.name)
        expected=center if k=='wood' else loc('Tip | small '+k)
        assert (actual-expected).length<2e-6, (k,f,'mark misses displayed point')
        assert (actual-anchor).normalized().dot((center-anchor).normalized())>.999999
    for f in range(1620,1745):
        scene.frame_set(f)
        for k in ('stone','brick'):
            assert objects['Mean mark | '+k].hide_render,(f,k,'early answer')
    print('LOCAL CLOSEST APPROACHES',stats,flush=True)
    assert max(peak_target,peak_wood,peak_center,peak_path)<3e-6,(peak_target,peak_wood,peak_center,peak_path)
    steps=[b-a for a,b in zip(transition,transition[1:])]
    assert abs(transition[0])<.0001 and abs(transition[-1]-1)<.0001
    assert min(steps)>-.0001 and max(steps)<.025,(min(steps),max(steps))
    assert sum(step>.0001 for step in steps)>80, 'abrupt regrouping'
    for key,minimal in [('drawing_gap',2),('drawing_min_side',26),('tip_radius',25),('tip_gap',14),
                        ('settled_tip_gap',45),('settled_angle_deg',8),('settled_cone_gap',2),('text_gap',3),('text_art_gap',3),('text_shaft_gap',2),('text_cone_gap',1),('icon_cone_gap',2),('icon_shaft_gap',2)]:
        assert stats[key][0]>minimal, (key,stats[key])
    assert stats['icon_speed'][0]<12 and stats['tip_speed'][0]<12, stats
    return dict(word_count=12,head_count=len(rays),shaft_count=len(rays),
                stroke_count=sum(len(lines) for lines in art),all_visible=[1,last],
                all_word_labels=[1146,last],all_wood_scores=[1281,1311],
                tested_instances=last*72,registered_grid=grid.name,distinct_dwellings=numeric['words'],
                transition_bounds=[start,end],axes=numeric['axes'],means=numeric['means'],scale=numeric['scale'],
                scores=dict(zip(numeric['words'],numeric['scores'])),
                groups={k:[numeric['words'][i]for i in group] for k,group in numeric['groups'].items()},
                centers={k:list(v) for k,v in numeric['centers'].items()},center_marks=ring_frames,
                max_target_error=peak_target,max_wood_drift=peak_wood,max_center_error=peak_center,
                cabin_hut_screen_deg=cabin_angle,cabin_hut_3d_deg=actual_angle,
                max_interpolation_error=peak_path,max_fraction_step=max(steps),group_spread_degrees=group_angles,
                screen_metrics=stats,material_sha256=hashlib.sha256((spec/'material-examples.json').read_bytes()).hexdigest(),
                **return_curves(rays,last))


if __name__=='__main__':
    report=verify()
    write_report('persistent',report)
    print('CONTINUOUS',report['all_visible'],report['stroke_count'],report['return_curves'])
