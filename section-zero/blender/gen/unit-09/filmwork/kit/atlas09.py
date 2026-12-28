"""Use the Unit 8 R7 atlas bearings at the language endpoints.
Thin the existing 11,520 registered positions for a miniature by taking
one stable sample of the original sphere08.tipdirs sequence.
"""
from space09 import *
def surface_points():
 cfg=spec['atlas']
 rng=random.Random(cfg['seed']); n=cfg['points']
 palette=cfg['palette'];phi=pi*(3-sqrt(5))
 for i in range(n):
  u=phi*i+rng.uniform(-.009,.009);v=math.asin(1-2*(i+.5)/n)
  d=sphere(u,v)
  c=round(3*sin(4*d.x+2*d.y)+1.5*sin(5*d.z-2*d.y)+sin(7*d.y)+.14*rng.gauss(0,1))%len(palette)
  q=rng.random()
  if (i*307+223)%cfg['stride']==(i//71)%cfg['stride']:yield d,c,q
def build():
 # The same miniature is instanced at each mean. Use the existing
 # ray material and per-object color to regulate its distance contrast.
 vs=[];fs=[]
 for d,c,q in surface_points():
  p=len(vs);r=(.023+q**3*.042)
  vs.extend([d+e*r for e in (X,Y,-X,-Y,Z,-Z)])
  for j in range(4):fs.extend([(p+j,p+(j+1)%4,p+4),(p+(j+1)%4,p+j,p+5)])
 m=bpy.data.meshes.new('R7 • Concept atlas • miniature')
 m.from_pydata(vs,[],fs);m.materials.append(ink);m.update()
 return m
