"""Inspect the evaluated Blender camera, site registration and label exposure.

Run without modifying the .blend, e.g.
  blender -b --factory-startup --disable-autoexec -t 2 Picture-08-GEN.blend \
    --python-exit-code 1 -P camera08.py -- output.json
Optional --csv path exports per-frame measurements. Image coordinates and
thresholds are normalized to 1280x720. A projected label height is an upper
bound on visibility. Object alpha is measured separately. Check occlusion in rendered frames.
"""
from pathlib import Path
import argparse, csv, json, hashlib, math, sys
from statistics import mean
import bpy
from mathutils import Vector, Matrix

def summary(values):
    if not values: return {}
    s=sorted(values)
    return {'min':round(s[0],3),'max':round(s[-1],3),
            'med':round(s[len(s)//2],3),'p95':round(s[int(len(s)*.95)],3)}
def runs(frames):
    out=[]
    for f in frames:
        if not out or f>out[-1][1]+1: out.append([f,f])
        else:out[-1][1]=f
    return out

# Screen-space inspection is deliberately separate from lighting and audio.
# The survey reads the saved dependencies and does not import the builder.
from itertools import combinations
import numpy as np

def longest(frames):
    return max((b-a+1 for a,b in runs(frames)),default=0)

def separation(a,b):
    return math.hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3]))

def bounds(coords):
    return (*coords.min(axis=0),*coords.max(axis=0))

def to_pixels(v):
    # Camera center is (0,0). The positive y axis points up.
    return v[:,:2]/v[:,3:]*np.array([640.,360.])

def triangle_hull_gap(v, rect):
    """Maximum separating-axis gap in pixels between a convex hull and a label.

    A positive result is a conservative lower bound on clearance. Projecting
    the local bounding box encloses the complete rendered arrow, including
    the base of its cone. Alpha is checked before this test.
    """
    a,b,c,d=rect
    R=np.array(((a,b),(c,b),(c,d),(a,d)))
    # Projected corners of a cuboid. Extra axes are harmless and allow
    # either ordering of Blender's eight bounding-box corners.
    u=v[np.triu_indices(8,k=1)[0]]-v[np.triu_indices(8,k=1)[1]]
    lengths=np.hypot(u[:,0],u[:,1])
    u=u[lengths>1.e-6]/lengths[lengths>1.e-6,None]
    axes=np.vstack((np.eye(2),np.column_stack((u[:,1],-u[:,0]))))
    p=axes@v.T
    q=axes@R.T
    return float(max((q.min(axis=1)-p.max(axis=1)).max(),(p.min(axis=1)-q.max(axis=1)).max()))

class EarlyMiddle:
    def __init__(self,scene,mp,spec,toc,fps):
        obs=scene.objects
        self.scene=scene
        self.fps=fps
        self.cues={c['id']:c for c in toc['cues']}
        self.at=lambda t:1+round(t*fps)
        self.end=min(scene.frame_end,self.at(self.cues['B082.4']['start']+.54))
        self.sites=mp['sites']
        self.entrance=json.loads((spec/'entrance.json').read_text())
        self.center=Vector(self.entrance['origin'])
        self.radius=self.entrance['radius']
        self.anchors=[(obs['Tip | '+r['id']],obs['Concept | '+r['id']+' · head'],Vector(r['tip']))
                      for r in self.entrance['rays']]
        self.printers={}
        for o in obs:
            if o.name.startswith('Print | ') and o.type=='MESH':
                v=np.empty(len(o.data.vertices)*3,dtype=np.float32)
                o.data.vertices.foreach_get('co',v)
                v=v.reshape(-1,3)
                self.printers[o]=(np.column_stack((v,np.ones(len(v)))),Vector(v.mean(axis=0)))
        self.readable={o['text']:[] for o in self.printers}
        self.text=[o for o in obs if o.type=='FONT' and not o.name.startswith('Shade | ')]
        self.lines=[o for o in obs if o.type=='MESH' and
                    (o.name.endswith((' · head',' · shaft')) or o.name.startswith(('Location | ','Map origin | ','Lift glow ','Registration | ')))]
        self.memory=next(o for o in obs if o.name.startswith('Memory • ') and o.type=='MESH')
        nodes=self.memory.active_material.node_tree.nodes
        self.photos=[o.image for o in nodes if o.type=='TEX_IMAGE' and o.image]
        self.fades=[o.inputs[0] for o in nodes if o.type=='MIX_RGB' and not o.inputs[0].is_linked]
        self.examples=sorted((o for o in self.text if 'index' in o),key=lambda o:o['index'])
        self.aperture_frames=[[],[],[]]
        self.number_frames={}
        self.triplet=[]
        self.traveled=set()
        self.traces={}
        self.issues={}
        self.closest={}
        self.tip_count=0
        self.peak_tip=0
        self.peak_apex=0
        self.peak_hub=0
        self.peak_local=0
        self.peak_print=0
        self.max_ink_gap=0
        self.reg_counts={loc['word']:0 for loc in self.sites}
        self.step_counts=self.reg_counts.copy()
        self.first13={head.name:0 for _,head,_ in self.anchors}
        self.peak_step=0
        self.peak_misalignment=0
        self.max_radius_spread=0
        self.max_cards=0
        self.axis_dot=[]
        self.orthogonal=[]
        for o,(v,m) in self.printers.items():
            r=np.linalg.norm(v[:,:3],axis=1)
            self.max_radius_spread=max(self.max_radius_spread,float(np.ptp(r)))
            self.max_ink_gap=max(self.max_ink_gap,float(np.max(np.abs(r-1.00060))))
        self.start_chart=self.at(self.cues['B079.6']['start'])
        self.moment=0

    def flag(self,why,frame):
        self.issues.setdefault(why,[]).append(frame)

    def gap(self,kind,name,f,pixels):
        if kind not in self.closest or pixels < self.closest[kind]['px']:
            self.closest[kind]=dict(pair=name,frame=f,px=round(float(pixels),3))

    def print_layer(self,dg,view,eye,f,rect):
        for o,(v,m) in self.printers.items():
            if o.hide_render:continue
            ink=o.active_material.node_tree.nodes['Print exposure'].outputs[0].default_value
            if ink<.19:continue
            matrix=o.evaluated_get(dg).matrix_world
            pt=matrix@m
            if (pt-self.center).dot(eye-pt)<=0:continue
            projected=v@np.asarray(view@matrix).T
            if projected[:,3].min()<=0:
                self.flag('Print behind camera '+o.name,f)
                continue
            xy=to_pixels(projected)
            rect[o.name]=bounds(xy)
            if np.max(np.abs(xy)/[640.,360.])>=1:continue
            x,y=xy.T
            if np.ptp(x)<1:continue
            # A long word on a sloping curve can have a tall box while every
            # individual glyph is tiny. Measure the residual from its baseline.
            base=np.polyval(np.polyfit(x-x.mean(),y,2),x-x.mean())
            if np.ptp(y-base)>=15:self.readable[o['text']].append(f)

    def lettering(self,dg,view,f,rect):
        solid={}
        terms=[]
        for o in self.text:
            if o.hide_render or o.color[3]<.18:continue
            q=o.evaluated_get(dg)
            vv=np.column_stack((np.asarray(q.bound_box),np.ones(8)))@np.asarray(view@q.matrix_world).T
            if vv[:,3].min()<=0:
                self.flag('Card behind camera '+o.name,f)
                continue
            rect[o.name]=box=bounds(to_pixels(vv))
            if q.color[3]>=.85 and box[3]-box[1]>=15:
                solid[o.name]=q.data.body
                if 'index' in o:terms.append((o['index'],box[0]))
        for name,box in rect.items():
            margin=min(box[0]+640.,640.-box[2],box[1]+360.,360.-box[3])
            self.gap('frame',name,f,margin)
            if margin < -1.:self.flag('Clipped '+name,f)
        for a,b in combinations(rect,2):
            # Successive values intentionally share the exact counter position
            # during a brief dissolve. Other labels have distinct footprints.
            if all(x.startswith('Dimension count ') for x in (a,b)):continue
            g=separation(rect[a],rect[b])
            self.gap('lettering',a+' / '+b,f,g)
            if g<=0:self.flag('Text crossing '+a+' / '+b,f)
        if f>=self.start_chart:
            self.max_cards=max(self.max_cards,sum(k.startswith('Text | ') for k in rect))
        if not self.memory.hide_render and self.memory.color[3]>=.85 and len(self.fades)==2:
            a,b=[p.default_value for p in self.fades]
            for j,weight in enumerate(((1-a)*(1-b),a*(1-b),b)):
                count=('1 number','2 numbers','3 numbers')[j]
                label='Count • '+count
                terms_key='Meaning • '+count
                meaning=','.join(('size','history','speed')[:j+1])
                if weight>=.90 and solid.get(label)==count and solid.get(terms_key,'').replace(' ','')==meaning:
                    self.aperture_frames[j].append(f)
        for n,value in solid.items():
            if n.startswith('Dimension count '):
                self.number_frames.setdefault(value,[]).append(f)
        if terms:
            terms.sort()
            if any(a[1]>=b[1] for a,b in zip(terms,terms[1:])):self.flag('Coordinate order',f)
            self.traveled.update(i for i,_ in terms)
            if {1,2,3}<={i for i,_ in terms}:self.triplet.append(f)
        for name in ('man','brother','king','boat','house'):
            key='Text | '+name
            if key not in rect:continue
            t=self.scene.objects['Raised hub | '+name].evaluated_get(dg).matrix_world.translation
            p=view@t.to_4d()
            x,y=640*p.x/p.w,360*p.y/p.w
            g=separation(rect[key],(x,y,x,y))
            self.gap('name_to_lift',name,f,g)
            if g<19:self.flag('Lift clearance '+name,f)

    def shafts(self,dg,view,f,rect):
        if not rect:return
        for o in self.lines:
            if o.hide_render or o.color[3]<.18:continue
            q=o.evaluated_get(dg)
            vv=np.column_stack((np.asarray(q.bound_box),np.ones(8)))@np.asarray(view@q.matrix_world).T
            if vv[:,3].min()<=0:continue
            xy=to_pixels(vv)
            rough=bounds(xy)
            for label,target in rect.items():
                if separation(rough,target)>24:continue
                d=triangle_hull_gap(xy,target)
                category='halo' if o.name.startswith(('Location |','Map origin','Lift glow')) else 'arrow'
                self.gap(category,label+' / '+o.name,f,d)
                if d<0:self.flag('Contact '+label+' / '+o.name,f)

    def registration(self,dg,f):
        obs=self.scene.objects
        for tip,head,p in self.anchors:
            self.tip_count+=1
            self.peak_tip=max(self.peak_tip,(tip.evaluated_get(dg).matrix_world.translation-p).length)
            if not head.hide_render and head.color[3]>.95:
                self.first13[head.name]+=1
                apex=head.evaluated_get(dg).matrix_world@Vector((0,0,1))
                self.peak_apex=max(self.peak_apex,(apex-p).length)
        if f<self.start_chart:return
        chart=obs['ATLAS • Local chart'].evaluated_get(dg).matrix_world
        for loc in self.sites:
            name=loc['word']
            u,v=loc['u'],loc['v']
            k=Vector((math.sin(u)*math.cos(v),math.sin(v),math.cos(u)*math.cos(v)))
            base=chart@k
            site=obs['Local origin | '+name].evaluated_get(dg)
            mark=obs['Print | '+name].evaluated_get(dg)
            lifted=obs['Raised hub | '+name].evaluated_get(dg)
            self.peak_local=max(self.peak_local,(site.matrix_world.translation-base).length)
            # Blender can skip transforms for hidden viewport objects. Check
            # each print whenever the contour register is available and require
            # every location to have been measured.
            if not mark.hide_render and not mark.hide_viewport:
                self.reg_counts[name]+=1
                self.peak_print=max(self.peak_print,math.dist((u,v),(mark['u'],mark['v'])),
                                    (mark.matrix_world@k-base).length)
            self.peak_misalignment=max(self.peak_misalignment,
                (lifted.matrix_world.translation-base).cross((base-self.center).normalized()).length)
            # The moving name must share the hub's trajectory until the
            # first spoke opens. Use measured keys, never an absolute cutoff.
            tag=obs['Tag | '+name]
            if name not in self.traces:
                track=lifted.original.animation_data.action.fcurves.find('location',index=2)
                self.traces[name]=[round(k.co.x) for k in track.keyframe_points]
            a,b=self.traces[name][:2]
            if a<=f<=b:
                self.peak_hub=max(self.peak_hub,(tag.evaluated_get(dg).matrix_world.translation-lifted.matrix_world.translation).length)
            head=obs['Step | '+name+' · head']
            if not head.hide_render and head.color[3]>.99:
                # Compare the final target only during the common wide view,
                # after each local step has finished growing.
                group=loc['family']
                summary=obs['Text | Summary '+group]
                if not summary.hide_render and summary.color[3]>.95:
                    src=obs['Step | '+name+' · shaft'].evaluated_get(dg).matrix_world.translation
                    tip=head.evaluated_get(dg).matrix_world@Vector((0,0,1))
                    self.step_counts[name]+=1
                    self.peak_step=max(self.peak_step,(tip-src-Vector(head['world_displacement'])).length)

    def axes_check(self,dg,f):
        obs=self.scene.objects
        marker=obs.get('Right angle')
        if marker is None or marker.hide_render or marker.color[3]<.90:return
        legs=[obs['Line '+str(i)].evaluated_get(dg) for i in range(1,4)]
        if any(q.hide_render for q in legs):return
        rays=[(o.matrix_world.to_3x3()@Vector((0,0,1))).normalized() for o in legs]
        error=max(abs(a.dot(b)) for a,b in combinations(rays,2))
        self.axis_dot.append(error)
        if error<.0001:self.orthogonal.append(f)

    def sample(self,f,dg,view,eye):
        if f>self.end:return
        self.moment=f
        self.registration(dg,f)
        rect={}
        if f>=self.start_chart:self.print_layer(dg,view,eye,f,rect)
        self.lettering(dg,view,f,rect)
        self.shafts(dg,view,f,rect)
        self.axes_check(dg,f)

    def report(self):
        return dict(
            last_surveyed_frame=self.moment,required_through=self.at(self.cues['B082.2']['end']),
            registered_tips=len(self.anchors),tip_tests=self.tip_count,peak_tip_distance=self.peak_tip,
            print_tests=self.reg_counts,step_tests=self.step_counts,head_tests=self.first13,
            maximum_print_radius_error=self.max_ink_gap,
            peak_apex_distance=self.peak_apex,peak_site_distance=self.peak_local,
            peak_print_distance=self.peak_print,peak_lift_drift=self.peak_misalignment,
            peak_name_drift=self.peak_hub,peak_step_error=self.peak_step,
            maximum_print_radius_spread=self.max_radius_spread,largest_label_group=self.max_cards,
            print_runs={k:runs(x) for k,x in self.readable.items()},
            memory=dict(images=[q.name for q in self.photos],count_windows=[runs(x) for x in self.aperture_frames],
                        dimensions={k:runs(v) for k,v in self.number_frames.items()},
                        first_three_together=runs(self.triplet),stream_indices=sorted(self.traveled),
                        example_width=self.examples[0].parent.get('width') if self.examples else None,
                        coordinate_values=[o['illustrative_value'] for o in self.examples[:3]],
                        schematic=bool(self.examples and self.examples[0].parent.get('illustrative')),
                        right_angle=runs(self.orthogonal),axis_dot_max=max(self.axis_dot,default=None)),
            projected_clearance=self.closest,findings={k:runs(sorted(set(v))) for k,v in self.issues.items()},
            method='Screen projections at 1280 x 720, not a pixel test. Cards use Blender bounds, prints use visible curved meshes. Check projected arrow and halo envelopes at opacity 0.18 or greater. The contour print height test detrends the curved baseline and requires at least 15 px. Intentional numeric dissolves share one position. Inspect any flagged interval in the rendered output.')


def audit():
    cli=argparse.ArgumentParser()
    cli.add_argument('output',type=Path)
    cli.add_argument('--csv',type=Path)
    cli.add_argument('--start',type=int,default=1)
    cli.add_argument('--end',type=int)
    cli.add_argument('--early-middle',action='store_true',help='Inspect from the opening through the end of the plural comparison.')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    scene=bpy.context.scene
    fps=scene.render.fps/scene.render.fps_base
    begin=max(args.start,scene.frame_start); end=min(args.end or scene.frame_end,scene.frame_end)
    path=Path(bpy.data.filepath)
    spec=path.parent.parent/'unit8-build'/'spec'
    mp=json.loads((spec/'map.json').read_text())
    toc=json.loads((spec/'timing.json').read_text())
    if args.early_middle:
        boundary=next(c['start'] for c in toc['cues'] if c['id']=='B082.4')
        end=min(end,1+round((boundary+.54)*fps))
    if not 1<=begin<=end:raise ValueError('Invalid survey range')
    scene.frame_set(begin)
    sites=mp['sites']
    survey=EarlyMiddle(scene,mp,spec,toc,fps)
    timing={}
    for cue in toc['cues']:
        for w in cue.get('words',[]):
            timing.setdefault(w['word'].strip('.,?!:').lower(),[]).append(w['start'])
    obs=scene.objects
    atlas=obs['ATLAS • Concept sphere']
    patch=obs['ATLAS • Local chart']
    center=atlas.matrix_world.translation.copy()
    rad=atlas['unit_radius']
    plate=patch.matrix_world.copy()
    axis=(Matrix(mp['map_basis']).to_quaternion().to_matrix() @ Vector((0,0,1))).normalized()
    probes={s['word']:plate@Vector((math.sin(s['u'])*math.cos(s['v']),math.sin(s['v']),math.cos(s['u'])*math.cos(s['v']))) for s in sites}
    anchors={o.name.split(' | ')[1]:o.matrix_world.translation.copy() for o in obs if o.name.startswith('Tip | ')}
    probes.update({'center':center,'tips':sum(anchors.values(),Vector((0,0,0)))/len(anchors), 'boat_tip':anchors['boat']})
    tags=[o for o in obs if o.name.startswith('Text | ') and o.type=='FONT']
    before=None; rows=[]; old={}
    for f in range(begin,end+1):
        scene.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        camera=scene.camera.evaluated_get(dg)
        world=camera.matrix_world.normalized()
        pos=world.translation
        rot=world.to_quaternion()
        forward=rot@Vector((0,0,-1))
        right=rot@Vector((1,0,0))
        up=rot@Vector((0,1,0))
        lens=camera.data.lens
        scale=1280*lens/camera.data.sensor_width
        view=camera.calc_matrix_camera(dg,x=1280,y=720)@world.inverted()
        survey.sample(f,dg,view,pos)
        def project(p):
            q=view@p.to_4d()
            if q.w<1.e-6: return None
            return (640*(1+q.x/q.w),360*(1-q.y/q.w),scale*rad/q.w)
        r={'f':f,'s':round((f-1)/fps,4),'lens':lens,'eye_r':(pos-center).length/rad,
           'shell_clearance_r':(pos-center).length/rad-1,'axis_deg':math.degrees((-forward).angle(axis))}
        if before:
            a,b,c,d,e=before
            delta=b.rotation_difference(rot)
            sine=math.sqrt(delta.x**2+delta.y**2+delta.z**2)
            r['turn_deg_s']=math.degrees(2*math.atan2(sine,abs(delta.w)))*fps
            r['yaw_deg_s']=math.degrees(math.atan2(forward.dot(d),forward.dot(c)))*fps
            r['pitch_deg_s']=math.degrees(math.atan2(forward.dot(e),forward.dot(c)))*fps
            r['travel_r_s']=(pos-a).length/rad*fps
            if len(rows)>1:
                r['turn_acc_deg_s2']=math.hypot(r['yaw_deg_s']-rows[-1]['yaw_deg_s'],r['pitch_deg_s']-rows[-1]['pitch_deg_s'])*fps
        before=(pos,rot,forward,right,up)
        pts=probes.copy()
        for name,key in [('hub','Origin | apparent to distant'),('mean','English • mean · head')]:
            if key in obs:
                ob=obs[key].evaluated_get(dg)
                if not ob.hide_render:
                    pts[name]=ob.matrix_world @ Vector((0,0,1 if name=='mean' else 0))
        for card in tags:
            if card.hide_render: continue
            o=card.evaluated_get(dg)
            m=o.matrix_world; name='label_'+o.name.split(' | ')[1]
            corners=[m@Vector(o.bound_box[i]) for i in (0,3,4,7)]
            xy=[project(p) for p in corners]
            if None in xy: continue
            h=max(p[1] for p in xy)-min(p[1] for p in xy)
            if h<1:continue
            r[name+'_height']=h
            r[name+'_alpha']=o.color[3]
            pts[name]=sum(corners,Vector((0,0,0)))/4
        projected={n:project(p) for n,p in pts.items()}
        for n,p in projected.items():
            if not p:continue
            x,y,zoom=p
            if not (0<=x<=1280 and 0<=y<=720): continue
            r[n+'_x']=x;r[n+'_y']=y;r[n+'_px_r']=zoom
            last=old.get(n)
            if last and 0<=last[0]<=1280 and 0<=last[1]<=720:
                r[n+'_px_f']=math.dist(p[:2],last[:2])
                r[n+'_zoom_stops_s']=math.log2(zoom/last[2])*fps
        old=projected
        if all(k in r for k in ('hub_x','tips_x')):
            r['hub_to_tips_px']=math.hypot(r['hub_x']-r['tips_x'],r['hub_y']-r['tips_y'])
        rows.append(r)
    if args.csv:
        args.csv.parent.mkdir(parents=True,exist_ok=True)
        with args.csv.open('w',newline='') as out:
            writer=csv.DictWriter(out,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            writer.writeheader()
            writer.writerows({k:round(v,5) for k,v in r.items()} for r in rows)
    def stats(data,keys):
        output={}
        for key in keys:
            pairs=[(r[key],r['f']) for r in data if key in r]
            if pairs:output[key]={**summary([x for x,f in pairs]),'max_frame':max(pairs)[1],'min_frame':min(pairs)[1]}
        return output
    def active(data,field,thresh):
        return runs(r['f'] for r in data if r.get(field,0)>=thresh)
    general=['turn_deg_s','turn_acc_deg_s2','travel_r_s','axis_deg','tips_px_f','tips_px_r','tips_zoom_stops_s','hub_to_tips_px','hub_px_f','mean_px_f','boat_tip_px_f','lens']
    markers=sorted((m.frame,m.name) for m in scene.timeline_markers if m.name.startswith('B'))
    sections={}
    for (i,c),(j,_) in zip(markers,markers[1:]+[(end+1,'end')]):
        data=[r for r in rows if i<=r['f']<j]
        if data:sections[c]=dict(frames=[i,j-1],stats=stats(data,general))
    labels={}
    for tag in tags:
        name=tag.name.split(' | ')[1]
        field='label_'+name+'_'
        full=[r for r in rows if r.get(field+'height',0)>=15 and field+'x' in r]
        if not full: continue
        labels[name]={'px15_frames':runs(r['f'] for r in full),
                      'px15_at_most_6px_motion_per_frame':runs(r['f'] for r in full if r.get(field+'px_f',10000)<=6),
                      'motion':stats(full,[field+'px_f',field+'height'])}
    def steady_pair(data, names):
        both=[r for r in data if all(r.get('label_'+a+'_height',0)>=15 and 'label_'+a+'_x' in r for a in names)]
        joint=runs(r['f'] for r in both)
        stable=runs(r['f'] for r in both if all(r.get('label_'+a+'_px_f',10000)<=6 for a in names))
        solid=runs(r['f'] for r in both if all(r.get('label_'+a+'_px_f',10000)<=6 and r.get('label_'+a+'_alpha',0)>.9999 for a in names))
        return dict(visible_15px=joint,steady_15px=stable,fully_opaque_steady=solid,
                    solid_hold_s=round(max([b-a+1 for a,b in solid]+[0])/fps,3),
                    longest_steady_s=round(max([b-a+1 for a,b in stable]+[0])/fps,3))
    locations={}
    for s in sites:
        n=s['word'];other=s['other']
        onset=next((t for t in timing.get(n,[]) if t>43),None)
        if onset is None:continue
        other_onset=next((t for t in timing.get(other,[]) if t>onset),onset+.5)
        data=[r for r in rows if onset-.85<=r['s']<other_onset+.75]
        frames=[1+round(onset*fps),1+round(other_onset*fps)]
        heights=[round(next((r.get('label_'+a+'_height',0) for r in rows if r['f']==f),0),2) for a,f in zip([n,other],frames)]
        joint=steady_pair(data,[n,other])
        locations[n]=dict(utterances=[onset,other_onset],spoken_frames=frames,
                 type_height_at_word_start=heights,
                 object_alpha_at_word_start=[round(next((r.get('label_'+a+'_alpha',0) for r in rows if r['f']==f),0),4) for a,f in zip([n,other],frames)],
                 both_labels_15px=joint['visible_15px'],
                 both_labels_15px_steady=joint['steady_15px'],
                 full_timeline=steady_pair(rows,[n,other]),
                 stats=stats(data,[n+'_px_f',n+'_zoom_stops_s',n+'_x',n+'_y',n+'_px_r','turn_deg_s']))
    result={'frames':[begin,end],'fps':fps,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'overall':stats(rows,general),'beats':sections,'sites':locations,'labels':labels,
            'method':'Evaluated optical pose and point projections. Positions and type heights at 1280x720. Type ≥15 px and motion ≤6 px/frame are inspection aids, not perceptual cutoffs. Solid runs require full object alpha. Inspect occlusion in actual frames. Local windows start .85s before first noun, end .75s after the matched noun.'}
    result['comparison_labels']={family:steady_pair(rows,[n for s in sites if s['family']==family for n in (s['word'],s['other'])]) for family in sorted(set(s['family'] for s in sites))}
    result['mean_tip_scale_stops']=stats(rows,['tips_zoom_stops_s'])
    reveal_time=next(c['start'] for c in toc['cues'] if c['id']=='B082.6')
    result['offscreen_hub_from_perspective']=runs(r['f'] for r in rows if r['s']>=reveal_time and 'hub_x' not in r)
    result['origin_margin_px']=stats([r for r in rows if r['s']>=reveal_time],['hub_x'])
    result['early_middle']=survey.report()
    # Look through the *last* syllable. A target already in view at a
    # noun's onset may leave the frame before that noun is complete.
    windows={}
    def exposure(cue_id,word,names):
        cue=next(c for c in toc['cues'] if c['id']==cue_id)
        match=next((w for w in cue.get('words',[]) if w['word'].lower().strip('.,!?;:')==word),None)
        if not match:return {'missing_word':True}
        a,b=1+round(match['start']*fps),1+round(match['end']*fps)
        data=[r for r in rows if a<=r['f']<=b]
        prefixes=['label_'+n+'_' for n in names]
        return dict(names=names,frames=[a,b],observed=len(data),
                    minimum_alpha=round(min((r.get(k+'alpha',0.) for r in data for k in prefixes),default=0.),4),
                    minimum_height_px=round(min((r.get(k+'height',0.) for r in data for k in prefixes),default=0.),3),
                    peak_motion_px_frame=round(max((r.get(k+'px_f',1000.) for r in data for k in prefixes),default=0.),3))
    for site in sites:
        a,b=site['word'],site['other']
        cue='B080.1' if site['family']=='gender' else 'B082.2'
        windows[a]=exposure(cue,a,[a])
        windows[b]=exposure(cue,b,[a,b])
    windows['gender']=exposure('B082.1','gender',['Summary gender'])
    windows['plurality']=exposure('B082.2','plurality',
        ['Summary plurality']+[n for site in sites if site['family']=='plurality' for n in (site['word'],site['other'])])
    result['early_middle']['spoken_windows']=windows
    arrival=survey.at(survey.cues['B079.6']['start'])
    finish=survey.at(survey.cues['B082.2']['end'])
    result['early_middle']['flight']=stats([r for r in rows if arrival<=r['f']<=finish],
        ['turn_deg_s','turn_acc_deg_s2','shell_clearance_r','travel_r_s'])
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('CAMERA08',begin,end,'peak deg/s',result['overall']['turn_deg_s'])
if __name__=='__main__':audit()
