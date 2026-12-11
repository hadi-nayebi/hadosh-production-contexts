import sys,glob,re
from PIL import Image,ImageDraw
a,b,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
fs=sorted(glob.glob('frames/*.png'),key=lambda p:int(re.findall(r'(\d+)',p.split('/')[-1])[-1]))
fs=[p for p in fs if a*30<=int(re.findall(r'(\d+)',p.split('/')[-1])[-1])<b*30]
W,H=412,232;cols=4;rows=(len(fs)+cols-1)//cols
S=Image.new('RGB',(W*cols,(H+16)*rows),'black');d=ImageDraw.Draw(S)
for i,p in enumerate(fs):
  im=Image.open(p).convert('RGB').resize((W,H));x,y=(i%cols)*W,(i//cols)*(H+16)
  S.paste(im,(x,y+16));f=int(re.findall(r'(\d+)',p.split('/')[-1])[-1]);d.text((x+4,y+2),f"{f/30:.0f}s f{f}",fill='yellow')
S.save(out,quality=80)
