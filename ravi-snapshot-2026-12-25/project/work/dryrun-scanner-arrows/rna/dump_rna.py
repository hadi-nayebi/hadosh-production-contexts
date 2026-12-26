import bpy, json, sys
def fns(srna):
    return sorted(f.identifier for f in srna.functions) if srna else []
out = {'blender': bpy.app.version_string, 'blend_data': {}, 'structs': {}}
for p in bpy.types.BlendData.bl_rna.properties:
    if p.type == 'COLLECTION':
        out['blend_data'][p.identifier] = {'fixed_type': p.fixed_type.identifier, 'srna': p.srna.identifier if p.srna else None, 'functions': fns(p.srna)}
# every struct: its collection properties -> (element type, srna functions), and pointer props
for name in dir(bpy.types):
    t = getattr(bpy.types, name)
    rna = getattr(t, 'bl_rna', None)
    if rna is None or not hasattr(rna, 'properties'): continue
    props = {}
    for p in rna.properties:
        if p.type == 'COLLECTION':
            props[p.identifier] = {'kind': 'collection', 'element': p.fixed_type.identifier, 'srna': p.srna.identifier if p.srna else None, 'functions': fns(p.srna)}
        elif p.type == 'POINTER':
            props[p.identifier] = {'kind': 'pointer', 'type': p.fixed_type.identifier}
    out['structs'][rna.identifier] = {'base': rna.base.identifier if rna.base else None, 'props': props, 'functions': fns(rna)}
json.dump(out, open(sys.argv[-1], 'w'), indent=0, sort_keys=True)
print('RNA', out['blender'], len(out['blend_data']), len(out['structs']))
