"""U4-DUMP read-only probe: compositor Mix Fac + view-layer exclusions. Never saves."""
import bpy, json
sc = bpy.context.scene
out = {"view_layers": {}, "nodes": []}
for vl in sc.view_layers:
    def walk(lc, path=""):
        rows = [(path + lc.name, lc.exclude, lc.collection.hide_render)]
        for c in lc.children:
            rows += walk(c, path + lc.name + "/")
        return rows
    out["view_layers"][vl.name] = {"use": vl.use,
        "excluded_or_hidden": [r for r in walk(vl.layer_collection) if r[1] or r[2]]}
nt = sc.node_tree
for n in nt.nodes:
    row = {"name": n.name, "type": n.bl_idname}
    if n.bl_idname == "CompositorNodeRLayers":
        row["layer"] = n.layer
    if n.bl_idname == "CompositorNodeMixRGB":
        row["blend_type"] = n.blend_type
        row["fac_default"] = n.inputs[0].default_value
        row["fac_linked"] = n.inputs[0].is_linked
    row["inputs_linked"] = [i.name for i in n.inputs if i.is_linked]
    out["nodes"].append(row)
out["links"] = [[l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name]
                for l in nt.links]
ad = nt.animation_data
out["tree_anim"] = None if ad is None else {
    "action": ad.action.name if ad.action else None,
    "fcurves": [[fc.data_path, fc.array_index] for fc in (ad.action.fcurves if ad.action else [])],
    "drivers": [[fc.data_path, fc.array_index] for fc in ad.drivers],
    "nla_tracks": len(ad.nla_tracks)}
print("PROBE " + json.dumps(out))
