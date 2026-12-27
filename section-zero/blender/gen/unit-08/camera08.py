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

def audit():
    cli=argparse.ArgumentParser()
    cli.add_argument('output',type=Path)
    cli.add_argument('--csv',type=Path)
    cli.add_argument('--start',type=int,default=1)
    cli.add_argument('--end',type=int)
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    scene=bpy.context.scene
    fps=scene.render.fps/scene.render.fps_base
    begin=max(args.start,scene.frame_start); end=min(args.end or scene.frame_end,scene.frame_end)
    path=Path(bpy.data.filepath)
    spec=path.parent.parent/'unit8-build'/'spec'
    mp=json.loads((spec/'map.json').read_text())
    toc=json.loads((spec/'timing.json').read_text())
    sites=mp['sites']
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
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('CAMERA08',begin,end,'peak deg/s',result['overall']['turn_deg_s'])
if __name__=='__main__':audit()
