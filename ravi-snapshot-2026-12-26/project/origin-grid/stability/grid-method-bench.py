import bpy, time, resource, os, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.frame_end=3000
t=time.time()
# master grid mesh: 38 lines x 96 segments, quad ribbons, per-vertex 'fade' float attr
verts=[];faces=[];fade=[]
N=19;S=96;w=0.004
for axis in (0,1):
  for k in range(-N,N):
    off=k*0.1
    for i in range(S+1):
      s=-1+2*i/S; f=max(0.0,1-(s*s+ (off/1.9)**2))
      for d in (-w,w):
        p=[0,0,0]; p[axis]=s*1.9; p[1-axis]=off+d; verts.append(p); fade.append(f)
    b=len(verts)-2*(S+1)
    for i in range(S): a=b+2*i; faces.append((a,a+1,a+3,a+2))
me=bpy.data.meshes.new('GridMaster'); me.from_pydata(verts,[],faces)
at=me.attributes.new('fade','FLOAT','POINT'); at.data.foreach_set('value',fade)
mat=bpy.data.materials.new('Grid'); mat.use_nodes=True; nt=mat.node_tree
a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='fade'
a2=nt.nodes.new('ShaderNodeAttribute'); a2.attribute_type='INSTANCER'; a2.attribute_name='grid_alpha'
m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'
nt.links.new(a.outputs['Fac'],m.inputs[0]); nt.links.new(a2.outputs['Fac'],m.inputs[1])
me.materials.append(mat)
# library-style collection + 20 instances with sparse keys
col=bpy.data.collections.new('GridAsset'); o=bpy.data.objects.new('Grid',me); col.objects.link(o)
for g in range(20):
  e=bpy.data.objects.new('Grid inst %d'%g,None); e.instance_type='COLLECTION'; e.instance_collection=col
  sc.collection.objects.link(e); e.location=(g*3,0,0); e['grid_alpha']=0.0
  for fr,v in ((100*g+1,0),(100*g+30,1),(100*g+300,1),(100*g+330,0)):
    e['grid_alpha']=float(v); e.keyframe_insert('["grid_alpha"]',frame=fr)
  for fr,s in ((100*g+1,0.03),(100*g+30,1.0)):
    e.scale=(s,s,s); e.keyframe_insert('scale',frame=fr)
build=time.time()-t
t=time.time()
for f in range(1,3001,10): sc.frame_set(f)
step=(time.time()-t)/300
bpy.ops.wm.save_as_mainfile(filepath='/tmp/grid-method-bench.blend')
print('RESULT verts',len(verts),'objects',len(bpy.data.objects),'build_s %.2f'%build,'frame_set_ms %.2f'%(step*1000),
  'maxrss_MB %.0f'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),'file_MB %.2f'%(os.path.getsize('/tmp/grid-method-bench.blend')/1e6))
