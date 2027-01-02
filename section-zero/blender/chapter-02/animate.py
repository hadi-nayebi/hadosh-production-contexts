"""Chapter-time controls. All curves are native and can be scrubbed in either direction."""
import bpy
import numpy as np

def channel(owner, path, axis, rows):
    if not len(rows):
        return
    ad = owner.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(owner.name + ' • timing')
    f = ad.action.fcurves.new(path, index=axis)
    pts = f.keyframe_points
    pts.add(len(rows))
    points = np.asarray([r[:2] for r in rows], dtype=np.float32)
    pts.foreach_set('co', points.ravel())
    # Blender enumerates CONSTANT, LINEAR and BEZIER in this order.
    interpolation = np.array([2 if len(r)==6 else 0 if len(r)==3 else 1 for r in rows],dtype=np.int32)
    pts.foreach_set('interpolation', interpolation)
    if np.any(interpolation==2):
        for j in np.flatnonzero(interpolation==2):
            p, r = pts[int(j)], rows[j]
            p.handle_left_type = p.handle_right_type = 'FREE'
            p.handle_left, p.handle_right = r[2:4], r[4:]
    f.update()
    f.update_autoflags(owner)
    return f

def visible(obj, spans):
    """Coalesce touching exposures. Only the actual changes produce a key."""
    edges = {1:1}
    for a,b in spans:
        edges[a] = 0
        edges[b+1] = 1
    rows=[]
    for t,y in sorted(edges.items()):
        if not rows or rows[-1][1]!=y:
            rows.append([t,y,0])
    for path in ('hide_render','hide_viewport'):
        setattr(obj,path,bool(rows[0][1]))
        if len(rows)>1:
            channel(obj,path,0,rows)

def vector(owner, path, times, values, eps=0.):
    arr = np.asarray(values,dtype=np.float32)
    if arr.ndim==1:
        arr = arr[:,None]
    for j,vals in enumerate(arr.T):
        if np.all(vals==vals[0]) and '.' not in path and '[' not in path:
            if arr.shape[1]==1:
                setattr(owner,path,float(vals[0]))
            else:
                getattr(owner,path)[j]=float(vals[0])
            continue
        # Keep the first and last keys of every true hold.
        ix = np.flatnonzero(np.r_[True,np.diff(vals)!=0] | np.r_[np.diff(vals)!=0,True])
        channel(owner,path,j,[(times[k],vals[k]) for k in ix])
