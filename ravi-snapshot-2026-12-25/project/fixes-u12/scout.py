import bpy, re, json, collections
sc=bpy.context.scene
names=[o.name for o in sc.objects]
pat=lambda p:[n for n in names if re.search(p,n,re.I)]
print('SCOUT'+json.dumps(dict(file=bpy.data.filepath,n=len(names),range=[sc.frame_start,sc.frame_end],
  grid=pat(r'grid'), shaft=pat(r'shaft'), head=pat(r'\bhead\b|arrowhead'), arrow=pat(r'arrow'),
  rim=pat(r'\brim\b'), pin=pat(r'\bpin\b'), card=pat(r'\bcard\b'), label=pat(r'\blabel\b'),
  types=dict(collections.Counter(o.type for o in sc.objects)),
  cam_parented=[o.name for o in sc.objects if o.parent and o.parent==sc.camera],
  cam_constraint=[o.name for o in sc.objects for c in o.constraints if getattr(c,'target',None)==sc.camera])))
