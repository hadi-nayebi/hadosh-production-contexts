"""Read-only comparison of Chapter 2 controls in the two saved scenes.
Run from their common folder using blender -b -t 1 --factory-startup --disable-autoexec --python-exit-code 1 -P scope6.py
"""
from pathlib import Path
import sys
import hashlib
import json
import bpy
import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
START, END = 4894, 8229    # union of the inherited twelve home arrow exposures
FRAMES = 13024
OUT = np.arange(1,FRAMES+1)
OUT = OUT[(OUT < START) | (OUT > END)]


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def spans(mask):
    # Inclusive integer intervals.
    edges = np.flatnonzero(np.diff(np.r_[0,mask,0]))
    return [(int(a)+1,int(b)) for a,b in edges.reshape(-1,2)]


def channels(data):
    ad = data and data.animation_data
    if not ad or not ad.action:
        return {}
    assert not ad.nla_tracks
    return {(fc.data_path,fc.array_index):fc for fc in ad.action.fcurves if not fc.mute}


def visibility(o,fc,field):
    if fc is None:
        return [] if getattr(o,field) else [(1,FRAMES)]
    assert not fc.modifiers and len(fc.keyframe_points), o.name
    if all(p.interpolation == 'CONSTANT' for p in fc.keyframe_points):
        # Fractional holds from the inherited time remapping remain in effect until the next key.
        edges = sorted({1, FRAMES+1} | {int(np.ceil(p.co.x)) for p in fc.keyframe_points
                                        if 1 < p.co.x <= FRAMES})
        mask = np.zeros(FRAMES,dtype=bool)
        for a,b in zip(edges,edges[1:]):
            mask[a-1:b-1] = fc.evaluate(a) < .5
        return spans(mask)
    return spans(np.array([fc.evaluate(f) < .5 for f in range(1,FRAMES+1)]))


def signature(fc):
    pts = fc.keyframe_points
    digest = hashlib.sha256(str((fc.extrapolation,len(fc.modifiers))).encode())
    kinds = np.empty(len(pts),np.int32)
    pts.foreach_get('interpolation',kinds)
    digest.update(kinds)
    vals = np.empty(2*len(pts),np.float32)
    for attr in (('co','handle_left','handle_right') if np.any(kinds==2) else ('co',)):
        pts.foreach_get(attr,vals)
        digest.update(vals)
    return digest.hexdigest()


def capture(path):
    print('Inspecting',path,flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s = bpy.context.scene
    assert s.frame_start == 1 and s.frame_end == FRAMES and s.render.fps == 30
    assert len(bpy.data.scenes) == 1 and not any(m.camera for m in s.timeline_markers)
    if s.frame_current != 1:
        s.frame_set(1)
    objects, global_samples = {}, {}
    for o in s.objects:
        action = channels(o)
        vis = [visibility(o,action.get((k,0)),k) for k in ('hide_render','hide_viewport')]
        attrs = (o.type, o.parent and o.parent.name, o.data and o.data.name,
                 tuple(o.location), tuple(o.rotation_quaternion), tuple(o.rotation_euler),
                 tuple(o.scale), tuple(o.color))
        sig = {}
        for prefix,curves in [('object',action),('data',channels(o.data))]:
            for (field,index),fc in curves.items():
                key = (prefix,field,index)
                if field in ('hide_render','hide_viewport'):
                    continue
                sig[key] = signature(fc)
                if o==s.camera or (o.name.startswith('arrow/step.wood/') and field=='color' and index==3):
                    global_samples[o.name,key] = np.array([fc.evaluate(f) for f in range(1,FRAMES+1)],np.float32)
        objects[o.name] = (vis,sig,attrs)
    return objects, global_samples, s.camera.name


def outside(intervals):
    return [(max(a,x),min(b,y)) for a,b in intervals for x,y in [(1,START-1),(END+1,FRAMES)]
            if max(a,x)<=min(b,y)]


p,q = (ROOT/f'final{i}/Chapter-2.blend' for i in (5,6))
digests = [sha(p),sha(q)]
a,old_samples,camera = capture(p)
b,new_samples,new_camera = capture(q)
assert camera == new_camera and a.keys() <= b.keys()
assert old_samples.keys() == new_samples.keys()
retired, changed, issues, sampled, new_drawings = {}, {}, [], {}, []
for name in sorted(a):
    (old,sig,attrs), (new,now,post) = a[name], b[name]
    if old != new:
        retired[name] = dict(r5_render=old[0],r6_render=new[0])
        if old[0] != old[1] or new[0] != new[1]:
            retired[name].update(r5_viewport=old[1],r6_viewport=new[1])
        if any(outside(x) != outside(y) for x,y in zip(old,new)):
            issues.append([name,'exposure changed outside homes'])
    amended = [k for k in sorted(sig.keys() | now.keys()) if sig.get(k)!=now.get(k)]
    if amended or attrs != post:
        fields = sorted({x[0]+'.'+x[1] for x in amended})
        if attrs != post:
            fields.append('initial properties')
        changed[name] = fields
        if outside(old[0]) or outside(new[0]):
            uncovered = [k for k in amended if (name,k) not in old_samples]
            if uncovered or attrs != post:
                issues.append([name,'shared control needs inspection',uncovered,attrs!=post])
for (name,key),x in old_samples.items():
    y = new_samples[name,key]
    changed_intervals = spans(x!=y)
    if changed_intervals:
        sampled[str((name,*key))] = changed_intervals
    if np.any(x[OUT-1]!=y[OUT-1]):
        issues.append([name,key,'control changed outside homes',outside(changed_intervals)[:3],float(abs(x[OUT-1]-y[OUT-1]).max())])
for name in sorted(b.keys()-a.keys()):
    (exposure,viewport),_,attrs = b[name]
    if attrs[0] == 'EMPTY':
        continue
    new_drawings.append(name)
    if outside(exposure) or outside(viewport):
        issues.append([name,'new drawing outside homes',exposure,viewport])
assert [sha(p),sha(q)] == digests
# Independently compare native RGB frame receipts from the two edge windows.
# Check the exact bitstreams for every retained window outside the new render.
have_windows = (p.parent/'qa/assembly.json').exists() and all((f.parent/'windows').is_dir() for f in [p,q])
ledger = json.loads((p.parent/'qa/assembly.json').read_text()) if have_windows else dict(windows=[])
retained = 0
edges = {}
for group in ledger['windows']:
    lo,hi = group['first'],group['last']
    if not (hi<START or lo>END or lo<=START<=hi or lo<=END<=hi):
        continue
    before,after = [d.parent/'windows'/str(lo) for d in (p,q)]
    if hi<START or lo>END:
        assert sha(before.with_suffix('.mp4')) == sha(after.with_suffix('.mp4')) == group['sha256']
        assert sha(before.with_suffix('.json')) == sha(after.with_suffix('.json')) == group['receipt_sha256']
        retained += hi-lo+1
    else:
        x,y = [json.loads(d.with_suffix('.json').read_text()) for d in (before,after)]
        assert [r['frame'] for r in x] == [r['frame'] for r in y] == list(range(lo,hi+1))
        delta = [r['frame'] for r,t in zip(x,y) if r['rgb']!=t['rgb']]
        edges[lo] = dict(last=hi,first_changed=min(delta),last_changed=max(delta),different=len(delta))
        if min(delta)<START or max(delta)>END:
            issues.append([lo,'native RGB changed outside homes'])
        retained += sum(f<START or f>END for f in range(lo,hi+1))
if have_windows:
    assert retained == len(OUT)
report = dict(scenes_sha256=digests, inherited_home_range=[START,END], inherited_objects=len(a),
              new_drawings_checked=len(new_drawings), outer_frames_checked_for_controls=len(OUT), outer_frames_checked_in_cache=retained,
              evidence='Native visibility curves, inherited object and data action signatures, camera and wood step samples. No re-render. Where available, cached bitstreams and RGB receipts outside the range are also checked.',
              render_boundary_receipts=edges, camera_and_wood_control_changes=sampled,
              prior_exposure_changes=retired, other_changed_controls=changed, issues=issues)
print('Exposure changes',len(retired),'other controls',len(changed),'new drawings',len(new_drawings),
      'outside frames',retained,'issues',len(issues),issues[:10],flush=True)
dest = q.parent/'qa/scope.json'
dest.parent.mkdir(exist_ok=True)
dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
assert not issues, issues[:3]
