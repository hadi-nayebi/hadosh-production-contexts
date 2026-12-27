import bpy, json
nt = bpy.context.scene.node_tree
mix = nt.nodes["Mix"]
rows = []
for i, s in enumerate(mix.inputs):
    rows.append({"index": i, "name": s.name, "linked_from": [l.from_node.name for l in s.links]})
print("PROBE " + json.dumps(rows))
