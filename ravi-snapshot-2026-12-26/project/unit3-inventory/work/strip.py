import subprocess as sp, sys
from PIL import Image, ImageDraw
name=sys.argv[1]; F=[int(x) for x in sys.argv[2:]]
film='../../cut15-build/out/Direction-Units-01-06-Cut-15.mp4'
t0=(4104+min(F)-1)/30-0.5
base=int(round(t0*30))
sel='+'.join('eq(n,%d)'%(4104+f-1-base) for f in F)
sp.run(['ffmpeg','-v','error','-y','-ss','%.4f'%(base/30),'-i',film,'-t','%.2f'%((max(F)-min(F))/30+2),'-vf',"select='%s',scale=426:240"%sel,'-fps_mode','passthrough','stills/t%03d.jpg'],check=True)
ims=[Image.open('stills/t%03d.jpg'%(i+1)) for i in range(len(F))]
cols=4; rows=(len(F)+cols-1)//cols
g=Image.new('RGB',(426*cols,255*rows),'white'); d=ImageDraw.Draw(g)
for i,(f,im) in enumerate(zip(F,ims)):
    x,y=(i%cols)*426,(i//cols)*255; g.paste(im,(x,y+15)); d.text((x+3,y+1),'L%d %.2fs'%(f,(f-1)/30),fill='black')
g.save(name,quality=85)
