import bpy
sc=bpy.context.scene; sc.frame_set(400)
for n in ['Leader | galleon','Tether.A | Leader | galleon','Tether.B | Leader | galleon','B022 | Pin galleon.002','Tag | GALLEON']:
    o=bpy.data.objects.get(n)
    if o is None: print('PROBE',n,'missing'); continue
    print('PROBE',n,'parent',o.parent.name if o.parent else None,'loc',tuple(round(x,4) for x in o.location),
          'scale',tuple(round(x,6) for x in o.scale),'mpi_t',tuple(round(o.matrix_parent_inverse[i][3],4) for i in range(3)),
          'mw_t',tuple(round(o.matrix_world[i][3],4) for i in range(3)),'lib',bool(o.library),'ovr',bool(o.override_library))
