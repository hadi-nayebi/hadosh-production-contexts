import sys
from PIL import Image
out=sys.argv[1];ns=[int(x) for x in sys.argv[2:]]
c=Image.new('RGB',(1280,360*len(ns)))
for i,n in enumerate(ns):
  c.paste(Image.open(f'groundtruth/v1/p{n:02d}.jpg').resize((640,360)),(0,i*360));c.paste(Image.open(f'panels_v2/p{n:02d}.jpg').resize((640,360)),(640,i*360))
c.save(out)
