import bpy,sys,re
pat=re.compile(sys.argv[sys.argv.index('--')+1],re.I)
from collections import Counter
c=Counter()
for o in bpy.data.objects:
    if pat.search(o.name):
        base=re.sub(r'[ .]?\d+$','',o.name); c[(base,o.type,len(o.data.vertices) if o.type=='MESH' else (o.data.bevel_depth if o.type=='CURVE' else 0))]+=1
for k,v in sorted(c.items()): print('N',k,v)
