import bpy,sys,json
out=sys.argv[sys.argv.index('--')+1]
d={o.name:o.data.body for o in bpy.data.objects if o.type=='FONT'}
d.update({'__curves_text__'+c.name:c.body for c in bpy.data.curves if hasattr(c,'body')})
imgs={i.name:(i.filepath, i.size[:]) for i in bpy.data.images}
json.dump({'texts':d,'images':imgs},open(out,'w'),indent=0)
