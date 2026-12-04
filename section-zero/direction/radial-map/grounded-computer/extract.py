"""Isolate the approved workshop CRT from the original native production model.

Run blender -b /path/to/Workshop-Assets.blend -P extract.py. Outputs live
beside this script. The cabinet and keyboard each touch the local Z=0 table.
"""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent
root = bpy.data.objects.get("Desktop assembly")
if root is None:
    # The editable CRT already has normalized transforms and shared table contact.
    parts = sorted((o for o in bpy.context.scene.objects if o.type=="MESH"), key=lambda o:o.name)
else:
    root = bpy.data.objects["Desktop assembly"]
    parts = sorted(root.children, key=lambda o: o.name)
    original = root.matrix_world.inverted()
    width, center_y = 2.95, .05
    transforms = {}
    for obj in parts:
        keyboard = obj.name.startswith(("Keyboard", "Sculpted keycap", "Spacebar"))
        bottom = .033 if keyboard else .045
        normalize = Matrix.Scale(1 / width, 4) @ Matrix.Translation((0, -center_y, -bottom))
        transforms[obj.name] = normalize @ original @ obj.matrix_world
    for obj in parts:
        obj.parent = None
        obj.matrix_world = transforms[obj.name]
    for obj in list(bpy.data.objects):
        if obj.name not in transforms:
            bpy.data.objects.remove(obj, do_unlink=True)
    bpy.context.view_layer.update()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    
# Use the pictured appearance under the warm workshop key for preview colors.
# The Blender asset retains the entire original procedural material graphs.
swatches = {"Warm enamel": (222,207,175), "Oiled walnut": (145,100,66),
            "Smoked CRT phosphor": (34,53,49), "Bakelite": (64,61,50),
            "Patinated brass": (174,133,79)}
dep = bpy.context.evaluated_depsgraph_get()
verts, norms, triangles, colors, part, names = [], [], [], [], [], []
for index,obj in enumerate(parts):
    ev = obj.evaluated_get(dep)
    mesh = ev.to_mesh()
    mesh.calc_loop_triangles()
    matrix = ev.matrix_world
    normal_matrix = matrix.to_3x3().inverted().transposed()
    names.append(obj.name)
    # Split corners to preserve the original bevel edge and flat face normals.
    offset = len(verts)
    for i, loop in enumerate(mesh.loops):
        verts.append(tuple(matrix @ mesh.vertices[loop.vertex_index].co))
        norms.append(tuple((normal_matrix @ mesh.corner_normals[i].vector).normalized()))
    for tri in mesh.loop_triangles:
        triangles.append([offset+k for k in tri.loops])
        colors.append(swatches[mesh.materials[tri.material_index].name])
        part.append(index)
    ev.to_mesh_clear()
glass = bpy.data.objects["Convex glass face"]
corners = np.array([tuple(glass.matrix_world @ Vector(pt)) for pt in glass.bound_box])
low, high = corners.min(0), corners.max(0)
# Cautious aperture inside the rounded glass, on the actual front face.
r = .018
aperture = np.array([[low[0]+r, low[1], high[2]-r],
                     [high[0]-r, low[1], high[2]-r],
                     [high[0]-r, low[1], low[2]+r],
                     [low[0]+r, low[1], low[2]+r]])
np.savez_compressed(out/'mesh.npz', vertices=np.asarray(verts,'f4'),
                    triangles=np.asarray(triangles,'i4'), normals=np.asarray(norms,'f4'),
                    colors=np.asarray(colors,'u1'), part=np.asarray(part,'i2'),
                    names=np.asarray(names),glass=aperture)
bpy.context.preferences.filepaths.save_version = 0
if root is not None:
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'crt.blend'), compress=True)
print('EXPORTED',len(parts),len(triangles),np.min(verts,axis=0),np.max(verts,axis=0),aperture.tolist())
