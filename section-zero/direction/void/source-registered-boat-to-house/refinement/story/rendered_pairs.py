import argparse
import json
from pathlib import Path

import cv2 as cv
from PIL import Image, ImageDraw

parser=argparse.ArgumentParser()
parser.add_argument('current',type=Path)
parser.add_argument('before',type=Path)
parser.add_argument('outdir',type=Path)
args=parser.parse_args()
args.outdir.mkdir(exist_ok=True)
clock=json.loads(args.current.with_suffix('.timing.json').read_text())
scenes=(
 ('Same meaning, familiar words',74,2.97,271.8),
 ('The answer stays covered',76,6.8,299.8),
 ('The phrase supplies a reference',82,6.8,341.18),
 ('The definition lands near it',84,5.2,355.6),
 ('The existing card changes purpose',85,7.05,365.7),
 ('The name follows the result',86,4.88,415.8),
 ('There is a reason to cross',89,-.27,401.7),
 ('The same crossing belongs to a book',91,5.8,419.6),
 ('Room for the book',93,5.75,438.0),
 ('The open window supplies context',96,4.5,462.4),
)
def picture(video,t,w):
    video.set(cv.CAP_PROP_POS_FRAMES,round(t*30))
    ok,im=video.read()
    assert ok, t
    return Image.fromarray(cv.cvtColor(cv.resize(im,(w,w*9//16),interpolation=cv.INTER_AREA),cv.COLOR_BGR2RGB))
def stamp(seconds):
    return f'{int(seconds)//60}:{seconds%60:06.3f}'

old=cv.VideoCapture(str(args.before))
new=cv.VideoCapture(str(args.current))
for j,(title,beat,local,previous) in enumerate(scenes,1):
    row=clock[str(beat)]
    when=local if local>=0 else row['seconds']+local
    now=8029/30+row['offset']+when
    for width in (360,640):
        a,b=picture(old,previous,width),picture(new,now,width)
        for take,pic in (('previous',a),('current',b)):
            pic.save(args.outdir/f'{j:02}-{take}-{width}.jpg',quality=92)
        if width==360:
            im=Image.new('RGB',(width*2+12,width*9//16+49),(17,23,24))
            draw=ImageDraw.Draw(im)
            draw.text((6,7),title,fill='#e7e0bb')
            im.paste(a,(0,25));im.paste(b,(width+12,25))
            y=26+width*9//16
            draw.text((6,y),f'Prior   {stamp(previous)}',fill='white')
            draw.text((width+16,y),f'Revised   {stamp(now)}  |  Beat {beat}',fill='white')
            im.save(args.outdir/f'{j:02}-pair.jpg',quality=92)
print(len(scenes),'comparisons at 360px and 640px, from decoded final files')
