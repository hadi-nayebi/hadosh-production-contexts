"""Preserve directions while the copies travel to their shared origin."""
from random import Random
K=orbitdata
def normalize(z):return z.normalized()
def avg(vecs):return sum(vecs,V())/len(vecs)
b0=V(hub['active']['boat']['tip']);bo=point('Tip | boat',b0)
boats={k:V(p)-b0 for k,p in hub['boat_examples'].items()}
dev={**ideas,'house':boats['houseboat'],'patrol':boats['cutter'],'sport':avg([boats[n] for n in spec['groups']['sport']]),'transport':boats['carrack']}
directions={k:v.normalized()for k,v in dev.items()};directions['boat']=(b0-base).normalized()
# These are two posed comparisons, after all measured copies have landed.
# A common 3D basis keeps the bearing of each posed neighborhood legible.
stand=QA.slerp(QB,K['group_turn'])
for k,(theta,z) in K['group_poses'].items():
 t=radians(theta)
 K['regroup'][k]=stand@V((cos(t),sin(t),z)).normalized()
K['regroup']['brick']=directions['house'].slerp(directions['boat'],.5)
directions.update({k:V(K['regroup'][k]) for k in ('size','age','speed')})
directions.update({k:V(K['final_rays'][k]) for k in ['water','glass']})
assert (directions['house']-N).length<1.e-5
def factor(t,a,b):
 # Land both boundaries on exact frames before interpolating.
 return 0 if F(t)<=F(a) else (1 if F(t)>=F(b) else ease(t,a,b))
def idx(t):
 return min(end,F(t))
def sample(t0,t1,step=2):
 return [time(f)for f in list(range(F(t0),min(end,F(t1)),step))+[min(end,F(t1))]]
def motion(o,data):
 path(o,'location',data,'LINEAR')
def blend(v,w,g):
 return v.slerp(w,max(0,min(1,g))).normalized()
# The first grouping answers the question about building materials.
# Brick then leaves its two neighbors to join other things people make.
cuts={'wood':(68.28,69.96),'stone':(68.46,70.81),'brick':(68.27,69.99),
      'size':(66.35,68.23),'age':(66.56,68.46),'speed':(66.8,68.68),
      'patrol':(75.37,77.01),'sport':(75.7,77.75),'transport':(76.43,78.27)}
grow={'size':60.75,'age':62.47,'speed':64.08,'glass':79.84,'water':80.22}
first_brick=blend(V(K['regroup']['wood']),V(K['regroup']['stone']),.5)
def arc_to(k,v,d,u,t):
 # Carry the arrow around the hub in depth, leaving its length unchanged.
 w=blend(v,d,u)
 if 0<u<1 and k in ('stone','transport','sport'):
  q=samples[idx(t)][1]
  guide={'stone':(.0,.69,0.),'transport':(.03,-.42,0.),'sport':(.52,-.09,0.),'speed':(.42,-.03,0.)}[k]
  w=(w+(q@V(guide))*(sin(pi*u)**1.4)).normalized()
 return w
def heading(k,t):
 v=directions[k]
 if k in ('water','glass'):
  return blend(V(K['regroup'][k]),v,ease(t,80,85.83))
 if k in cuts:
  a,b=cuts[k]
  target=V(K['regroup'][k])
  v=arc_to(k,v,first_brick if k=='brick' else target,ease(t,a,b),t)
  if k=='brick' and t>71.87:
   # A continuous swing via the upper half of the diagram.
   g=ease(t,71.87,73.98)
   if g<1:
    control=samples[idx(t)][1]@V((-.06,.97,.23)).normalized()
    v=blend(blend(v,control,g),blend(control,target,g),g)
   else:v=target
  v=blend(v,V(K['final_rays'][k]),ease(t,79.93,85.83))
 return v
def origin(k):return house if k in ideas else b0
def place(k,t):
 a,b=K['copy_times'][k]
 return base.copy() if F(t)>=F(b) else origin(k).lerp(base,factor(t,a,b))
def length_fraction(k,t,a,b):
 # The lens is still widening at arrival. Keep a small growth rate through
 # the final pixels instead of easing to zero too early on screen.
 u=factor(t,a,b);left=F(b)-F(t)
 elapsed=F(t)-F(a)
 if k in ("wood","stone","transport") and 0<elapsed<9:
  return factor(time(F(a)+9),a,b)*elapsed/9
 if k in ('wood','stone','sport','transport') and 0 < left <= 15:
  return 1-(1-factor(time(F(b)-16),a,b))*left/16
 return u
def shortstep(k,t):
 # Keep the small steps legible at the wide scale. Each dilation is about
 # its own local origin and leaves its measured world bearing unchanged.
 if k in ideas:return interp(dev[k].length,{'wood':.243,'brick':.299,'stone':.288}[k],ease(t,34.46,38.69))
 return interp(dev[k].length,.279,ease(t,45.03,46.98))
def full(k,t):
 if k=='boat':return b0
 if k=='house':return house
 if k in grow:
  a=grow[k];length=R*(.006+.994*ease(t,a-.087,a+.77))
  return base+heading(k,t)*length
 a,b=K['copy_times'][k];return place(k,t)+heading(k,t)*interp(shortstep(k,a),R,length_fraction(k,t,a,b))
def loc2(k,t,dx,dy):
 x,y=screen(full(k,t),t);return (x+dx,y+dy)
def tag(k,dx,dy,a,b,caption=None,h=27,col=None,title=None):
 label(title or k+' '+str(a),caption or k,lambda t:loc2(k,t,dx,dy),h,col or mix(palette[k],ink,.28),a,b,enter=.30,leave=.28)
def focuslight(tip,k,a,b=.94):
 dot('Focus | '+k+' '+str(a),tip,palette[k],[(a-.28,.005),(a,.045),(a+b*.56,.022),(a+b,.008)],[(a-.28,0),(a,.27),(a+b,0)])
# Alias the inherited fixed tips. Depth is physical perspective, including arrow thickness.
main={'boat':bo,'house':plane};arrows={}
arrows['house']=arrow('House mean',far,plane,gold,[(0,.00034,.00096,.003),(29.25,.00034,.00096,.003),(31,.00066,.0021,.007),(33,.0026,.009,.033),(36,.0052,.022,.067),(39,.0065,.028,.086),(48,.0077,.033,.098),(55,.0082,.036,.106),(60,.0094,.036,.103)],[(0,1),(7.15,1),(7.57,0),(28.85,0),(31.25,1),(87.4,1)])
arrows['boat']=arrow('Boats',far,bo,milk,[(34,.0048,.018,.065),(39,.0063,.027,.084),(45,.0077,.032,.091),(55,.0082,.036,.106),(60,.0094,.036,.103)],[(34.6,0),(35.78,1),(39,.94),(40.4,.27),(44.45,.27),(45.88,1),(47,1),(87.4,1)])
# The lit point is shared by every vector.
dot('One common origin',far,ink,[(34,.012),(38,.021),(45,.024),(54.82,.024),(55.72,.034),(57.51,.024),(87.4,.024)],[(34.2,0),(35.24,1),(87.4,1)])
for j in range(5):
 dot('Origin light '+str(j),far,bronze,[(34,.01),(38,.026+.013*j),(60,.031+.015*j),(61.91,.044+.023*j),(63,.031+.015*j),(87.4,.031+.015*j)],[(34.5,0),(36,.125/(j+1)),(54.5,.125/(j+1)),(55.63,.29/(j+1)),(57.84,.125/(j+1)),(87.30,K["glow_alpha"][j])])
# A single glint follows the unbroken house direction all the way out.
spark=point('Follow | house',house)
motion(spark,[(t,house.lerp(base,ease(t,32.96,35.36)))for t in sample(32.96,35.36)])
dot('Return glint',spark,ink,[(32.95,.0043),(35.37,.013)],[(32.92,0),(33.17,.95),(35.36,1),(35.57,0)])
tag('house',-112,-10,35.12,35.90)
tag('boat',73,4,35.28,35.90,'boats')
flash('House and boat | shared',far,ink,.020,35.49,.80)
exec((P/'comparison07.py').read_text())
# A complete local displacement persists while its second instance travels.
def projection(k,a,b):
 col=palette[k];o=origin(k);root=plane if k in ideas else bo
 t0={'wood':37.18,'brick':37.57,'stone':37.97,'house':46.95,'patrol':49.54,'sport':51.04,'transport':51.76}[k]
 finish=45.18 if k in ideas else (49.46 if k=='house' else 54.83)
 step=point('Tip | small '+k,o)
 motion(step,[(t,o+directions[k]*shortstep(k,t))for t in sample(t0-.52,max(t0+.85,a))])
 dim=[(t0-.38,.0023,.008,.025),(t0+.32,.0057,.018,.052),(a+.45,.0066,.020,.056)]
 arrow('Local • '+k,root,step,col,dim,[(t0-.33,0),(t0+.16,1),(finish-.67,1),(finish,0)])
 tail=point('Travel | '+k,o);tip=point('Carried tip | '+k,o)
 motion(tail,[(t,place(k,t))for t in sample(a,b,1)])
 def p(t):
  if k=='house':return place(k,t)+N*interp(shortstep(k,a),R,factor(t,a,b))
  return full(k,t)
 motion(tip,[(t,p(t))for t in sample(a,b,1)]+([]if k=='house'else [(t,p(t))for t in sample(cuts[k][0]-.1,86)]))
 dim=[(a,.0066,.020,.056),(b,.0094,.036,.103)]
 windows=[(a-.035,0),(a+.15,1),(b,.99),(b+.34,0)] if k=='house' else [(a-.035,0),(a+.15,1),(87.4,1)]
 pair=arrow('Copy • '+k,tail,tip,col,dim,windows)
 if k!='house':main[k]=tip;arrows[k]=pair
 # A short dotted line traces the moving head rather than a second origin.
 trail_a=point('Trace start | '+k,p(a));trail_b=tip
 G._line('Travel trace | '+k,trail_a,trail_b,sc,group('07 • Projection'),(7,8,0),G._axis_material(),col,[(F(a+.02),0),(F(a+.33),.38),(F(b-.13),.38),(F(b+.45),0)],pixels=1.5)
 # Local step → moving copy → settled step. A point of light on the
 # head makes the moving instance distinct from its stationary source.
 flash('Depart '+k,step,col,.020,a-.055,.65)
 dot('Carried light '+k,tip,mix(col,ink,.42),[(a,.002),(a+.32,.023),(b-.14,.026),(b+.14,.004)],[(a,0),(a+.31,.75),(b-.16,.72),(b+.14,0)])
 aura('Carried halo '+k,tip,col,.061,a+.035,b+.19,.65)
 focuslight(main[k],k,b)
 if k=='patrol':
  aura('Find the step',step,palette[k],.054,49.38,50.24,.91)
 if k in ideas:
  flash('Step '+k,step,col,.019,t0+.23,.62)
for k,(a,b)in K['copy_times'].items():projection(k,a,b)
# Names are offset from the measured vector tips. No connector graphics.
for k,dx,dy in [('wood',-85,4),('brick',83,1),('stone',-82,-13)]:
 def sm(t):
  if k=='brick' and t>=K['copy_times'][k][0]:return loc2(k,t,dx,dy)
  if k=='wood' and t>=K['copy_times'][k][0]:return loc2(k,t,dx,dy)
  if k=='stone' and t>=K['copy_times'][k][0]:
   u=ease(t,40.79,41.73)
   return loc2(k,t,interp(dx,-12,u),interp(dy,-49,u))
  u,v=screen(house+directions[k]*shortstep(k,t),t)
  return u+dx,v+dy
 label('step '+k,k,sm,24,mix(palette[k],ink,.32),{'wood':37.38,'brick':37.77,'stone':38.30}[k],{'wood':46.33,'brick':41.74,'stone':46.32}[k])
tag('brick',87,7,42.57,46.19)
# The full-size boats stay at the original R6 tips in source space. A uniform
# scaling of the tiny local differences opens the spread for the short recap.
for n,v in boats.items():
 p=point('Boat | '+n,b0+v)
 g=next(k for k,ns in spec['groups'].items() if n in ns)
 i=list(spec['groups']).index(g)
 cc=spec['group_colors'][i]
 # Keep the fleet near its tip without drawing a second map over the concept labels.
 motion(p,[(t,b0+v*interp(.35,4.25,ease(t,45.03,46.72)*(1-ease(t,53.68,54.85))))for t in sample(45.03,57.77,3)])
 arrow('Fleet • '+n,bo,p,cc,[(45.05,.0011,.003,.006),(46.64,.0033,.011,.029),(54.26,.0033,.011,.029),(54.85,.001,.003,.005)],[(45.05,0),(46.44,.72),(53.67,.66),(54.82,0)])
tag('boat',-170,-14,46.42,47.50,'boatness')
tag('house',-86,15,48.52,50.37)
tag('patrol',-18,44,51.62,59.34)
tag('sport',74,0,53.12,59.33)
tag('transport',-121,-9,53.86,59.33)
# Bring forward the original wire drawings on their respective cue.
def cameo(n,center,a,b,width,col):
 parts=[ob(n+' | '+p)for p in ('rim','line','gold','detail')]
 sc.view_layers[0].update()
 bb=[V(v) for v in parts[0].bound_box];size0=max(v.x for v in bb)-min(v.x for v in bb);k=width/size0
 root=empty('Fleet drawing | '+n,g='05 • Wire fleet');root.parent=cam
 points=[];rotations=[];scales=[]
 for t in sample(a-.42,b):
  px=.000013
  lens=samples[idx(t)][2];u,v=center
  points.append((F(t),((u-640)*px,(360-v)*px,-1280*lens/36*px)))
  scales.append((F(t),(k*px*(.74+.26*ease(t,a-.42,a))*(1-.06*ease(t,b-.34,b)),)*3))
  rotations.append((F(t),rot('Y',interp(-12,10,ease(t,a-.42,b)))))
 root.rotation_mode='QUATERNION';vec(root,'location',points);vec(root,'scale',scales);vec(root,'rotation_quaternion',rotations)
 for z in parts:
  solid(z,(*((1,.62,.2) if z.name.endswith('gold')else col),1));z.parent=root;z.location=-sum(bb,V())/8
  fade(z,[(a-.42,0),(a,.97),(b-.33,.94),(b,0)])
 label(n+' hull',n,(center[0],center[1]+117),27,col,a,b)
cameo('houseboat',(1036,171),46.95,49.16,282,(.43,.97,.8))
cameo('cutter',(1036,171),49.56,51.92,276,(.5,.81,1))
# Allow the last cue to settle before growing size, age, and speed.
for k in ('boat','house','wood','brick','stone','patrol','sport','transport'):
 levels=[(44.3,1),(45.72,.32),(53.92,.32),(54.72,.60)] if k in ideas else [(54,1)]
 levels.extend([(55.37,.55 if k in ('house','boat') else 1),(59.24,.55 if k in ('house','boat') else 1),(62.33,.34),(65.92,.38)])
 for z in arrows[k]:z['attention']=json.dumps(levels)
for k,a in grow.items():
 p=point('Tip | '+k,base)
 motion(p,[(t,full(k,t))for t in sample(a-.09,86,1)])
 vis=1 if k in cuts else .52
 pair=arrow('Concept • '+k,far,p,palette[k],[(a-.09,.0001,.00018,.001),(a+.19,.0038,.014,.042),(a+.77,.0094,.036,.103)],[(a-.1,0),(a+.17,vis),(87.4,vis)])
 main[k]=p;arrows[k]=pair
for k,(dx,dy)in zip(('size','age','speed'),[(12,-42),(64,-21),(85,-2)]):
 tag(k,dx,dy,grow[k]+.73,66.75)
exec((P/'families07.py').read_text())
