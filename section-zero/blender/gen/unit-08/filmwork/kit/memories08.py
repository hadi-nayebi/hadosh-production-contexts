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
 m=bpy.data.materials.new('Memory • feathered light');m.use_nodes=True
 nt=m.node_tree;nt.nodes.clear();nd=nt.nodes.new;ln=nt.links.new
 def op(key,a,b):
  n=nd('ShaderNodeMath');n.operation=key
  for j,v in enumerate([a,b]):
   if hasattr(v,'node'):ln(v,n.inputs[j])
   else:n.inputs[j].default_value=v
  return n.outputs[0]
 u=nd('ShaderNodeTexCoord').outputs['Generated']
 sep=nd('ShaderNodeSeparateXYZ');ln(u,sep.inputs[0])
 noise=nd('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.6;noise.inputs['Detail'].default_value=3;ln(u,noise.inputs[0])
 x,y=[op('POWER',op('ABSOLUTE',op('SUBTRACT',e,.5),0),2.)for e in list(sep.outputs)[:2]]
 xmul=nd('ShaderNodeValue').outputs[0];keys(xmul,'default_value',[(film(12.52),1.93),(film(13.25),1.)])
 dist=op('ADD',op('MULTIPLY',x,xmul),y)
 dist=op('ADD',dist,op('MULTIPLY',op('SUBTRACT',noise.outputs[0],.5),.043))
 mask=nd('ShaderNodeValToRGB');r=mask.color_ramp;r.interpolation='EASE'
 r.elements[0].position=.008;r.elements[0].color=(1,1,1,1)
 r.elements[1].position=.248;r.elements[1].color=(0,0,0,1);r.elements.new(.11).color=(.091,.091,.091,1);r.elements.new(.18).color=(.006,.006,.006,1);ln(dist,mask.inputs[0])
 image=None
 # Centre coordinates are measured from the top left of the 1280x720 originals.
 for file,x,y,w,h,a,b in shots:
  uv=nd('ShaderNodeVectorMath');uv.operation='MULTIPLY_ADD';ln(u,uv.inputs[0])
  uv.inputs[1].default_value=(w/1280,h/720,1.);uv.inputs[2].default_value=((x-w/2)/1280,1-(y+h/2)/720,0)
  pic=nd('ShaderNodeTexImage');pic.image=bpy.data.images.load(str(P/'sources'/file));pic.extension='EXTEND';pic.interpolation='Cubic'
  ln(uv.outputs[0],pic.inputs['Vector'])
  p=pic.outputs[0]
  if image is not None:
   dissolve=nd('ShaderNodeMixRGB');ln(image,dissolve.inputs[1]);ln(p,dissolve.inputs[2])
   keys(dissolve.inputs[0],'default_value',[(film(a),0.),(film(b),1.)]);p=dissolve.outputs[0]
  image=p
 # An exact copy of the world falloff through the shoulder of the aperture
 # prevents stochastic transparency noise in the long soft edge.
 rgb=nd('ShaderNodeValToRGB');rgb.color_ramp.elements[0].color=(.004,.024,.036,1)
 rgb.color_ramp.elements[1].position=.68;rgb.color_ramp.elements[1].color=(.0012,.004,.009,1)
 dl=nd('ShaderNodeVectorMath');dl.operation='DISTANCE';ln(nd('ShaderNodeTexCoord').outputs['Window'],dl.inputs[0]);dl.inputs[1].default_value=(.5,.52,0)
 ln(dl.outputs['Value'],rgb.inputs[0])
 mg=nd('ShaderNodeMixRGB');ln(rgb.outputs[0],mg.inputs[1]);ln(image,mg.inputs[2])
 ln(op('MULTIPLY',mask.outputs[0],nd('ShaderNodeObjectInfo').outputs['Alpha']),mg.inputs[0])
 e=nd('ShaderNodeEmission');ln(mg.outputs[0],e.inputs[0]);ln(e.outputs[0],nd('ShaderNodeOutputMaterial').inputs[0])
 for i,q in enumerate(nt.nodes):q.location=(i%6*300,-(i//6)*560)
 par=gate('Recall • optical plane',941,296)
 o=obj('Memory • One / two / three',mesh('Projection gate',[(-293,-271,0),(293,-271,0),(293,271,0),(-293,271,0)],[(0,1,2,3)],m),G,par)
 fade(o,10.69,11.40,15.96,16.65)
 o['source']='Units 2, 3, 4 • GEN R5'
def samples():
 # The synthetic values are a schematic illustration. The model width
 # comes from table 2.1 of Brown et al. (2020), GPT-3 175B.
 g=gate('Vector • signed coordinates',941,329,1.72)
 g['width']=12288;g['illustrative']=True
 iv=(1.,.932,.77,1.);aqua=(.43,.91,.85,1.);gold=(1.,.717,.294,1.)
 for i,(body,t0,t1,t2,t3)in enumerate([('1 number',11.22,11.75,12.68,12.99),('2 numbers',12.98,13.28,14.20,14.52),('3 numbers',14.48,14.79,16.18,16.67)]):
  q=printed('Count • '+body,body,g,48,0,-223,iv)
  fade(q,t0,t1,t2,t3)
  # Keep the same boat, introducing a single extra coordinate per memory.
  q=printed('Meaning • '+body,['size','size,  history','size,  history,  speed'][i],g,34,0,-276,aqua)
  fade(q,t0,t1,t2,t3)
 for s,k in [('[',-1),(']',1)]:
  q=printed('Bracket '+s,s,g,78,k*256,0,gold)
  fade(q,16.12,16.79,21.06,21.76)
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
shots=[('Unit02-1501.png',395,335,381,381,0,0),('Unit03-1801.png',419,267,633,570,12.55,13.21),('Unit04-0871.png',427,298,692,594,14.07,14.81)]
