import bpy, sys, json, re, collections
s=bpy.context.scene
print('SCENE',s.name,s.frame_start,s.frame_end,s.camera.name if s.camera else None, s.render.resolution_x, s.render.resolution_y)
names=[o.name for o in s.objects]
print('NOBJ',len(names))
pre=collections.Counter(re.split(r' \| | \d|\s[+−-]',n)[0] for n in names)
for k,v in sorted(pre.items(), key=lambda x:-x[1])[:120]: print('PRE',v,k)
pat=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'xx'
for n in names:
    if re.search(pat,n): print('M',n)
