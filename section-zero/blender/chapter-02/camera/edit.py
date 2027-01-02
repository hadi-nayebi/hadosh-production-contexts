"""Capture supported Blender edits back into the shared shot definition.

An edit identifies an existing control, channel and knot in chapter time.
Regeneration refuses stale or untyped edits. The frame range comes from all
segments that actually changed, including Blender's automatic tangent solves.
"""
import math
import bpy


def _find(cam, channel):
    base,index=channel.rsplit('.',1)
    target=cam
    if base in ('lens','shift_x','shift_y'):
        target=cam.data
    elif base.startswith('aim.'):
        target=cam.constraints['Map bearing'].target
        base=base[4:]
    elif base=='tracking':
        base=cam.constraints['Map bearing'].path_from_id('influence')
    return target.animation_data.action.fcurves.find(base,index=int(index))


def _allowed(name):
    return name.rsplit('.',1)[0] in ('lens','shift_x','shift_y','location','aim.location')


def _segment(points,i):
    a,b=points[i],points[i+1]
    return (*a.co,*a.handle_right,*b.handle_left,*b.co,a.interpolation)


def _segments(fc):
    keys=fc.keyframe_points
    return [_segment(keys,i) for i in range(len(keys)-1)]


def _delta_bounds(old,new):
    indices=[i for i,(before,after) in enumerate(zip(old,new)) if before!=after]
    if not indices:
        return None
    lo,hi=min(indices),max(indices)
    # Neighboring frame floor/ceiling retained for guard comparisons.
    return [math.floor(old[lo][0]),math.ceil(old[hi][6])]


def _validate(fc, edits):
    pts = fc.keyframe_points
    by_time = {k.co.x:k for k in pts}
    for change in edits:
        frame = change['frame']
        key = by_time.pop(frame, None)
        if key is None or key.co.y != change['before']:
            raise ValueError(f"Camera knot changed underneath edit at {frame}")
        if frame in (pts[0].co.x, pts[-1].co.x):
            raise ValueError('Edit the opening or ending hold in the rail source.')
        if not math.isfinite(change['after']):
            raise ValueError('Non-finite camera edit')
        if fc.data_path == 'lens' and not 1 <= change['after'] <= 5000:
            raise ValueError('Lens is outside Blender limits.')
        allowed = {'channel','before','after','frame'}
        for side in ('left','right'):
            if side not in change:
                continue
            allowed.add(side)
            handle = getattr(key,'handle_'+side)
            old, new = change[side]
            if (getattr(key,'handle_'+side+'_type') != 'FREE'
                    or key.interpolation != 'BEZIER'
                    or old != handle.y or not math.isfinite(new)):
                raise ValueError(f'Unsupported or stale {side} tangent at {frame}')
        if set(change) != allowed:
            raise ValueError(f'Unsupported edit fields at {frame}')


def _apply(fc, edits):
    by_time = {k.co.x:k for k in fc.keyframe_points}
    for change in edits:
        key = by_time[change['frame']]
        dy = change['after'] - key.co.y
        before, after = key.handle_left.y, key.handle_right.y
        key.co.y = change['after']
        if key.handle_left_type == 'FREE':
            key.handle_left.y = change.get('left',[None,before+dy])[1]
        if key.handle_right_type == 'FREE':
            key.handle_right.y = change.get('right',[None,after+dy])[1]
    fc.update()


def apply(cam,edits):
    """Apply captured controls. Return conservative channel support intervals."""
    groups={}
    for edit in edits:
        name=edit['channel']
        if not _allowed(name):
            raise ValueError('Unsupported camera channel '+name)
        groups.setdefault(name,[]).append(edit)
    plans=[]
    for name,changes in groups.items():
        fc=_find(cam,name)
        if fc is None:
            raise ValueError('Unknown channel '+name)
        _validate(fc,changes)
        plans.append((name,fc,changes))
    spans={}
    for name,fc,changes in plans:
        old=_segments(fc)
        _apply(fc,changes)
        spans[name]=_delta_bounds(old,_segments(fc))
    return spans


def capture(cam,source=None,*,houseboat_tip=None):
    """Read typed location and optical value changes without saving anything."""
    from . import SOURCE,compile_rail,_curve
    from pathlib import Path
    import json
    spec=json.loads(Path(source or SOURCE).read_text())
    if cam.parent or len(cam.constraints)!=1 or cam.data.dof.use_dof or cam.data.type!='PERSP':
        raise ValueError('Unsupported camera topology change')
    tr=cam.constraints.get('Map bearing')
    if tr is None or tr.type!='TRACK_TO' or tr.track_axis!='TRACK_NEGATIVE_Z' or tr.up_axis!='UP_Y':
        raise ValueError('Unsupported target change')
    if (tr.mute or tr.use_target_z or tr.owner_space!='WORLD' or tr.target_space!='WORLD'
            or not tr.target or tr.target.parent or tr.target.constraints):
        raise ValueError('Unsupported optical constraint')
    for ob in (cam,tr.target):
        if (any(ob.delta_location) or any(ob.delta_rotation_euler)
                or tuple(ob.delta_rotation_quaternion)!=(1,0,0,0) or tuple(ob.delta_scale)!=(1,1,1)):
            raise ValueError('Unsupported delta transform')
    if any(abs(v-w)>1e-7 for v,w in zip(spec['clip'],[cam.data.clip_start,cam.data.clip_end])):
        raise ValueError('Edit clipping in the optical source')
    if cam.data.sensor_fit!='HORIZONTAL' or cam.data.sensor_width!=spec['sensor']:
        raise ValueError('Edit the sensor in the optical source')
    if tuple(cam.scale)!=(1.,1.,1.) or cam.rotation_mode!='QUATERNION':
        raise ValueError('Camera scale and orientation mode are fixed')
    generated=compile_rail(spec,houseboat_tip)
    count=0
    for owner in (cam,cam.data,tr.target):
        if not owner.animation_data or not owner.animation_data.action:
            raise ValueError('Missing camera channels')
        if owner.animation_data.drivers or owner.animation_data.nla_tracks:
            raise ValueError('Unregistered camera drivers or NLA')
        count+=len(owner.animation_data.action.fcurves)
    if count!=len(generated):
        raise ValueError('Added or missing camera curve')
    result=[]
    shadow=bpy.data.actions.new('Optical edit audit')
    try:
        for name,rows in generated.items():
            fc=_find(cam,name)
            expected=_curve(shadow,name,0,rows)
            if not fc or fc.modifiers or fc.mute or len(fc.keyframe_points)!=len(rows):
                raise ValueError('Unsupported channel edit '+name)
            changes=[]
            for a,b in zip(expected.keyframe_points,fc.keyframe_points):
                if a.co.x!=b.co.x or a.interpolation!=b.interpolation:
                    raise ValueError('Edit the rail source to retime '+name)
                edit = dict(channel=name, frame=a.co.x, before=a.co.y, after=b.co.y)
                for side in ('left','right'):
                    typ = 'handle_'+side+'_type'
                    if getattr(a,typ) != getattr(b,typ):
                        raise ValueError('Unsupported tangent type '+name)
                    if getattr(a,typ)=='FREE':
                        x = getattr(a,'handle_'+side)
                        y = getattr(b,'handle_'+side)
                        if x.x != y.x:
                            raise ValueError('Horizontal retiming belongs in the rail source')
                        if x.y != y.y or a.co.y != b.co.y:
                            if a.interpolation == 'BEZIER':
                                edit[side] = [x.y,y.y]
                if a.co.y!=b.co.y or 'left' in edit or 'right' in edit:
                    if not _allowed(name):
                        raise ValueError('Unsupported camera edit '+name)
                    changes.append(edit)
            if changes:
                _validate(expected,changes)
                _apply(expected,changes)
            if _segments(expected)!=_segments(fc):
                raise ValueError('Unsupported tangent change '+name)
            result.extend(changes)
    finally:
        bpy.data.actions.remove(shadow)
    return result
