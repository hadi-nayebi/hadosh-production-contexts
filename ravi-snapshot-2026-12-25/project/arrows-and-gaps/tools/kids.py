import bpy,sys
for n in sys.argv[sys.argv.index('--')+1:]:
    o=bpy.data.objects.get(n)
    if not o: print('missing',n); continue
    for c in [o]+list(o.children_recursive):
        d=c.data
        extra=''
        if c.type=='CURVE': extra=f"bevel={d.bevel_depth} res={d.bevel_resolution} dims={d.dimensions} ext={d.extrude} taper={d.taper_object} spl={len(d.splines)}"
        if c.type=='MESH': extra=f"nv={len(d.vertices)} dims={tuple(round(x,3) for x in c.dimensions)}"
        if c.type=='GPENCIL' or c.type=='GREASEPENCIL': extra='GP'
        print(c.name,c.type,extra, 'mods=',[m.type for m in c.modifiers], 'anim=',bool(c.animation_data and c.animation_data.action))
