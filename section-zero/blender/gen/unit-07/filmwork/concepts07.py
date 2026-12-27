"""Preserve directions while the copies travel to their shared origin."""
from random import Random
K=orbitdata
def normalize(z):return z.normalized()
def avg(vecs):return sum(vecs,V())/len(vecs)
b0=V(hub['active']['boat']['tip']);bo=point('Tip | boat',b0)
boats={k:V(p)-b0 for k,p in hub['boat_examples'].items()}
dev={**centers,'house':boats['houseboat'],'patrol':boats['cutter'],'sport':avg([boats[n] for n in spec['groups']['sport']]),'transport':boats['carrack']}
directions={k:v.normalized()for k,v in dev.items()};directions['boat']=(b0-base).normalized()
directions.update({k:V(v)for k,v in K['introduce'].items()})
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
cuts={'wood':(68.52,70.2),'stone':(68.52,70.2),'brick':(70.54,72.41),'size':(72.97,74.56),'age':(73.2,74.95),'speed':(73.52,75.34),'patrol':(75.92,77.72),'sport':(76.18,78.11),'transport':(76.73,78.81)}
grow={'size':63.20,'age':63.82,'speed':64.33,'glass':67.67,'water':67.91}
def heading(k,t):
 v=directions[k]
 if k in ['water','glass']:
  return blend(V(K['regroup'][k]),v,ease(t,80,85.83))
 if k in cuts:
  a,b=cuts[k]
  v=blend(v,V(K['regroup'][k]),ease(t,a,b))
  v=blend(v,V(K['final_rays'][k]),ease(t,79.93,85.83))
 return v
def origin(k):return house if k in centers else b0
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
 if k in centers:return interp(dev[k].length,.244,ease(t,34.46,38.69))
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
def tag(k,dx,dy,a,b,caption=None,h=25,col=None,title=None):
 label(title or k+' '+str(a),caption or k,lambda t:loc2(k,t,dx,dy),h,col or mix(palette[k],ink,.28),a,b,enter=.30,leave=.28)
def focuslight(tip,k,a,b=.94):
 dot('Focus | '+k+' '+str(a),tip,palette[k],[(a-.28,.005),(a,.045),(a+b*.56,.022),(a+b,.008)],[(a-.28,0),(a,.27),(a+b,0)])
# Alias the inherited fixed tips. Depth is physical perspective, including arrow thickness.
main={'boat':bo,'house':plane};arrows={}
arrows['house']=arrow('House mean',far,plane,gold,[(0,.00034,.00096,.003),(29.25,.00034,.00096,.003),(31,.00066,.0021,.007),(33,.0026,.009,.033),(36,.0052,.022,.067),(39,.0065,.028,.086),(48,.0077,.033,.098),(55,.0082,.036,.106),(60,.0094,.036,.103)],[(0,1),(15.82,1),(16.4,.26),(29,.26),(31.25,1),(87.4,1)])
arrows['boat']=arrow('Boats',far,bo,milk,[(34,.0048,.018,.065),(39,.0063,.027,.084),(45,.0077,.032,.091),(55,.0082,.036,.106),(60,.0094,.036,.103)],[(34.6,0),(35.78,1),(40,.94),(47,1),(87.4,1)])
# The lit point is shared by every vector.
dot('One common origin',far,ink,[(34,.012),(38,.021),(45,.024),(61.4,.024),(61.99,.038),(62.86,.024),(87.4,.024)],[(34.2,0),(35.24,1),(87.4,1)])
for j in range(5):
 dot('Origin light '+str(j),far,bronze,[(34,.01),(38,.026+.013*j),(60,.031+.015*j),(61.91,.044+.023*j),(63,.031+.015*j),(87.4,.031+.015*j)],[(34.5,0),(36,.125/(j+1)),(61.3,.125/(j+1)),(61.96,.39/(j+1)),(62.81,.125/(j+1)),(87.4,.13/(j+1))])
# A single glint follows the unbroken house direction all the way out.
spark=point('Follow | house',house)
motion(spark,[(t,house.lerp(base,ease(t,32.96,35.36)))for t in sample(32.96,35.36)])
dot('Return glint',spark,ink,[(32.95,.0043),(35.37,.013)],[(32.92,0),(33.17,.95),(35.36,1),(35.57,0)])
tag('house',-112,-10,35.12,36.6)
tag('boat',62,7,36,40.2,'boats')
# A complete local displacement persists while its second instance travels.
def projection(k,a,b):
 col=palette[k];o=origin(k);root=plane if k in centers else bo
 t0={'wood':36.48,'brick':36.86,'stone':37.17,'house':46.71,'patrol':49.24,'sport':50.23,'transport':50.99}[k]
 finish=45.18 if k in centers else (49.88 if k=='house' else 55.55)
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
 focuslight(main[k],k,b)
for k,(a,b)in K['copy_times'].items():projection(k,a,b)
# Names are offset from the measured vector tips. No connector graphics.
for k,dx,dy in [('wood',-63,15),('brick',78,5),('stone',-6,-34)]:
 def sm(t):
  u,v=screen(house+directions[k]*shortstep(k,t),t)
  return u+dx,v+dy
 label('step '+k,k,sm,21,mix(palette[k],ink,.32),{'wood':36.93,'brick':37.26,'stone':37.63}[k],39.73)
tag('wood',68,-4,42.61,46.33)
tag('brick',62,-6,43.38,46.45)
tag('stone',-65,-11,44.07,46.32)
# The full-size boats stay at the original R6 tips in source space. A uniform
# scaling of the tiny local differences opens the spread for the short recap.
for n,v in boats.items():
 p=point('Boat | '+n,b0+v)
 g=next(k for k,ns in spec['groups'].items() if n in ns)
 i=list(spec['groups']).index(g)
 cc=spec['group_colors'][i]
 # Keep the fleet near its tip without drawing a second map over the concept labels.
 motion(p,[(t,b0+v*interp(.35,4.25,ease(t,45.03,46.72)*(1-ease(t,54.34,57.75))))for t in sample(45.03,57.77,3)])
 arrow('Fleet • '+n,bo,p,cc,[(45.05,.0011,.003,.006),(46.64,.0033,.011,.029),(54.26,.0033,.011,.029),(57.72,.001,.003,.005)],[(45.05,0),(46.44,.72),(54.08,.66),(57.41,0)])
tag('boat',-126,-6,46.18,47.33,'boats')
tag('house',-42,40,49.06,51.92)
tag('patrol',-24,37,51.15,56.79)
tag('sport',63,0,52.75,56.79)
tag('transport',-89,-7,53.58,56.79)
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
  scales.append((F(t),(k*px*(.08+.92*ease(t,a-.42,a))*(1-.06*ease(t,b-.34,b)),)*3))
  rotations.append((F(t),rot('Y',interp(-12,10,ease(t,a-.42,b)))))
 root.rotation_mode='QUATERNION';vec(root,'location',points);vec(root,'scale',scales);vec(root,'rotation_quaternion',rotations)
 for z in parts:
  solid(z,(*((1,.62,.2) if z.name.endswith('gold')else col),1));z.parent=root;z.location=-sum(bb,V())/8
  fade(z,[(a-.42,0),(a,.97),(b-.33,.94),(b,0)])
 label(n+' hull',n,(center[0],center[1]+85),22,col,a,b)
cameo('houseboat',(218,139),47.58,49.62,194,(.43,.97,.8))
cameo('cutter',(218,139),49.99,51.88,194,(.5,.81,1))
tag('boat',-78,0,59.98,62.92,'boats')
tag('house',-71,0,60.61,62.92)
for k,a in grow.items():
 p=point('Tip | '+k,base)
 motion(p,[(t,full(k,t))for t in sample(a-.09,86,2)])
 vis=1 if k in cuts else .52
 pair=arrow('Concept • '+k,far,p,palette[k],[(a-.09,.0001,.00018,.001),(a+.19,.0038,.014,.042),(a+.77,.0094,.036,.103)],[(a-.1,0),(a+.17,vis),(87.4,vis)])
 main[k]=p;arrows[k]=pair
for k,(dx,dy)in zip(('size','age','speed'),[(-55,-8),(54,0),(69,-6)]):
 tag(k,dx,dy,grow[k]+.62,67.48)
exec((P/'families07.py').read_text())
