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
def landmarks(tail):
 # The linked grid wants an unscaled, unrotated world hub. This one follows
 # the 3D origin by constraint. It therefore remains valid when reach changes.
 import hubgrid
 def group_at(name,follow):
  h=obj(name,None,H);q=h.constraints.new('COPY_LOCATION');q.target=follow
  return h
 loc=group_at('English map | apparent origin',hub)
 ref=group_at('Language space | common origin',tail)
 sc.frame_set(sc.frame_end);bpy.context.view_layer.update()
 lib=hubgrid._kit()[0].link_asset()
 for nm,par,r,a,b,op,alpha in [('English map',loc,.798,80.05,85.22,56,.72),('Language space',ref,distance*.209,90.66,106,98,.68)]:
  event=dict(name=nm,window=[ff(a),min(sc.frame_end,ff(b))],open=op,exit=31,level=alpha,z_axis=True,
             reason='Linked local grid follows its own physical origin')
  hubgrid.occurrence(sc,par,r*R,event,linked=lib)
 # Apply the basis to the occurrence and its two rulers as a unit. The
 # linked mesh and screen-width nodes are untouched. +X projects level.
 loc['stabilized_common_grid']=True
 loc.rotation_quaternion=(A@rot('X',radians(-65))).to_quaternion()
 ref['stabilized_common_grid']=True
 # A gimballed grid uses the same levelling rule as the workshop
 # occurrence. Rulers share its basis. Bake it for direct editing.
 horizon=[(film(t/30),(pose(t/30)[1]@rot('X',radians(-61))).to_quaternion()) for t in range(90*30,101*30,2)]
 quatkeys(ref,horizon)
 sc.frame_set(1)
def inherit():
 tail=obj('Origin | apparent to distant',None,H,root)
 # Leave the local hub together. The camera depth rail keeps the
 # distant tail on screen through the entire side reveal.
 props(root,'Depth',[(film(f/30),depth(f/30)) for f in range(ff(84.64)-1,ff(89.66),2)])
 for i,x in enumerate(far):drv(tail,'location',root,'Depth',i,'u*'+str(x))
 handoff(g)
 # Maintain the same apparent angular weight as distance varies.
 radii=[(73.05,.0086),(76.9,.0092),(79.4,.0073),(80.18,.011),(81.35,.025),(82.65,.031),(84.1,.031),(85.35,.024),(87.86,.021),(89,.020),(91.78,.019),(94,.020)]
 o=dot('Warm origin',H,tail,zero,lit(tones['house'],.34),.021)
 opacity(o,[(0,0),(1.4,0),(2.74,1)])
 vis(o,[(0,27.8),(film(78.31),98)])
 size(o,[(0,.021),(14,.024),(26,.022),(27.8,.0001),(film(79.05),.0001),(film(80.66),.021)]+[(at(t),s) for t,s in [(78.35,.021),(80,.061),(81.71,.166),(83,.169),(87.8,.16),(91.6,.212)]])
 for i,row in enumerate(inbound['glow']):
  lantern=dot('Lantern | '+str(i),H,tail,zero,row['color'],.025)
  rr=row['scale'][0]/R
  vis(lantern,[(at(73.15),98)])
  size(lantern,[(at(t),s*rr) for t,s in [(73.15,.03),(74.36,.90),(77.88,1.0),(80.32,4.6),(81.87,7.7),(84.1,7.7),(87.6,7.7),(91.6,9.4)]])
 tips=[]
 off={'boat':(-47,24),'house':(-47,-15),'patrol':(8,-27),'sport':(13,30),'transport':(69,-11)}
 for j,row in enumerate(E['rays']):
  n=row['id'];c=row['color'];p=(V(row['tip'])-O)/R;tips.append(p)
  tip=obj('Tip | '+n,None,g,root,p);tip['concept_id']=n
  rig=obj('Bearing | '+n,None,g,tip);con=rig.constraints.new('DAMPED_TRACK');con.target=tail;con.track_axis='TRACK_NEGATIVE_Z'
  sh,hd=arrow('Concept | '+n,g,rig,-Z,zero,c)
  props(rig,'height',[(0,row['head_length']/R),(1.34,row['head_length']/R),(5.30,.065),(14,.066),(26.66,.060),(29.72,.0001),(film(78.70),.0001),(film(80.69),.079)]+[(at(t),s*(10.95 if t<80 else 11.0)) for t,s in radii])
  lock_length(sh,'location',2,tip,tail,'-L')
  lock_length(sh,'scale',2,tip,tail,'max(0.000001,L-ht)')
  drv(hd,'location',rig,'height',2,'-u');drv(hd,'scale',rig,'height',2)
  for k in (0,1):
   drv(hd,'scale',rig,'height',k,'u*'+str(row['head_radius']/row['head_length']))
   for t,r in [(0,.0068),(8.44,.0068),(15,.0036),(17,.00001),(film(78.74),.00001),(film(80.33),.0076)]+[(at(t),r) for t,r in radii]:
    sh.scale[k]=row['shaft_radius']/R if t==0 else r*(1.17 if j==0 else 1)
    sh.keyframe_insert(data_path='scale',index=k,frame=frame(t))
  vis(sh,[(0,17),(film(78.39),98)]);vis(hd,[(0,29.8),(film(78.24),98)])
  # Start at each illuminated point and trace its shaft in to the same hub.
  # At the end the usual distance-driven constraint owns the whole shaft.
  props(rig,'retract',[(0,0),(30.,0),(film(78.71),.982),(film(80.86),0)])
  for path,expr in [('location','-L*(1-retract)'),('scale','max(0.000001,L*(1-retract)-ht)')]:
   dr=sh.animation_data.drivers.find(path,index=2).driver
   z=dr.variables.new();z.name='retract';z.targets[0].id=rig;z.targets[0].data_path='["retract"]'
   dr.expression=expr.replace('L','(dist/'+str(R)+')')
  for q in [sh,hd]:
   opacity(q,[(0,c[3]),(1.17,c[3]),(3.88,1)])
   for idx in range(3):
    # The boat reference and the three nouns light their own bearings.
    group_time={'boat':95.19,'house':95.79,'sport':96.38}.get(n)
    gains=[(89.62,1.),(91.62,1. if j==0 else .57),(94.41,1. if j==0 else .36)]
    if group_time:gains.extend([(group_time-.22,1. if j==0 else .36),(group_time+.06,1.58),(group_time+.53,1.45),(group_time+1.04,1. if j==0 else .48)])
    gains.extend([(97.85,1. if j==0 else .45),(99.70,1.0 if j==0 else .176),(105.40,1.0 if j==0 else .176)])
    for tc,gain in gains:
     q.color[idx]=c[idx]*gain;q.keyframe_insert(data_path='color',index=idx,frame=ff(tc))
  point=dot('Opal | '+n,g,tip,zero,boost(c,1.54 if j==0 else 1.18),.014)
  vis(point,[(26.53,42),(68.39,98)])
  size(point,[(26.52,.0001),(29.22,.021 if j==0 else .014),(39.6,.015),(42,.0001),(68.39,.0001),(film(75.76),.021 if j==0 else .015),(film(77.87),.037 if j==0 else .030),(film(79.19),.033 if j==0 else .026),(film(80.65),.0001),(at(91),.0001),(at(92.14),.0001)])
  if group_time:
   q=dot('Recall highlight | '+n,g,tip,zero,boost(c,1.33),.14)
   fade_window(q,*map(film,(group_time-.23,group_time+.04,97.83,98.48)))
   size(q,[(film(group_time-.23),.018),(film(group_time+.08),.157),(film(group_time+.73),.115),(film(97.83),.110),(film(98.48),.018)])
   # Cue the three words on their original bearings. Each short leader
   # uses the optical scale of its own type. No object leaves its endpoint.
   offset,outer,inner={'boat':((51,87),(47,61),(3,0)),
                       'house':((105,1),(55,1),(3,0)),
                       'sport':((64,-106),(58,-79),(3,0))}[n]
   start,full,hold,end=[film(t) for t in (group_time-.23,group_time+.14,97.83,98.48)]
   tag='Example '+n
   card=title(tag,n,tip,zero,start,full,hold,end,offset,g,lit(c,.38),39)
   # Leave each endpoint horizontally so that a nearby tip cannot
   # accidentally catch another word's leader in the oblique view.
   path=[inner,(16,0),outer] if n!='house' else [inner,outer]
   link=arc('Reader • '+n,g,bpy.data.objects['Optical size | '+tag],[V((x,y,7))/39 for x,y in path],lit(c,.14),.019)
   vis(link,[(start,end)]);opacity(link,[(start,0),(full,.83),(hold,.83),(end,0)])
  if not row['label']:continue
  delay=.54 if n in ['size','stone','age','speed','brick'] else 1.15 if j>1 else 1.92
  inherit_label(n,delay)
  if j<5:title('Recall '+n,'boat' if j==0 else row['label'],tip,zero,film(79.99+j*.132),film(80.61+j*.132),film(84.67),film(85.42),off[n],g,lit(c),34)
 from sphere08 import tipdirs
 rays=list(tipdirs())[::spec['points']//spec['directions']]
 random.Random(spec['seed']+2).shuffle(rays)
 for i,(s,u,v) in enumerate([('man',-.61,.71),('king',.79,.37),('music',.02,-.91)]):
  p=min(rays[1::12],key=lambda r:(A.transposed()@r[0]-V((u,v,.32))).length)[0]
  title('First '+s,s,root,p,1.95+i*.23,2.30+i*.23,3.97+i*.14,4.46+i*.18,[(-51,37),(67,22),(0,-37)][i],g,lit(tones[['boat','house','speed'][i]]),35)
 landmarks(tail)
 return tips
def number_lines(tips):
 C='04 • Coordinate system';basis=A@rot('Y',.401)@rot('X',-.337)
 axes=obj('Three of 12,288',None,C,root);axes.rotation_quaternion=basis.to_quaternion()
 for j,(d,c,t) in enumerate([(X,'#ffb791',at(19.55)),(Y,'#83e5d5',at(20.20)),(Z,'#7fa8ff',at(20.85))]):
  col=boost(c,1.10)
  a=obj('Axis '+str(j+1),None,C,axes)
  size(a,[(t,.0001),(t+1.19,1),(24.78,1),(26.79,.0001)])
  o=stick('Line '+str(j+1),C,a,-d*1.08,d*1.08,col,.0069);vis(o,[(t,26.8)])
  for k in range(-4,5):
   if k==0:continue
   tick=dot('Interval',C,a,d*(k*.22),col,.011);vis(tick,[(t,26.8)])
  anchor=obj('Coordinate '+str(j+1),None,C,a)
  q=dot('Value '+str(j+1),C,anchor,zero,col,.031)
  vis(q,[(t,26.8)])
  keys(anchor,'location',[(t,zero),(t+1.72,d*[.44,.66,.88][j]),(24.85,d*[.44,.66,.88][j])])
  # A worked example with one coordinate for each of the three lines.
  # The first three moving values recur at two, three and four ticks.
  when=22.59+j*.75
  title('Read coordinate '+str(j+1),['+0.22','+0.33','+0.44'][j],anchor,zero,film(when),film(when+.34),film(25.98),film(26.40),[(16,-35),(70,-6),(-72,6)][j],C,lit(col,.21),40)
 corner=arc('Right angle',C,axes,[X*.185,(X+Y)*.185,Y*.185],boost('#ffedc7',2),.007,23.57,24.33)
 fade_window(corner,23.54,23.84,25.31,26.07)
 for p in [tips[1],tips[4],tips[8]]:
  q=stick('Witness shaft',C,root,zero,p,'#fbe8b2',.0046);fade_window(q,26.76,27.41,28.28,29.34)
def thread():
 g='05 • Through the shell';d=sphere(-.720,-.205)
 pt=dot('Pale yellow point',g,patch,d,boost('#ffe779',3.4),.022)
 size(pt,[(31.2,0),(32.22,.031),(33.18,.022),(38.78,.017),(40.23,0)])
 vis(pt,[(31.2,40.23)])
 for i in range(18):
  f=i/17
  o=dot('Path inward',g,patch,d*(.958-.77*f),boost('#ffdb85',2.1),.0098-.004*f)
  fade_window(o,32.28+f*2.4,32.7+f*2.45,36.1+1.86*(1-f),37.5+1.83*(1-f))
 for j in range(5):
  v=V((cos(j*2*pi/5),sin(j*2*pi/5),-.20))
  p=d*.64
  pair=arrow('Glimpse',g,patch,p,p+v*.205,boost(spec['palette'][j],1.15),.0031,.032,.012)
  draw(pair,34.98+j*.11,35.75+j*.114)
  for o in pair:fade_window(o,34.95+j*.11,35.41+j*.11,37.68,38.73)

def languages(tips):
 avg=sum(tips,V((0,0,0)))/len(tips)
 o=obj('Arithmetic mean of 13',None,F,root,avg)
 o['mean_xyz']=list(avg);o['ray_count']=len(tips)
 gold=boost('#ffcd49',1.31)
 pair=arrow('English • mean',F,root,far,avg,gold)
 for part in pair:vis(part,[(film(94.48),98)])
 # Grow as the dolly starts. Compensate for projective foreshortening by
 # controlling the screen progression, rather than accelerating at the end.
 # Trace from a single point on the emerging floor to the true mean.
 for f in range(ff(94.48)-2,ff(99.61)+3,2):
  t=(f-1)/30;v=clamp((t-94.5)/4.85);progress=1-(1-v*v*(3-2*v))**1.32
  k=ramp(t,94.49,95.09)
  w=interp(.071,.045,ramp(t,96.7,99.35))
  morph(pair,film(t),far,interp(far,avg,max(progress,.0000001)),max(w*k,.000001),max(14.4*w*k,.00001),max(3.58*w*k,.000002))
 title('English','English',o,zero,film(99.56),film(100.22),film(106.3),film(106.8),(143,6),F,lit(gold,.29),43)
 tail=bpy.data.objects['Origin | apparent to distant']
 title('common origin','common origin',tail,zero,film(92.03),film(92.88),film(106.05),film(106.51),(191,-78),F,lit(tones['boat'],.36),34)
def magnifier():
 # The live render from this very frame and camera feeds both branches.
 # The insert is registered to the true orthogonal lock at P27.
 t=sc.node_tree;new=t.nodes.new;ln=t.links.new
 # The connector is outside both the crop and its enlarged copy.
 anchor=obj('Side lens • correspondence',None,H,cam);focal=35*1280/36.
 anchor.location=(0,0,-2);anchor.scale=(2/focal,)*3
 arm=arc('Reading line • lens',H,anchor,[(480,53,.0),(404,109,.0),(386,109,.0)],(.24,.67,.63,1.),.7)
 fade_window(arm,*map(film,(89.49,89.94,92.01,92.51)))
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
 a=circle(.219,-490);b=node('Blur',1130,-490);b.filter_type='GAUSS';b.size_x=b.size_y=14;ln(a,b.inputs[0])
 mask=node('Math',1370,-550);mask.operation='MULTIPLY';ln(b.outputs[0],mask.inputs[0])
 keys(mask.inputs[1],'default_value',[(0,0),(film(89.49),0),(film(89.92),1),(film(92.01),1),(film(92.51),0)])
 mix=node('MixRGB',1600,0);ln(mask.outputs[0],mix.inputs[0]);ln(image,mix.inputs[1]);ln(z,mix.inputs[2])
 out.location.x=1810;sw=node('Switch',1820,0);sw.name='Live side glass';out.location.x=2020
 ln(image,sw.inputs[0]);ln(mix.outputs[0],sw.inputs[1])
 keys(sw,'check',[(0,False),(film(89.46),True),(film(92.55),False)])
 ln(sw.outputs[0],out.inputs[0])
def make():
 tips=inherit();number_lines(tips);thread();languages(tips);magnifier()

