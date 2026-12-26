import bpy, re, json
for o in bpy.context.scene.objects:
    if re.search(r'B037|Principal measure',o.name):
        p=o.parent.name if o.parent else None
        print('OBJ',o.name,'parent',p,'lesson',o.get('lesson'),'color',list(o.color))
