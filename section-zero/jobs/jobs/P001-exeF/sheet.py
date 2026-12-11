import sys,glob,os
from PIL import Image, ImageDraw
d,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
crop=tuple(map(int,sys.argv[5].split(','))) if len(sys.argv)>5 else None
fs=[f for f in sorted(glob.glob(d+'/*.png')) if a<=int(os.path.basename(f)[:5])<=b]
W,H=(320,180) if not crop else (int((crop[2]-crop[0])*0.5),int((crop[3]-crop[1])*0.5))
cols=6
im=Image.new('RGB',(W*cols,H*((len(fs)+cols-1)//cols)),'black')
for i,f in enumerate(fs):
  t=Image.open(f).convert('RGB')
  if crop: t=t.crop(crop)
  t=t.resize((W,H)); dr=ImageDraw.Draw(t); n=int(os.path.basename(f)[:5]); dr.text((4,4),f'{n} {n/30:.3f}',fill='yellow')
  im.paste(t,((i%cols)*W,(i//cols)*H))
im.save(out,quality=85)
