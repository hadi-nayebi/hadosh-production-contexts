import bpy,json
tx=[(t.name,t.use_module,len(t.as_string())) for t in bpy.data.texts]
drv=0; pyexpr=set()
for idb in list(bpy.data.objects)+list(bpy.data.materials)+list(bpy.data.node_groups)+list(bpy.data.shape_keys)+list(bpy.data.cameras)+list(bpy.data.scenes)+list(bpy.data.worlds):
  ad=getattr(idb,'animation_data',None)
  trees=[ad]
  nt=getattr(idb,'node_tree',None)
  if nt is not None: trees.append(nt.animation_data)
  for a in trees:
    if not a: continue
    for d in a.drivers:
      drv+=1
      if d.driver.type=='SCRIPTED':
        e=d.driver.expression
        import re
        if re.search(r'[A-Za-z_]\w*\s*\(',e) and not re.fullmatch(r'[\w\s\.\+\-\*/\(\),]*',e) is None: pyexpr.add(e[:80])
h=[f.__name__ for f in bpy.app.handlers.frame_change_pre]+[f.__name__ for f in bpy.app.handlers.frame_change_post]
print('X2'+json.dumps(dict(texts=tx,drivers=drv,func_exprs=sorted(pyexpr)[:20],handlers=h,engine=bpy.context.scene.render.engine)))
