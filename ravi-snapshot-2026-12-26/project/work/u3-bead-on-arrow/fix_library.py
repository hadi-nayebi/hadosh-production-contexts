"""U3-BEAD-ON-ARROW library correction session.

Opens unit3-build/assets/u3_props.blend, normalises the shimmer bead's
matrix_parent_inverse basis (pop scale 1e-5 absorbed at extraction ->
same -61deg rotation at norm 1, translation unchanged), asserts nothing
else about the bead changes, saves. Refuses if the bead mpi is not the
measured pop-scale outlier (already fixed / unexpected shape).
Run under render-slot/blender.lock:
  blender -b unit3-build/assets/u3_props.blend --factory-startup -t 1 \
      --python-exit-code 1 -P work/u3-bead-on-arrow/fix_library.py
"""
import bpy
from mathutils import Matrix

NAME = 'Shimmer bead | speedboat | rim'
ob = bpy.data.objects.get(NAME)
assert ob is not None, NAME + ' missing from library'
assert ob.library is None, NAME + ' is linked, not local'
mpi = ob.matrix_parent_inverse.copy()
norms = [mpi.to_3x3().col[i].length for i in range(3)]
print('BEADLIB before parent', ob.parent.name if ob.parent else None,
      'mpi norms', norms, 'mpi translation', list(mpi.translation),
      'loc', list(ob.location), 'scale', list(ob.scale))
assert max(norms) < 1e-3 and max(norms) / min(norms) < 1.01, \
    ('bead mpi basis is not the uniform pop-scale outlier; refusing', norms)
rot = Matrix.Identity(3)
for i in range(3):
    rot.col[i] = mpi.to_3x3().col[i] / norms[i]
assert abs(rot.determinant() - 1.0) < 1e-4, ('bead mpi basis not a rotation', rot.determinant())
new = Matrix.LocRotScale(mpi.translation, rot.to_quaternion(), (1, 1, 1))
ob.matrix_parent_inverse = new
bpy.context.view_layer.update()
got = ob.matrix_parent_inverse
gn = [got.to_3x3().col[i].length for i in range(3)]
print('BEADLIB after mpi norms', gn, 'translation', list(got.translation))
assert max(abs(n - 1.0) for n in gn) < 1e-6, gn
assert (got.translation - mpi.translation).length < 1e-9
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
print('BEADLIB SAVED', bpy.data.filepath)
