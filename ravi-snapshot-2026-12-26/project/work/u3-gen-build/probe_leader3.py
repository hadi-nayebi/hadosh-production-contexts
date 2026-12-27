import bpy
sc=bpy.context.scene; sc.frame_set(400); dg=bpy.context.evaluated_depsgraph_get()
for n in ['B022 | Pin galleon.002','Tether.A | Leader | galleon','Tag | GALLEON','Tether.B | Leader | galleon']:
    o=bpy.data.objects[n]
    print('PROBE',n)
    print(' mpi',[[round(o.matrix_parent_inverse[r][c],4) for c in range(4)] for r in range(4)])
    print(' basis',[[round(o.matrix_basis[r][c],4) for c in range(4)] for r in range(4)])
    print(' mw',[[round(o.evaluated_get(dg).matrix_world[r][c],4) for c in range(4)] for r in range(4)])
