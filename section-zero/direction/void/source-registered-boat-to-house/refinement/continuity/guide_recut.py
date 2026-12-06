"""Build an encoded-frame contact sheet and the full-clock continuity review."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

D=Path(__file__).resolve().parent
PLAN=json.loads((D/'timeline.json').read_text())
for name in ('Regular','Bold'):
    pdfmetrics.registerFont(TTFont(name,f'/usr/share/fonts/truetype/noto/NotoSans-{name}.ttf'))

def fmt(t):
    ms=round(t*1000)
    return f"{ms//60000}:{ms//1000%60:02}.{ms%1000:03}"

def draw_page(c, title, subtitle, n):
    c.setFillColor(colors.HexColor('#243930')); c.setFont('Bold',26)
    c.drawString(42,562,title)
    c.setFont('Regular',10); c.setFillColor(colors.HexColor('#4c6256'))
    c.drawString(42,537,subtitle)
    c.setStrokeColor(colors.HexColor('#c8d3c1'))
    c.line(42,32,750,32)
    c.setFont('Bold',8); c.drawString(42,19,'HADOSH ACADEMY   /   SECTION ZERO')
    c.drawRightString(750,19,str(n))

def frame(path, output, t):
    subprocess.run(['ffmpeg','-v','error','-nostdin','-ss',str(t),'-i',str(path),
                    '-frames:v','1','-vf','scale=736:414','-y',str(output)],check=True)

def page(c,media,tmp,shots):
    for i,(label,b,at) in enumerate(shots):
        t=8029/30+PLAN[str(b)]['offset']+at
        p=tmp/f'{b}-{at}.jpg'
        frame(media,p,t)
        x=42+(i%2)*364
        y=305-(i//2)*222
        c.drawImage(ImageReader(p),x,y,width=344,height=193.5)
        c.setFillColor(colors.HexColor('#243930')); c.setFont('Bold',10)
        c.drawString(x,y-15,f'{fmt(t+9137/30)}  {label}')

def build(media,out):
    c=Canvas(str(out),pagesize=landscape(letter))
    c.setTitle('Section Zero | Direction continuity review')
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        draw_page(c,'From the atlas to the text calculator','Follow the established diagram into one English ray, then carry the same crossing forward.',1)
        page(c,media,tmp,[('The original language atlas',74,.3),('The English direction next to the definition',75,2.3),
                        ('Two phrases feed one crossing',82,4.2),('The crossing becomes part of a paragraph',84,8.7)])
        c.showPage()
        draw_page(c,'From the book back to the map','The old concept chart supplies the recap and stays on the CRT through the workshop return.',2)
        page(c,media,tmp,[('The three journeys become a bound book',86,8.3),('Wood contributes where the neighborhoods meet',188,8.3),
                        ('The visible directions are a small sample',90,7.2),('The room and river share one opening',93,3.1)])
        c.showPage()
    c.save()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('media',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    build(args.media,args.out)
