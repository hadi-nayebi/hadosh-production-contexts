"""Return to the same directions, then reveal the shared line of sight."""
from view08 import *
from entrance08 import *
g='02 • Inherited directions'
H='08 • Distant origin'
F='09 • Languages'
axis=A@Z
distance=spec['reach']
far=-distance*axis
def lock_length(obj,component,k,tip,tail,expr):
 d=obj.driver_add(component,k).driver
 v=d.variables.new();v.name='dist';v.type='LOC_DIFF'
 v.targets[0].id=tip;v.targets[1].id=tail
 h=d.variables.new();h.name='ht';h.targets[0].id=obj.parent;h.targets[0].data_path='["height"]'
 d.expression=expr.replace('L','(dist/'+str(R)+')')
def inherit():
 tail=obj('Origin | apparent to distant',None,H,root)
 props(root,'Depth',[(0,0),(76.08,0),(76.59,.029),(77.16,.187),(78.07,.75),(79,1.)])
 for i,x in enumerate(far):drv(tail,'location',root,'Depth',i,'u*'+str(x))
 handoff(g)
 o=dot('Warm origin',H,tail,zero,boost('#ffe5a4',3),.021)
 opacity(o,[(0,0),(1.4,0),(2.74,1)])
 vis(o,[(0,27.8),(70.48,96)])
 size(o,[(0,.020),(14,.026),(26,.022),(27.8,.0001),(70.48,.0001),(71.49,.022),(76.47,.022),(78.45,.135),(79.94,.149)])
 tips=[]
 off=dict(boat=(-1.93,.26),house=(-2.05,-.06),brick=(-1.69,-.75),patrol=(1.10,-1.03),transport=(3.13,-.52),wood=(1.90,.64),age=(1.53,.57),sport=(1.88,.32),speed=(1.18,1.04),size=(-.80,.98),stone=(-.14,-1.02))
 for j,row in enumerate(E['rays']):
  n=row['id'];c=row['color'];p=(V(row['tip'])-O)/R;tips.append(p)
  tip=obj('Tip | '+n,None,g,root,p);tip['concept_id']=n
  rig=obj('Bearing | '+n,None,g,tip);con=rig.constraints.new('DAMPED_TRACK');con.target=tail;con.track_axis='TRACK_NEGATIVE_Z'
  sh,hd=arrow('Concept | '+n,g,rig,-Z,zero,c)
  props(rig,'height',[(0,row['head_length']/R),(1.34,row['head_length']/R),(5.30,.065),(14,.066),(26.66,.060),(29.72,.0001),(70.52,.0001),(71.74,.062),(76.47,.062),(78.99,.184),(81.22,.184),(83.30,.07),(85.86,.063),(87.81,.194)])
  lock_length(sh,'location',2,tip,tail,'-L')
  lock_length(sh,'scale',2,tip,tail,'max(0.000001,L-ht)')
  drv(hd,'location',rig,'height',2,'-u');drv(hd,'scale',rig,'height',2)
  for k in (0,1):
   drv(hd,'scale',rig,'height',k,'u*'+str(row['head_radius']/row['head_length']))
   for t,r in [(0,.0068),(8.44,.0068),(15,.0036),(17,.00001),(70.72,.00001),(71.81,.0068),(76.45,.007),(78.76,.019),(81.34,.019),(83.75,.0049),(85.88,.0043),(87.76,.016)]:
    sh.scale[k]=row['shaft_radius']/R if t==0 else r*(1.28 if j==0 else 1)
    sh.keyframe_insert(data_path='scale',index=k,frame=frame(t))
  vis(sh,[(0,17),(70.7,96)]);vis(hd,[(0,29.8),(70.52,96)])
  for o in [sh,hd]:
   opacity(o,[(0,c[3]),(1.17,c[3]),(3.88,1),(79.97,1),(81.16,1),(82.55,.87 if j==0 else .44),(85.66,.89 if j==0 else .48),(87.83,.95 if j==0 else .66)])
  point=dot('Opal | '+n,g,tip,zero,boost(c,2.35 if j==0 else 1.56),.014)
  vis(point,[(26.53,42),(68.39,96)])
  size(point,[(26.52,.0001),(29.22,.021 if j==0 else .014),(39.6,.015),(42,.0001),(68.39,.0001),(69.67,.024 if j==0 else .016),(71.59,.019 if j==0 else .0001),(76.63,.016 if j==0 else .0001),(79.52,.038 if j==0 else .0001),(83.24,.017 if j==0 else .0001),(85.84,.016 if j==0 else .0001),(87.83,.058 if j==0 else .0001)])
  if not row['label']:continue
  delay=.54 if n in ['size','stone','age','speed','brick'] else 1.15 if j>1 else 1.92
  inherit_label(n,delay)
  sizes=[(0,0.)]
  if j<5:sizes.extend([(71.90,0),(72.60,.103),(75.17,.096),(75.83,0)])
  if j<5:tag('Recall '+n,row['label'],tip,zero,sizes,off[n])
 # Pick genuine rays from the second wave for the three added names.
 from sphere08 import tipdirs
 rays=list(tipdirs())[::spec['points']//spec['directions']]
 random.Random(spec['seed']+2).shuffle(rays)
 for i,(s,u,v) in enumerate([('man',-.61,.71),('king',.79,.37),('music',.02,-.91)]):
  p=min(rays[1::12],key=lambda r:(A.transposed()@r[0]-V((u,v,.32))).length)[0]
  tag('First '+s,s,root,p,[(1.79+i*.24,0),(2.26+i*.24,.115),(3.80+i*.26,.113),(4.45+i*.18,0)],((-1.51,1.01),(1.68,.88),(0,-1.06))[i])
 return tips
def number_lines(tips):
 C='04 • Coordinate system';basis=A@rot('Y',.401)@rot('X',-.337)
 axes=obj('Three of 12,288',None,C,root);axes.rotation_quaternion=basis.to_quaternion()
 for j,(d,c,t) in enumerate([(X,'#ffb791',16.41),(Y,'#83e5d5',18.76),(Z,'#7fa8ff',20.73)]):
  col=boost(c,2.35)
  a=obj('Axis '+str(j+1),None,C,axes)
  size(a,[(t,.0001),(t+1.19,1),(24.78,1),(26.79,.0001)])
  o=stick('Line '+str(j+1),C,a,-d*1.08,d*1.08,col,.0069);vis(o,[(t,26.8)])
  for k in range(-4,5):
   if k==0:continue
   tick=dot('Interval',C,a,d*(k*.22),col,.011);vis(tick,[(t,26.8)])
  q=dot('Value '+str(j+1),C,a,zero,col,.031)
  vis(q,[(t,26.8)])
  keys(q,'location',[(t,zero),(t+1.72,d*[.44,.66,.88][j]),(24.85,d*[.44,.66,.88][j])])
 corner=arc('Right angle',C,axes,[X*.185,(X+Y)*.185,Y*.185],boost('#ffedc7',2),.007,23.57,24.33)
 fade_window(corner,23.54,23.84,25.31,26.07)
 for p in [tips[1],tips[4],tips[8]]:
  q=stick('Witness shaft',C,root,zero,p,'#fbe8b2',.0046);fade_window(q,26.76,27.41,28.28,29.34)
def thread():
 g='05 • Through the shell';d=sphere(-.275,-.128)
 pt=dot('Pale yellow point',g,patch,d,boost('#ffe779',3.4),.022)
 size(pt,[(31.2,0),(32.22,.031),(33.18,.022),(38.78,.017),(40.23,0)])
 vis(pt,[(31.2,40.23)])
 for i in range(18):
  f=i/17
  o=dot('Path inward',g,patch,d*(.96-.73*f)-X*(.16*sin(pi*f)),boost('#ffdb85',2.1),.0098-.004*f)
  fade_window(o,32.28+f*2.4,32.7+f*2.45,36.1+1.86*(1-f),37.5+1.83*(1-f))
 for j in range(5):
  v=V((cos(j*2*pi/5),sin(j*2*pi/5),-.20))
  p=d*.82-X*.091
  pair=arrow('Glimpse',g,patch,p,p+v*.141,boost(spec['palette'][j],2),.0031,.032,.012)
  draw(pair,34.98+j*.11,35.75+j*.114)
  for o in pair:fade_window(o,34.95+j*.11,35.41+j*.11,37.68,38.73)

def languages(tips):
 # Arithmetic mean of the thirteen vectors from the true shared origin.
 avg=sum(tips,V((0,0,0)))/len(tips)
 gold=boost('#ffbd48',2.85);direction=norm(avg-far)
 o=obj('Arithmetic mean of 13',None,F,root,avg)
 o['mean_xyz']=list(avg);o['ray_count']=len(tips)
 pair=arrow('English • mean',F,root,far,avg,gold)
 for part in pair:vis(part,[(81.21,96)])
 for t,frac,r,h,w in [(81.21,.00001,.008,.0001,.0001),(81.89,.20,.031,.41,.128),(82.74,.69,.039,.32,.106),(83.63,1.,.018,.145,.059),(84.18,1.,.017,.14,.055),(85.44,1.,.015,.15,.052),(85.86,1.,.017,.15,.052),(86.63,1.,.052,.52,.167),(87.83,1.,.086,.98,.34)]:
  morph(pair,t,far,interp(far,avg,frac),r,h,w)
 tag('English','English',o,zero,[(85.20,0),(85.54,.145),(85.82,.148),(86.60,.53),(87.71,1.15),(87.93,1.15)],(-.39,1.63),F,True)
 for j,(x,y,z,c) in enumerate([(-1.5,7.9,-3.42,'#9283d7'),(3.6,4.4,-2.18,'#71d5ed'),(-2.41,-4.42,-2.96,'#7fe6bc'),(2.7,-8.81,-5.35,'#f68995')]):
  p=A@V((x,y,z))
  p2=arrow('Language '+str(j+2),F,root,far,p,boost(c,.72),.049,.79,.263)
  draw(p2,86.00+.08*j,87.26+.18*j)
def magnifier():
 # The live render from this very frame and camera feeds both branches.
 # The insert is registered to the true orthogonal lock at P27.
 t=sc.node_tree;new=t.nodes.new;ln=t.links.new
 image=next(n for n in t.nodes if n.type=='GLARE').outputs[0]
 out=next(n for n in t.nodes if n.type=='COMPOSITE')
 def node(name,x,y):
  o=new('CompositorNode'+name);o.location=(x,y);return o
 def translation(inp,x,y,u):
  a=node('Translate',u,-200);ln(inp,a.inputs[0]);a.use_relative=True;a.inputs[1].default_value=x;a.inputs[2].default_value=y
  return a.outputs[0]
 x=.211;y=.241
 img=translation(image,-16*35/(39.6*36),0,490)
 scale=node('Scale',680,-190);scale.space='RELATIVE';ln(img,scale.inputs[0])
 for k in [1,2]:scale.inputs[k].default_value=3.0
 z=translation(scale.outputs[0],(x+.019)/3,y/3,884)
 def circle(r,v):
  m=node('EllipseMask',924,v);m.x=.5+x;m.y=.5+y;m.mask_width=m.mask_height=r
  return m.outputs[0]
 a=circle(.219,-490);b=node('Blur',1130,-490);b.filter_type='GAUSS';b.size_x=b.size_y=3;ln(a,b.inputs[0])
 mask=node('Math',1370,-550);mask.operation='MULTIPLY';ln(b.outputs[0],mask.inputs[0])
 keys(mask.inputs[1],'default_value',[(0,0),(79.93,0),(80.17,1),(80.96,1),(81.15,0)])
 mix=node('MixRGB',1600,0);ln(mask.outputs[0],mix.inputs[0]);ln(image,mix.inputs[1]);ln(z,mix.inputs[2])
 out.location.x=1810;sw=node('Switch',1820,0);sw.name='Live side glass';out.location.x=2020
 ln(image,sw.inputs[0]);ln(mix.outputs[0],sw.inputs[1])
 keys(sw,'check',[(0,False),(79.90,True),(81.2,False)])
 ln(sw.outputs[0],out.inputs[0])
def make():
 tips=inherit();number_lines(tips);thread();languages(tips);magnifier()

