import bpy, hashlib
for im in bpy.data.images:
    pf = im.packed_file
    print('IMG', im.name, im.filepath, 'packed' if pf else 'notpacked', hashlib.sha256(pf.data).hexdigest() if pf else '-', tuple(im.size))
for m in bpy.data.materials:
    if 'print_size' in m or (m.use_nodes and m.node_tree.nodes.get('Exposure')):
        n=m.node_tree.nodes.get('Exposure'); print('PRINTMAT', m.name, n.image.name if n and n.image else None)
