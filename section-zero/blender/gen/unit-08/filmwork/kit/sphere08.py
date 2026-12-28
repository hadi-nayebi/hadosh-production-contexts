from view08 import *
import bmesh
import cartography08
gg='05 • Surface atlas'
def surface():
 # One persistent sphere. The light on it changes, its radius never does.
 b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=384,v_segments=192,radius=1.)
 m=bpy.data.meshes.new('ATLAS • 1R constant shell');b.to_mesh(m);b.free()
 for p in m.polygons:p.use_smooth=True
 m.materials.append(emission('Beneath the printing • petrol',(.004,.017,.027,1),True,True))
 body=obj('ATLAS • Registered surface',m,gg,root)
 props(root,'Surface',[(0,0),(27.35,0),(30.3,1),(32.1,1),(34.2,.092),(38,.115),(40.6,1),(68.85,1),(70.25,.77),(71.58,0)])
 join_alpha(body,'Surface');vis(body,[(27.35,73)])
 chart=obj('ATLAS • Contour register',None,gg,patch)
 stats=cartography08.build(chart,spec['sites'],frame,font)
 printed_tips(chart)
 for o in chart.children:
  vis(o,[(40.95,69.86)])
 print('CARTOGRAPHY',stats,flush=True)
 # One control for ink density independent of editorial exposure.
 props(root,'Ink density',[(0,1)])
 for m in bpy.data.materials:
  if not m.name.startswith('Map ink |'):continue
  for n in m.node_tree.nodes:
   if n.type=='EMISSION':
    link=m.node_tree.links.new;sr=n.inputs['Strength']
    if sr.is_linked:
     old=sr.links[0].from_socket;q=m.node_tree.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';link(old,q.inputs[0]);link(q.outputs[0],sr);drv(q.inputs[1],'default_value',root,'Ink density')
    else:drv(sr,'default_value',root,'Ink density')
def tipdirs():
 rng=random.Random(spec['seed']);n=spec['points'];palette=spec['palette'];phi=pi*(3-sqrt(5))
 for i in range(n):
  u=phi*i+rng.uniform(-.009,.009);v=math.asin(1-2*(i+.5)/n)
  d=sphere(u,v)
  c=round(3*sin(4*d.x+2*d.y)+1.5*sin(5*d.z-2*d.y)+sin(7*d.y)+.14*rng.gauss(0,1))%len(palette)
  yield d,c, rng.random()
def stars():
 # Seeded point mesh with per-vertex radius and light. Point locations include
 # all fine concept tips as well as the returning primary thirteen.
 vs=[];fs=[];cs=[]
 for i,(d,c,q) in enumerate(tipdirs()):
  p=len(vs);r=(.0036+q**3*.0108)
  rv=r if i%20==0 else r*.74
  vs.extend([d+e*rv for e in (X,Y,-X,-Y,Z,-Z)])
  for j in range(4):fs.extend([(p+j,p+(j+1)%4,p+4),(p+(j+1)%4,p+j,p+5)])
  cs.extend([boost(spec['palette'][c],.52+q*1.65)]*6)
 m=mesh('Point field • stable surface IDs',vs,fs);attr=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 attr.data.foreach_set('color',[e for x in cs for e in x])
 mt=emission('Opal • Point clusters','#ffffff')
 tr=mt.node_tree;em=next(n for n in tr.nodes if n.type=='EMISSION')
 node=tr.nodes.new('ShaderNodeAttribute');node.attribute_name='Tint';tr.links.new(node.outputs[0],em.inputs[0])
 props(root,'Point field',[(24.65,0),(film(28.57),.29),(film(30.38),.74),(32,1),(34.62,.087),(37,.092),(40,.74),(41,.66),(42.9,.185),(44.,spec["printed_tips"]["gain"]),(68.,spec["printed_tips"]["gain"]),(69.51,.81),(70.36,.78),(70.94,.40),(72.45,0)])
 drv(em.inputs[1],'default_value',root,'Point field')
 m.materials.append(mt);o=obj('ATLAS • Surface dots',m,'03 • Points',root)
 vis(o,[(24.70,72.94)])
 # Scale each octahedron down to its own original centre at the map transition.
 o.shape_key_add(name='Points');sk=o.shape_key_add(name='Only the map')
 sk.data.foreach_set('co',[v for d,c,q in tipdirs() for j in range(6) for v in d])
 keys(sk,'value',[(24.7,.99),(29.4,0.),(39,.05),(42.8,.86),(44.,1.),(68.,1.),(69.48,0.),(70.60,0.),(72.38,1.)])
def printed_tips(chart):
 # Keep the existing six vertices per tip, the original palette and the
 # registered bearing. The map target adds offsets to the collapsed mesh.
 o=bpy.data.objects['ATLAS • Surface dots']
 cfg=spec['printed_tips']
 closed=o.data.shape_keys.key_blocks['Only the map']
 sheet=o.shape_key_add(name='Flight • printed tips',from_mix=False)
 sheet.relative_key=closed
 # Leave the curved type readable throughout each lift, including the
 # moment its label changes from printed type to a floating word.
 safe=[]
 for label in chart.children:
  if not label.name.startswith('Print | '):continue
  x,y=label['u'],label['v']
  ray=sphere(x,y)
  east=V((cos(x),0.,-sin(x)))
  north=ray.cross(east)
  margin=cfg['label_margin']
  vs=[pt.co-ray for pt in label.data.vertices]
  safe.append((ray,east,north,max(abs(u.dot(east)) for u in vs)+margin,
                max(abs(u.dot(north)) for u in vs)+margin))
 points=[];protected=0
 for d,c,q in tipdirs():
  r=interp(cfg['radius_min'],cfg['radius_max'],q)
  if any(d.dot(ray)>.995 and abs(d.dot(ex))<a and abs(d.dot(ey))<b
         for ray,ex,ey,a,b in safe):
   points.extend(tuple(d)*6);protected+=1;continue
  # Keep color dots flush with the print. The normal component is
  # compressed so that the grazing view never reads as terrain.
  for axis in (X,Y,-X,-Y,Z,-Z):
   v=d*cfg['ink_radius']+(axis-.28*d*axis.dot(d))*r
   points.extend(v)
 sheet.data.foreach_set('co',points)
 props(root,'Printed tips',[(41.,0.),(42.80,.73),(44.,1.),(68.,1.),(69.39,0.)])
 drv(sheet,'value',root,'Printed tips')
 o['type_clearances']=protected
 o['printed_bearings']=spec['points']-protected
 print('PRINTED TIPS',spec['points']-protected,'CLEARANCES',protected,frame(41.),frame(69.39),flush=True)
def shell():
 G='02 • Additional directions'
 # Separated groups keep the moving wave editable as a unit without
 # hundreds of keyed object transforms. Fixed cone apices define the shell.
 dirs=list(tipdirs())[::spec['points']//spec['directions']]
 rng=random.Random(spec['seed']+2)
 rng.shuffle(dirs)
 for i in range(12):
  ls=dirs[i::12];t=1.11+i*.355
  for heads in (False,True):
   verts=[];faces=[];pals=[];hidden=[]
   for d,c,q in ls:
    p=len(verts);right=d.orthogonal().normalized();up=d.cross(right)
    h=.031+.013*q;w=.008+.004*q
    for k in range(2):
     r= (w if k==0 else .00001) if heads else .00185+q*.00086
     ctr= (1-h if not k else 1.) if heads else (0 if not k else 1-h*.87)
     for j in range(8):
      a=j*pi*.25;v=right*cos(a)+up*sin(a)
      verts.append(ctr*d+v*r);hidden.append(d if heads else ctr*d)
    for j in range(8):
     p0=p+j;pn=p+(j+1)%8
     faces.append([p0,pn,pn+8,p0+8]);pals.append(c)
    if heads:faces.append([p+j for j in range(7,-1,-1)]);pals.append(c)
   name=('Crowns' if heads else 'Rays')+' • wave '+str(i+1).zfill(2)
   m=mesh(name,verts,faces)
   for c in spec['palette']:m.materials.append(crowns[c] if heads else stems[c])
   m.polygons.foreach_set('material_index',pals)
   o=obj(name,m,G,root);o['wave']=i+1
   size(o,[(t,.0001),(t+1.05,1)])
   vis(o,[(t,29.83 if heads else 17.01)])
   o.shape_key_add(name='Round profile');sk=o.shape_key_add(name='Retract to tip' if heads else 'Hairline')
   sk.data.foreach_set('co',[s for v in hidden for s in v])
   if heads:drv(sk,'value',root,'Resolve points')
   else:drv(sk,'value',root,'Retract shafts')
def density():
 global crowns,stems
 props(root,'Resolve points',[(0,0),(26.96,0),(29.8,1)])
 props(root,'Retract shafts',[(0,0),(7.83,0),(9.74,.60),(13.41,.64),(16.95,1)])
 props(root,'Shell light',[(0,.62),(6,.68),(9.37,1),(10.55,.81),(15.46,.56),(25.54,.65),(27.94,.89)])
 crowns={c:emission('Head • '+c,boost(c,1.95)) for c in spec['palette']};stems={c:emission('Ray • '+c,boost(c,.50)) for c in spec['palette']}
 props(root,'Number line contrast',[(film(20.33),1),(film(22.42),.096),(film(26.23),.096),(film(27.80),.55),(film(29.35),.69),(film(31.40),1)])
 for m in crowns.values():
  em=next(n for n in m.node_tree.nodes if n.type=='EMISSION');drv(em.inputs[1],'default_value',root,'Shell light',expr='u*focus')
  driver=next(fc.driver for fc in m.node_tree.animation_data.drivers if fc.data_path.endswith('default_value'))
  var=driver.variables.new();var.name='focus';var.targets[0].id=root;var.targets[0].data_path='["Number line contrast"]'
 shell();stars()

