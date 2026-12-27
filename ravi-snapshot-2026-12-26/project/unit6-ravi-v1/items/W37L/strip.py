import subprocess as sp, numpy as np
from PIL import Image, ImageDraw
P='/home/hatch/workspace/projects/section-zero-blender/'; D=P+'unit6-ravi-v1/deliver/'
FILM=P+'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'
FR=[1912,1913,1914,1915,1916,1917,1919,1921]   # scene (Cut 16) numbering; v1 output = f+6
def get(path,idx):  # idx 0-based, exact via select
    ss=max(0,idx-30)
    r=sp.run(['ffmpeg','-v','error','-threads','1','-ss','%.6f'%(ss/30),'-i',path,'-vf','select=eq(n\\,%d)'%(idx-ss),'-fps_mode','passthrough','-vframes','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    return Image.frombytes('RGB',(1280,720),r)
rows=[('Cut 16',FILM,lambda f:13232+f-1),('v1 before (alpha = k)',D+'Unit-06-Ravi-v1-pre-leader.mp4',lambda f:f+5),('v1 now (alpha = k squared)',D+'Unit-06-Ravi-v1.mp4',lambda f:f+5)]
box=(220,60,620,160); w,h=(box[2]-box[0])*2//2*1,(box[3]-box[1])
cw,ch=400,100
img=Image.new('RGB',(cw*len(FR)+150,(ch+18)*3+20),'white'); d=ImageDraw.Draw(img)
for r,(lab,p,m) in enumerate(rows):
    d.text((4,20+r*(ch+18)+40),lab,fill='black')
    for i,f in enumerate(FR):
        c=get(p,m(f)).crop(box); img.paste(c,(150+i*cw,20+r*(ch+18)))
        if r==0: d.text((150+i*cw+4,4),'F%d (video %d)%s'%(f,f+6,' dot' if f==1913 else (' full on "house."' if f==1921 else '')),fill='black')
img.save(D+'strips/U6-37b-house-leader-fade.png')
ph=[get(D+'Unit-06-Ravi-v1.mp4',f+5).resize((640,360)) for f in (1914,1916,1921)]
im=Image.new('RGB',(640*3,360)); [im.paste(x,(640*i,0)) for i,x in enumerate(ph)]; im.save('../../review/evidence/U6-37b-house-leader-phone-640.png')
print('ok')
