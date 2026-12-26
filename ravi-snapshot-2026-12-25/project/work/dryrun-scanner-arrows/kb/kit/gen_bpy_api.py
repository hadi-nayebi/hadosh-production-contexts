"""KIT-DRYRUN-SCANNER-ARROWS: write kit/bpy_api_4_3.json, the slice of Blender's own RNA that
dryrun_build.resolution_call_sites classifies against (registries + their RNA functions, owners of
ID-collection attributes, obdata types with material slots). Generated from the real API, never typed.
Run: blender -b --factory-startup --python kit/gen_bpy_api.py -- <out.json>   (Blender session: blender.lock)"""
import json
import sys

ID_ATTRS = ('objects', 'materials', 'collections', 'view_layers', 'all_objects', 'children_recursive',
            'children')


def fns(srna):
    return sorted(f.identifier for f in srna.functions) if srna else []


def main(out):
    import bpy
    api = {'blender': bpy.app.version_string, 'generator': 'kit/gen_bpy_api.py', 'blend_data': {},
           'coll_owners': {a: {} for a in ID_ATTRS}, 'obdata_types': []}
    for p in bpy.types.BlendData.bl_rna.properties:
        if p.type == 'COLLECTION':
            api['blend_data'][p.identifier] = {'type': p.fixed_type.identifier, 'functions': fns(p.srna)}
    for name in dir(bpy.types):
        rna = getattr(getattr(bpy.types, name), 'bl_rna', None)
        if rna is None or not hasattr(rna, 'properties') or rna.identifier == 'BlendData':
            continue
        for p in rna.properties:
            if p.type == 'COLLECTION' and p.identifier in ID_ATTRS:
                api['coll_owners'][p.identifier][rna.identifier] = {'element': p.fixed_type.identifier,
                                                                    'functions': fns(p.srna)}
                if p.identifier == 'materials' and p.fixed_type.identifier == 'Material' \
                        and rna.identifier not in api['obdata_types'] \
                        and getattr(rna.base, 'identifier', None) == 'ID' or (
                            p.identifier == 'materials' and getattr(rna.base, 'identifier', '') == 'Curve'):
                    api['obdata_types'].append(rna.identifier)
    # Object.children / children_recursive and Collection.children_recursive are Python properties
    # (bpy_types.py), not RNA: recorded from the live classes so the table still comes from Blender.
    for cls, attr in ((bpy.types.Object, 'children'), (bpy.types.Object, 'children_recursive'),
                      (bpy.types.Collection, 'children_recursive')):
        if isinstance(getattr(cls, attr, None), property):
            api['coll_owners'][attr].setdefault(cls.bl_rna.identifier, {'element': None, 'functions': [],
                                                                        'python_property': True})
    api['obdata_types'] = sorted(set(api['obdata_types']))
    # Object's own properties by RNA type: lets the scanner prove getattr(obj, <literal>) reads a value
    api['object_props'] = {p.identifier: p.type for p in bpy.types.Object.bl_rna.properties}
    for attr in ('children', 'children_recursive', 'users_collection', 'users_scene'):
        if hasattr(bpy.types.Object, attr):
            api['object_props'].setdefault(attr, 'COLLECTION')
    json.dump(api, open(out, 'w'), indent=1, sort_keys=True)
    print('BPY_API', api['blender'], len(api['blend_data']), api['obdata_types'])


if __name__ == '__main__':
    main(sys.argv[-1])
