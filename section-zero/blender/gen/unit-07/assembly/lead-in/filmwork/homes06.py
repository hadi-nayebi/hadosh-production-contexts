"""A two-dimensional spread around the house direction. Only a two-axis landing. Floor area runs right, age runs up."""
from fleet import *

def install(far,H,dist,mean,orientation):
 right=orientation@V((1,0,0));up=orientation@V((0,1,0))
 assert abs(H.dot(right))<.0001
 sc.frame_set(2346)
 plane=empty('Hub | house map',FAR+H*dist)
 plane['planar_house_map']=True
 sc.view_layers[0].update()
 import statistics
 size=statistics.median(V(pair).length for pair in spec['home_spread'])
 G.occurrence(sc,plane,size,spec['house_grid'])
 plane.rotation_mode='QUATERNION';plane.rotation_quaternion=orientation
 ends=[]
 for i,(x,y) in enumerate(spec['home_spread']):
  key='House %02d'%i;home='Home %02d'%i
  tip=empty('Tip | '+home);tip.parent=far
  common=H*dist;delta=right*x+up*y
  start=2085;stop=2157
  vec(tip,'location',[(start,common+delta*.02),(stop,common+delta)])
  ends.append(delta)
  parts=[ob(home+' | '+part)for part in ('rim','line','detail','gold')]
  lit=tuple(parts[0].color[:3])+(1.,)
  hd=solid(ob(key+' • head'),lit);sh=solid(ob(key+' • shaft'),lit)
  neck=cap(hd,far,tip,[(2108,.00062,.007),(2200,.00124,.00325),(2346,.00104,.003)])
  shaft(sh,far,neck,[(2108,.00064),(2200,.000295),(2346,.000275)])
  for z in (sh,hd):
   visible(z,[(start+1,end)]);alpha(z,[(start,0),(start+48,.77),(2230,.87),(2268,.58),(2315,.8)])
  # Keep each drawn house next to its own tip while the cluster opens.
  mount=empty(home+' | building');mount.parent=tip
  mount.location=(delta.normalized()*.0072-up*(.0026 if i==3 else .0038))
  if i==0:mount.location=-right*.010-up*.008
  if i==2:mount.location=up*.009+right*.005
  mount.rotation_mode='QUATERNION';q=orientation
  mount.rotation_quaternion=q
  # The camera projects several shafts across the four inner drawing seats.
  # Open those drawings when all the passing rays have cleared them.
  a={3:2212,4:2219,7:2211,9:2219}.get(i,2150+2*(i%4))
  size=(.000120 if i==3 else .000147)*(1+.085*((i%4)-1))
  vec(mount,'scale',[(f,(size*t,)*3)for f,t in [(a,.82),(a+26,1)]])
  for p in parts:
   col=tuple(p.color[:3])+(1.,)
   solid(p,col);p.parent=mount;visible(p,[(a+1,end)]);alpha(p,[(a,0),(a+25,1)])
 assert sum(ends,V()).length<.000002
 sc.frame_set(1)
