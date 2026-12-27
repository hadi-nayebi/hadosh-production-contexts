import bpy, re, json
sc=bpy.context.scene; out={'file':bpy.data.filepath}
for tag,pat in (('direction',r'^Direction'),('b016',r'B016'),('b013',r'B013'),('plaque',r'plaque'),('tag',r'\btag\b'),('plate',r'^Clear plate'),('pin',r'Porcelain pin'),('word',r'^Word')):
    out[tag]=[o.name for o in sc.objects if re.search(pat,o.name,re.I)][:60]
out['parents']={o.name:(o.parent.name if o.parent else None) for o in sc.objects if re.search(r'^Direction|B016 \| (shaft|arrowhead)|B013',o.name)}
print('S2'+json.dumps(out))
