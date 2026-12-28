"""Aperture through the original renders. No image sequence or screen recording.
Controls are native animated shader inputs, Blender type, and a measured clock.
"""
from view08 import *
G='04 • Recollection'
def fade(o,a,b,c,d):
 fade_window(o,*map(film,(a,b,c,d)))
def gate(n,x,y,z=2.):
 # One local unit = one pixel in a 35 mm, horizontal-fit frame.
 o=obj(n,None,G,cam);m=z*36/(1280*35)
 o.location=((x-640)*m,(360-y)*m,-z);o.scale=(m,m,m)
 return o
def printed(n,body,par,px,dx,dy,tint):
 q=bpy.data.curves.new(n,'FONT');q.body=body;q.size=px;q.font=font;q.align_x=q.align_y='CENTER';q.resolution_u=6
 q.materials.append(profiles['Origin'].materials[0])
 k=obj(n,q,G,par,(dx,dy,.12));k.color=tint
 return k
def aperture():
 """Read the same speedboat plate in all three memories.

 The R5 speedboat reads [6, 2] on the tray and [6, 2, 4] at the lift.
 Show just its first component at first. Both brackets, the six and
 the grain of the navy enamel are sampled from the real ceramic plate.
 All coordinates below are native 1280 × 720 picture pixels.
 """
 m=bpy.data.materials.new('Memory • speedboat enamel');m.use_nodes=True
 nt=m.node_tree;nt.nodes.clear();nd=nt.nodes.new;ln=nt.links.new
 def op(key,a,b):
  n=nd('ShaderNodeMath');n.operation=key
  for j,v in enumerate([a,b]):
   if hasattr(v,'node'):ln(v,n.inputs[j])
   else:n.inputs[j].default_value=v
  return n.outputs[0]
 def animated(label,start,finish,first,last):
  n=nd('ShaderNodeValue');n.name=n.label=label
  keys(n.outputs[0],'default_value',[(film(start),first),(film(finish),last)])
  return n.outputs[0]
 def add(a,b):return op('ADD',a,b)
 def mul(a,b):return op('MULTIPLY',a,b)
 def absolute(a):return op('ABSOLUTE',a,0)
 def sat(z):return op('MINIMUM',1.,op('MAXIMUM',z,0.))
 def after(a,b):return op('GREATER_THAN',a,b)
 u=nd('ShaderNodeTexCoord').outputs['Generated']
 sep=nd('ShaderNodeSeparateXYZ');ln(u,sep.inputs[0])
 x=mul(add(sep.outputs[0],-.5),600.)
 y=mul(add(sep.outputs[1],-.5),-452.)
 noise=nd('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.6;noise.inputs['Detail'].default_value=3;ln(u,noise.inputs[0])
 # The second slot opens before the second spoken count. The closing
 # bracket travels with the right edge. Restrict the aperture to the
 # plate, retaining the unmodified word tag and background.
 skip=animated('History • covered width',12.69,13.30,58.,0.)
 third=animated('Speed • covered width',14.37,14.83,56.,0.)
 light=animated('Lift • light change',14.07,14.38,0.,1.)
 # Preserve the bracket's screen center as the tray recedes and the
 # raised navy plate passes in front of the dark board.
 def register(cx,cy,zoom,blank,seam,mask):
  dx=mul(x,1/zoom)
  dy=mul(y,1/zoom)
  half=mul(blank,.5)
  # Read from the far side of the covered interval only after the
  # unmasked part of the printed slot passes through the aperture.
  offset=mul(half,add(mul(after(dx,add(seam,mul(half,-1))),2.),-1.))
  # Keep surrounding print in its original place. Feathers at either
  # edge of the plate only touch blank paper or blackboard.
  shade=sat(mul(add(add(120.,mul(-1,half)),mul(absolute(dx),-1)),.030))
  shift=mul(offset,mul(shade,mask))
  uv=nd('ShaderNodeCombineXYZ')
  ln(mul(add(cx,add(dx,shift)),1./1280),uv.inputs[0])
  ln(add(1.,mul(add(cy,dy),-1./720)),uv.inputs[1])
  return uv.outputs[0]
 tray=register(831.,561.,1.85,skip,42.,sat(mul(add(59.,mul(-1.,absolute(y))),.085)))
 lift=register(813.,68.,1.94,third,67.,after(46.,absolute(y)))
 image=None
 for file,uv,a,b in [('Unit03-4051.png',tray,0,0),('Unit04-0001.png',tray,12.56,13.15),('Unit04-0451.png',lift,14.07,14.38)]:
  pic=nd('ShaderNodeTexImage');pic.image=bpy.data.images.load(str(P/'sources'/file));pic.extension='EXTEND';pic.interpolation='Cubic'
  ln(uv,pic.inputs['Vector'])
  p=pic.outputs[0]
  if image is not None:
   dissolve=nd('ShaderNodeMixRGB');ln(image,dissolve.inputs[1])
   if file=='Unit04-0001.png':
    # A single upper label persists across the cut between units.
    held=nd('ShaderNodeMixRGB');ln(mul(sat(mul(add(y,56.),.09)),sat(mul(add(181.,mul(absolute(x),-1)),.032))),held.inputs[0])
    ln(image,held.inputs[1]);ln(p,held.inputs[2]);p=held.outputs[0]
   ln(p,dissolve.inputs[2])
   keys(dissolve.inputs[0],'default_value',[(film(a),0.),(film(b),1.)]);p=dissolve.outputs[0]
  image=p
 # An irregular soft shoulder and a flat central response maintain the
 # full contrast of both brackets even during the final lift.
 v=add(y,add(43.,mul(-106.,light)))
 # Within the three-value memory retain the speedboat directly under
 # the card. Neighboring labels fall beyond this optical vignette.
 horizontal=op('POWER',absolute(mul(x,1./275)),2.25)
 dist=add(horizontal,op('POWER',absolute(mul(v,1./185)),2.))
 narrow=op('POWER',absolute(mul(x,1./205)),8.)
 bounds=add(narrow,op('POWER',absolute(mul(v,1./177)),3.))
 bounds=add(bounds,mul(sat(mul(add(y,-53.),.019)),op('POWER',absolute(mul(x,1./165)),5.)))
 dist=add(mul(dist,add(1.,mul(-1.,light))),mul(bounds,light))
 # Close the field a little in the initial single-value exposure.
 dist=add(dist,mul(op('POWER',absolute(mul(x,1./213)),4.),mul(skip,1./200)))
 dist=add(dist,mul(add(noise.outputs[0],-.5),.113))
 mask=nd('ShaderNodeValToRGB');r=mask.color_ramp;r.interpolation='EASE'
 r.elements[0].position=.12;r.elements[0].color=(1,1,1,1)
 r.elements[1].position=.94;r.elements[1].color=(0,0,0,1)
 r.elements.new(.71).color=(.009,.009,.009,1);r.elements.new(.84).color=(.0002,.0002,.0002,1)
 r.elements.new(.465).color=(.23,.23,.23,1)
 ln(dist,mask.inputs[0])
 rgb=nd('ShaderNodeValToRGB');rgb.color_ramp.elements[0].color=(.004,.024,.036,1)
 rgb.color_ramp.elements[1].position=.68;rgb.color_ramp.elements[1].color=(.0012,.004,.009,1)
 dl=nd('ShaderNodeVectorMath');dl.operation='DISTANCE';ln(nd('ShaderNodeTexCoord').outputs['Window'],dl.inputs[0]);dl.inputs[1].default_value=(.5,.52,0)
 ln(dl.outputs['Value'],rgb.inputs[0])
 mg=nd('ShaderNodeMixRGB');ln(rgb.outputs[0],mg.inputs[1]);ln(image,mg.inputs[2])
 ln(mul(mask.outputs[0],nd('ShaderNodeObjectInfo').outputs['Alpha']),mg.inputs[0])
 e=nd('ShaderNodeEmission');ln(mg.outputs[0],e.inputs[0]);ln(e.outputs[0],nd('ShaderNodeOutputMaterial').inputs[0])
 for i,q in enumerate(nt.nodes):q.location=(i%12*310,-(i//12)*560)
 par=gate('Recall • optical plane',941,329)
 o=obj('Memory • One / two / three',mesh('Projection gate',[(-300,-226,0),(300,-226,0),(300,226,0),(-300,226,0)],[(0,1,2,3)],m),G,par)
 fade(o,10.69,11.40,15.96,16.49)
 o['source']='Speedboat • Unit 3 (4051) → Unit 4 (1, 451) • GEN R5'
 o['coordinates']=[6,2,4]
def samples():
 # The synthetic values are a schematic illustration. The model width
 # comes from table 2.1 of Brown et al. (2020), GPT-3 175B.
 g=gate('Vector • signed coordinates',941,329,1.72)
 g['width']=12288;g['illustrative']=True
 iv=(1.,.932,.77,1.);aqua=(.43,.91,.85,1.);gold=(1.,.717,.294,1.)
 for i,(body,t0,t1,t2,t3)in enumerate([('1 number',11.22,11.75,12.68,12.99),('2 numbers',12.98,13.28,14.20,14.52),('3 numbers',14.48,14.79,16.18,16.67)]):
  q=printed('Count • '+body,body,g,48,0,-223,iv)
  fade(q,t0,t1,t2,t3)
  # Keep the same speedboat, introducing a single extra coordinate per memory.
  q=printed('Meaning • '+body,['size','size,  history','size,  history,  speed'][i],g,34,0,-276,aqua)
  fade(q,t0,t1,t2,t3)
 for s,k in [('[',-1),(']',1)]:
  q=printed('Bracket '+s,s,g,78,k*256,0,gold)
  # Take over the ceramic brackets at their exact optical position,
  # then extend them into the sampled coordinate stream.
  keys(q,'location',[(film(t),(k*dx,dy,.12)) for t,dx,dy in
                      [(16.13,159,5),(16.44,159,5),(16.83,256,0)]])
  fade(q,16.13,16.49,21.06,21.76)
 # A moving window through a 12,288-value example. Each displayed decimal
 # is one of the sampled indices in order. Every column remains editable.
 stream=random.Random(12288);values=[round(stream.gauss(0,.32),2)for j in range(12288)]
 values[:3]=[.22,.33,.44]
 travel=[(16.1,.0),(16.97,.10),(18.35,5.64),(19.34,11.27),(20.57,14.3),(21.19,14.99),(21.86,15.3)]
 for j in range(-1,17):
  ix=j+1 if j<=1 else 2+round((j-1)*12285/15);v=values[ix]
  s=('%+.2f'%v).replace('-','−')+(',' if j<16 else '')
  q=printed('Value %05d'%(ix+1),s,g,38,0,0,boost(['#ffb791','#83e5d5','#7fa8ff'][j+1],1.10) if j<2 else aqua if j%3==0 else iv)
  q['index']=ix+1;q['illustrative_value']=v
  first=9999;end=0
  for f in range(482,661):
   t=f/30;phase=pchip(travel,t)[0];dx=116*(j-phase)
   weight=(1-ramp(abs(dx),144,202))*ramp(t,16.47,16.91)*(1-ramp(t,20.92,21.59))
   if weight>0 or abs(dx)<239:
    first=min(first,f);end=f
    q.location.x=dx;q.keyframe_insert(data_path='location',index=0,frame=f+1)
    q.color[3]=weight;q.keyframe_insert(data_path='color',index=3,frame=f+1)
  if end>0:vis(q,[(film(first/30),film((end+1)/30))])
 # Successive readings avoid flickering through digits too fast to parse.
 for j,(label,a,b) in enumerate([('12',16.62,16.91),('96',16.91,17.25),('768',17.25,17.62),('3,072',17.62,18.00),('6,144',18.,18.43),('12,288',18.43,21.25)]):
  q=printed('Dimension count '+str(j),label,g,57,-77 if j>2 else -36,-114,gold)
  # Exactly one count is visible on each exposure. A numeral
  # cross-dissolve accidentally concatenates two different widths.
  vis(q,[(film(a),film(b if j<5 else 21.91))])
  if j==5:opacity(q,[(film(b),1),(film(21.91),0)])
 s=printed('Unit count','numbers',g,39,88,-116,iv);fade(s,16.57,16.78,21.25,21.91)
 keys(s,'location',[(film(t),(x,-116,.12)) for t,x in [(16.42,65),(17.32,65),(17.69,86),(18.33,87),(18.54,84)]])
def make():
 aperture();samples()
