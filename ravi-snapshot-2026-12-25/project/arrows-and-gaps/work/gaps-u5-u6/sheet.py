from PIL import Image,ImageDraw
import glob,sys
fs=sorted(glob.glob(sys.argv[1]),key=lambda f:float(f.split('_')[1][:-4]))
ims=[Image.open(f).resize((640,360)) for f in fs]
W=Image.new('RGB',(1280,360*((len(ims)+1)//2)),'black')
for k,(f,im) in enumerate(zip(fs,ims)):
  W.paste(im,((k%2)*640,(k//2)*360)); ImageDraw.Draw(W).text(((k%2)*640+8,(k//2)*360+8),f,fill='yellow')
W.save(sys.argv[2],quality=85)
