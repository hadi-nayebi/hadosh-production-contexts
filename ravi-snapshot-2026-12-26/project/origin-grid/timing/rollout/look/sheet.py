import sys,subprocess,tempfile,glob,os
from PIL import Image,ImageDraw
film,frames,out=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],sys.argv[3]
sel='+'.join('eq(n\\,%d)'%(f-1) for f in frames)
d=tempfile.mkdtemp()
r=subprocess.run(['nice','ffmpeg','-threads','1','-v','error','-i',film,'-vf',f'select={sel},scale=400:-1','-fps_mode','passthrough',d+'/%03d.png'],capture_output=True,text=True)
if r.stderr: print(r.stderr[:500])
ims=[Image.open(f).convert('RGB') for f in sorted(glob.glob(d+'/*.png'))]
c=Image.new('RGB',(1200,225*((len(ims)+2)//3)))
for k,(im,f) in enumerate(zip(ims,frames)):
    dr=ImageDraw.Draw(im);dr.text((5,5),'f%d'%f,fill=(255,255,0))
    c.paste(im,((k%3)*400,(k//3)*225))
c.save(out);print(out,len(ims))
