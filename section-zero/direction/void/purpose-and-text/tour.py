"""Local housing/bridge specimens and compositional token diagrams."""
import numpy as np,math
from purpose_scene import label,e,textasset,paste
def local(im,kind,p,t,weight,line,arrow,circle):
 if weight<.01:return
 labels=(['cottage','townhouse','farmhouse'],['footbridge','covered bridge','viaduct'])[kind]
 specs=(['105 m²  ·  built 1968','150 m²  ·  built 2011','111 m²  ·  built 1971'],['18 m  ·  2016  ·  1 span','42 m  ·  1897  ·  2 spans','120 m  ·  1932  ·  6 spans'])[kind]
 c=np.array([158,200,219] if not kind else [187,180,132]);origin=p+np.array([0.,25.])
 shift=.12*np.sin(t*.65)
 def iso(q):x,y,z=q;return np.array([x+.42*y,-z+.26*y-shift*x])
 for j,(dx,dy) in enumerate([(-310,-40),(0,-100),(315,12)]):
  tip=origin+np.array([dx,dy])*weight
  if kind==0:
   size,year,coast=[(105,1968,1),(150,2011,24),(111,1971,68)][j]
   angle=1.24*e(t,80.15,83.35)
   x=(size-117)*3.6;y=(2026-year-53)*1.55
   z=(coast-33)*9.25
   point=origin+weight*np.array([x*math.cos(angle)+z*math.sin(angle),y-(size-110)*1.35+z*.08*math.sin(angle)])
   arrow(im,origin,point,c*.90*weight,4)
   circle(im,point,3,c*weight)
   line(im,point,tip,c*.47*weight,1)
  else:arrow(im,origin,tip,c*.82*weight,4)
  center=tip+[0,-12]
  def wire(path):
   v=[center+iso(q)*weight for q in path]
   for a,b in zip(v,v[1:]):line(im,a,b,c*weight,2)
  if not kind:
   hw=[45,31,60][j];h=[30,65,47][j];dep=27
   for side in [-dep,dep]:
    wire([(-hw,side,0),(-hw,side,h),(0,side,h+23),(hw,side,h),(hw,side,0),(-hw,side,0)])
    for k in range([1,3,2][j]):
     for x in [-hw*.53,hw*.23]:
      z=6+k*(h/[1,3,2][j]);wire([(x,side,z),(x,side,z+10),(x+10,side,z+10),(x+10,side,z),(x,side,z)])
   for x,z in [(-hw,0),(hw,0),(-hw,h),(hw,h),(0,h+23)]:wire([(x,-dep,z),(x,dep,z)])
  else:
   hw=[51,65,90][j];spans=[1,2,6][j];dep=12
   for y in [-dep,dep]:
    wire([(-hw,y,18),(hw,y,18),(hw,y,26),(-hw,y,26),(-hw,y,18)])
    for x in np.linspace(-hw,hw,spans+1):wire([(x,y,24),(x,y,-6)])
    for a,b in zip(np.linspace(-hw,hw,spans+1)[:-1],np.linspace(-hw,hw,spans+1)[1:]):
     if j==2:wire([(a+(b-a)*q,y,4+12*math.sin(math.pi*q)) for q in np.linspace(0,1,10)])
     else:wire([(a,y,25),((a+b)/2,y,40),(b,y,25)])
    if j==1:wire([(-hw,y,42),(hw,y,42)])
   for x in np.linspace(-hw,hw,spans+1):wire([(x,-dep,26),(x,dep,26)])
  label(im,labels[j],tip+[0,5],weight,sz=26,center=True)
  label(im,specs[j],tip+[0,39],weight,(184,200,196),19,center=True)
  if not kind:
   dist=[1,24,68][j];opacity=weight*e(t,80.15,82.0)
   label(im,f'{dist} km from coast',tip+[0,65],opacity,(142,205,225),21,center=True)
 label(im,'houses' if not kind else 'bridges',p+[0,136],weight,(222,209,185),33,center=True)
 label(im,'examples in our map',p+[0,179],weight,(148,169,163),17,center=True)
def tokens(im,t,opacity,line,arrow,circle):
 if opacity<.001:return
 # cl100k_base verified token IDs: 1820, 7434, 315, 15688, 2136; final house token 3838.
 from PIL import ImageFont
 from purpose_scene import fontfile
 house=e(t,110.4,111.45);split=e(t,103,105.3)
 def row(words,alpha,angle):
  f=ImageFont.truetype(fontfile,42)
  widths=[f.getlength(w) for w in words]
  total=sum(widths)+split*13*(len(words)-1);x=640-total/2;cy=271
  for j,(w,width) in enumerate(zip(words,widths)):
   # Preserve whitespace within tokens; boat + ness touch until separation.
   label(im,w,(x,cy),opacity*alpha,sz=42)
   tip=x+width*.52;ang=[-25,48,15,-42,59][j]
   if w.strip()=='house':ang=-67
   a=np.array([tip-8,cy+76]);d=np.array([24*np.cos(np.deg2rad(ang)),24*np.sin(np.deg2rad(ang))])
   strength=alpha*opacity*split
   if strength>.02:
    c=np.array([180,173,150])*strength;circle(im,a,3,c);arrow(im,a,a+d,c,3)
   x+=width+split*13
  g=e(t,106.3,108.45)*alpha*opacity
  if g:
   left=640-total/2;right=640+total/2
   col=np.array([155,146,150])*g
   for a,b in [((left,393),(left,405)),((left,405),(right,405)),((right,405),(right,393)),((640,405),(640,418))]:line(im,np.array(a),np.array(b),col,1)
   a=np.array([620.,469]);d=np.array([42*math.cos(angle),42*math.sin(angle)])
   hue=np.array([129,186,218] if words[-1]==' house' else [204,133,221])*g
   circle(im,a,4,hue);arrow(im,a,a+d,hue,5)
 # Crossfade the complete layout once; both rows retain the three opening tokens.
 if house<=0:row(['the',' concept',' of',' boat','ness'],1,-.12)
 elif house>=1:row(['the',' concept',' of',' house'],1,-1.04)
 else:
  import cv2
  left=im.copy();row(['the',' concept',' of',' boat','ness'],1,-.12);a=im.copy();im[:]=left
  row(['the',' concept',' of',' house'],1,-1.04);cv2.addWeighted(a,1-house,im,house,0,im)
