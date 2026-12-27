"""Shared helpers for the RD redo jobs (U34-APPLY2). Method: live relationships, not baked keys.
Stretch To: https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html
Copy Location: https://docs.blender.org/manual/en/4.3/animation/constraints/transform/copy_location.html
Parenting / parent inverse: https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html"""
import bpy, math
from mathutils import Vector, Matrix

def sc(): return bpy.context.scene
def setf(f):
    sc().frame_set(int(f)); bpy.context.view_layer.update()

def long_axis(o):
    """mesh-local long axis index chosen by WORLD extent (worker_build lesson J1-checks)"""
    bb=[Vector(c) for c in o.bound_box]
    ext=[(max(v[i] for v in bb)-min(v[i] for v in bb))*o.matrix_world.col[i].to_3d().length for i in range(3)]
    i=ext.index(max(ext)); lo=min(v[i] for v in bb); hi=max(v[i] for v in bb)
    return i,lo,hi

def ends(o, ax=None):
    i,lo,hi=ax or long_axis(o)
    a=Vector((0,0,0)); b=Vector((0,0,0)); a[i]=lo; b[i]=hi
    return o.matrix_world@a, o.matrix_world@b

def new_empty(name, parent=None, world=None, size=0.01):
    e=bpy.data.objects.get(name)
    assert e is None, 'exists: '+name
    e=bpy.data.objects.new(name,None); e.empty_display_size=size; e.empty_display_type='SPHERE'
    (parent.users_collection[0] if parent else sc().collection).objects.link(e)
    if parent:
        e.parent=parent; e.matrix_parent_inverse=Matrix.Identity(4)
        if world is not None: e.location=parent.matrix_world.inverted()@world
    elif world is not None: e.location=world
    e.hide_render=True
    return e

def strip_fcurves(o, paths=('location','rotation_euler','rotation_quaternion','scale')):
    ad=o.animation_data; n=0
    if ad and ad.action:
        for c in list(ad.action.fcurves):
            if c.data_path in paths: ad.action.fcurves.remove(c); n+=1
    return n

def y_basis(A,B):
    d=(B-A).normalized()
    q=d.to_track_quat('Y','Z')
    return Matrix.Translation(A)@q.to_matrix().to_4x4()

def add_stretch(owner, anchor, target, rest):
    cl=owner.constraints.new('COPY_LOCATION'); cl.name='Live anchor'; cl.target=anchor
    st=owner.constraints.new('STRETCH_TO'); st.name='Live length'; st.target=target
    st.rest_length=rest; st.volume='NO_VOLUME'; st.keep_axis='PLANE_Z'
    return cl,st

def rig_line(line, a_parent, b_parent, ref, name):
    """line keeps its world pose at frame ref; afterwards end A follows a_parent and end B follows b_parent live.
    rig empty R is a child of the line's old parent (inherits its grow/visibility scale)."""
    setf(ref)
    ax=long_axis(line); A,B=ends(line,ax)
    old_parent=line.parent
    mw=line.matrix_world.copy()
    ea=new_empty(name+' anchor', a_parent, A); eb=new_empty(name+' target', b_parent, B)
    R=new_empty(name+' rig', old_parent)
    W=y_basis(A,B)
    R.matrix_world = W           # parent scale at ref must be 1 (asserted by caller)
    bpy.context.view_layer.update()
    add_stretch(R, ea, eb, (B-A).length)
    bpy.context.view_layer.update()
    line.parent=R; line.matrix_parent_inverse=Matrix.Identity(4)
    bpy.context.view_layer.update()
    line.matrix_world=mw
    bpy.context.view_layer.update()
    return R,ea,eb,ax

def rig_line_from(line, A, B, mw, a_parent, b_parent, ref, name, rig_parent=None):
    """as rig_line, but ends A,B and the line's world matrix mw at frame ref are given (taken before its baked
    keys were stripped). Rig empty R is a child of rig_parent (default: line's current parent)."""
    setf(ref)
    rp=rig_parent or line.parent
    ea=new_empty(name+' anchor', a_parent, A); eb=new_empty(name+' target', b_parent, B)
    R=new_empty(name+' rig', rp)
    R.matrix_world=y_basis(A,B)
    bpy.context.view_layer.update()
    add_stretch(R, ea, eb, (B-A).length)
    bpy.context.view_layer.update()
    line.parent=R; line.matrix_parent_inverse=Matrix.Identity(4)
    bpy.context.view_layer.update()
    line.matrix_world=mw
    bpy.context.view_layer.update()
    return R,ea,eb
