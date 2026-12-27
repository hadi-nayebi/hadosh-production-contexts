from PIL import Image,ImageDraw
import subprocess,os
P='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
frames=[(150,'photo 01 f150'),(640,'photo 02 f640'),(1440,'shimmer f1440'),(1685,'bend f1685'),(800,'axis pills f800'),(2850,'pause f2850'),(3095,'end f3095')]
os.makedirs(P+'finalprep/stripframes',exist_ok=True)
tiles=[]
for f,label in frames:
    out=f'{P}finalprep/stripframes/f{f}.png'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-i',P+'deliver/Unit-05-Ravi-v2.mp4','-vf',f"select='eq(n\\,{f-1})'",'-vframes','1','-y',out],check=True)
    im=Image.open(out).convert('RGB').resize((400,225))
    tile=Image.new('RGB',(400,245),(20,20,20)); tile.paste(im,(0,20))
    ImageDraw.Draw(tile).text((6,4),label,fill=(255,255,255))
    tiles.append(tile)
cols=2; rows=(len(tiles)+cols-1)//cols
sheet=Image.new('RGB',(cols*400,rows*245),(20,20,20))
for i,t in enumerate(tiles): sheet.paste(t,((i%cols)*400,(i//cols)*245))
os.makedirs(P+'deliver',exist_ok=True)
sheet.save(P+'deliver/Unit-05-Ravi-v2-phone-strip.png')
print('strip',sheet.size)
