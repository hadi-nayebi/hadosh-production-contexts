import sys,subprocess,tempfile,glob,json,textwrap
from PIL import Image,ImageDraw,ImageFont
beats=json.load(open(sys.argv[1])); out=sys.argv[2]
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
except: F=ImageFont.load_default()
tiles=[]
for b in beats:
    d=tempfile.mkdtemp()
    subprocess.run(['nice','ffmpeg','-threads','1','-v','error','-i',b['film'],'-vf','select=eq(n\\,%d),scale=400:-1'%(b['f']-1),'-frames:v','1',d+'/a.png'],check=True)
    im=Image.open(d+'/a.png').convert('RGB'); t=Image.new('RGB',(400,225+70),(18,18,18)); t.paste(im,(0,0))
    dr=ImageDraw.Draw(t); dr.text((5,4),'%s f%d'%(b['u'],b['f']),fill=(255,230,0),font=F)
    y=229
    for ln in textwrap.wrap(b['t'],56)[:4]: dr.text((5,y),ln,fill=(235,235,235),font=F); y+=16
    tiles.append(t)
c=Image.new('RGB',(1200,295*((len(tiles)+2)//3)),(0,0,0))
for i,t in enumerate(tiles): c.paste(t,((i%3)*400,(i//3)*295))
c.save(out); print(out,len(tiles))
