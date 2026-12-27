from PIL import Image;import numpy as np
R='origin-grid/build-final/review-B040/'
L=lambda p:np.asarray(Image.open(p).convert('L')).astype(float)
new=L('origin-grid/build-final/B040-exposure-v3.png');film=L(R+'u4v3-f697.png');old=L('unit5-ravi-v2/photos/B040-exposure-v2.png')
# find horizontal line rows: rows where (I - mean of row-2,row+2) is positive across many columns in dark right area x 1110-1270
for nm,I in (('new',new),('film',film)):
  c=I[1:-1]-(I[:-2]+I[2:])/2
  sc=c[:,1110:1180].mean(1)
  rows=[int(r+1) for r in np.argsort(-sc)[:12]]
  print(nm,'candidate rows',sorted(rows))
def prof(I,y,xs):
  c=I[y]-(I[y-2]+I[y+2])/2
  return [round(float(np.median(c[x:x+10])),1) for x in xs]
xs=list(range(0,1280,40))
print('x     ',xs)
for y in sorted(set([int(r) for r in []])): pass
def lc(I,y):
  best=None
  for yy in (y-1,y,y+1):
    c=I[yy]-(I[yy-3]+I[yy+3])/2
    best=c if best is None else np.maximum(best,c)
  return best
for y in (345,352,360,368,377,388,399,412):
  for nm,I in (('new',new),('film',film)):
    c=lc(I,y); print(f'y{y} {nm:4s}',' '.join(f'{np.median(c[x:x+8]):4.0f}' for x in xs))
print('--- fine right edge x1200..1279 step 8, and left x0..200 step 8 (new only)')
xr=list(range(1200,1280,8)); xl=list(range(0,208,8))
for y in (345,352,360,368,377,388,399,412):
  c=lc(new,y)
  print(f'y{y} R',' '.join(f'{np.median(c[x:x+8]):3.0f}' for x in xr),' | L',' '.join(f'{np.median(c[x:x+8]):3.0f}' for x in xl))
print('--- |new-film| (RGB max) fine, left x0..200 step 8; rows where film has no line there')
import numpy as np
N=np.asarray(Image.open('origin-grid/build-final/B040-exposure-v3.png').convert('RGB')).astype(int);F=np.asarray(Image.open(R+'u4v3-f697.png').convert('RGB')).astype(int)
D=abs(N-F).max(2)
for y in (345,352,360,368,377,388,399,412):
  d=np.max(D[y-1:y+2],0)
  print(f'y{y} L',' '.join(f'{np.median(d[x:x+8]):3.0f}' for x in xl),' | R',' '.join(f'{np.median(d[x:x+8]):3.0f}' for x in xr))
