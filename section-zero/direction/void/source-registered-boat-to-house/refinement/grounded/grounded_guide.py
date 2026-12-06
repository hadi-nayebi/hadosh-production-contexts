"""Build the phone-readable review and exact findings from the two encoded films."""
import argparse
from html import escape
import json
from pathlib import Path
import re

import cv2 as cv
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT=Path(__file__).parent
parser=argparse.ArgumentParser()
parser.add_argument('render',type=Path)
parser.add_argument('previous',type=Path)
parser.add_argument('output',type=Path)
args=parser.parse_args()
timing=json.loads(args.render.with_suffix('.timing.json').read_text())
audit=ROOT.joinpath('audit.md').read_text()
findings=[[s.strip() for s in r.strip('|').split('|')] for r in audit.splitlines() if re.match(r'^\| D\d{2} \|',r)]
early=[[s.strip() for s in r.strip('|').split('|')] for r in ROOT.joinpath('early-review.md').read_text().splitlines() if re.match(r'^\| \d+[ab]? \|',r)]
assert len(findings)>=80 and len(early)>=36
W,H=792,612
M=38
PAPER=colors.HexColor('#f3f2eb')
INK=colors.HexColor('#162923')
ACCENT=colors.HexColor('#386154')
MUTED=colors.HexColor('#54695e')
WASH=colors.HexColor('#e7ede3')
FONT=Path('/usr/share/fonts/truetype/open-sans')
pdfmetrics.registerFont(TTFont('O',str(FONT/'OpenSans-Regular.ttf')))
pdfmetrics.registerFont(TTFont('OB',str(FONT/'OpenSans-Bold.ttf')))
pdf=canvas.Canvas(str(args.output),pagesize=(W,H),pageCompression=1)
pdf.setTitle('Section Zero — Direction story and grounded exit review')
pdf.setAuthor('Hadosh Academy')
page_num=0

def text(s,x,y,size=11,bold=False,color=INK):
    pdf.setFont('OB' if bold else 'O',size)
    pdf.setFillColor(color)
    pdf.drawString(x,y,s)

def paragraph(s,x,top,width,size=10.8,leading=14,color=INK):
    p=Paragraph(escape(s),ParagraphStyle('column',fontName='O',fontSize=size,leading=leading,textColor=color))
    _,h=p.wrap(width,1000)
    p.drawOn(pdf,x,top-h)
    return h

def page(section):
    global page_num
    page_num+=1
    pdf.setFillColor(PAPER)
    pdf.rect(0,0,W,H,fill=1,stroke=0)
    text('HADOSH ACADEMY  /  SECTION ZERO',M,576,9.5,True,ACCENT)
    pdf.setStrokeColor(MUTED)
    pdf.rect(551,572,9,9,fill=0,stroke=1)
    pdf.line(553,577,556,574);pdf.line(556,574,559,580)
    text('GARBAGE / REJECT THIS PAGE',567,573,8,True,MUTED)
    text('Editorial review open',567,560,7.2,False,MUTED)
    pdf.setStrokeColor(WASH);pdf.line(M,43,W-M,43)
    text(section,M,26,8,False,MUTED)
    text(str(page_num),W-M-11,26,8,True,MUTED)

def stamp(t):
    return f'{int(t)//60}:{t%60:06.3f}'

def beat(k,fraction=0.):
    r=timing[str(k)]
    return 8029/30+r['offset']+r['seconds']*fraction

def read(video,time,width=650):
    video.set(cv.CAP_PROP_POS_FRAMES,round(time*30))
    ok,im=video.read()
    if not ok:
        raise ValueError(time)
    size=(width,width*9//16)
    return Image.fromarray(cv.cvtColor(cv.resize(im,size,interpolation=cv.INTER_AREA),cv.COLOR_BGR2RGB))

def shot(video,t,x,top,w):
    h=w*9/16
    pdf.drawImage(ImageReader(read(video,t)),x,top-h,w,h)
    return top-h

old=cv.VideoCapture(str(args.previous))
new=cv.VideoCapture(str(args.render))
page('The computer-only review and its full-film reference clock')
text('One crossing, one shared map',M,519,36,True)
text('and the original way out',M,476,36,True)
paragraph('The revised story carries one boat through a definition puzzle, a change of purpose, a crossing before dawn, a paragraph and the first chapter of a book. The words that were already on the page stay as the next level takes shape.',M,438,678,14,19)
paragraph('The houseboat brings the original concept map back. Its house and boat neighborhoods show three selected directions each. The 12,288 label stays on that map while the camera reverses the original CRT approach.',M,357,678,14,19)
text('Computer clock',520,272,9,True,ACCENT)
text('Full-film clock',653,272,9,True,ACCENT)
for i,(label,k) in enumerate((('The familiar meaning with its name missing',74),
                              ('The text calculator after the vessel changes jobs',81),
                              ('One crossing grows into the lantern paragraph',84),
                              ('The original concept map returns',87),
                              ('Model width joins the local neighborhoods',90),
                              ('The camera retraces its entry',92),
                              ('The original window leads to the river',93))):
    y=246-25*i
    t=beat(k)
    text(label,M,y,11,True)
    text(stamp(t),520,y,10)
    text(stamp(t+9137/30),653,y,10)
text(f'{len(findings)} findings  ·  {len(early)} early beats sampled  ·  {len(timing)} rebuilt beats',M,67,10,True,ACCENT)
pdf.showPage()

cases=[
("The input actually changes",359.7,80,.80,"The word rows remain while the vessel's job changes. Both directions stay available for comparison."),
("The crossing remains in the paragraph",393.0,84,.89,"The crossing stays in the middle. The two new sentences now explain how the keeper found the landing."),
("The first chapter retains the paragraph",410.2,85,.88,"The actual crossing text is inside the first chapter as the book gains two homeward journeys."),
("The original map carries the model width",439.0,90,.89,"The wider map and both local views remain present when the number arrives."),
("The same computer returns to the same side",451.6,92,.59,"The original cabinet and keyboard stay on their registered ground next to the original tray."),
("The window and river are one move",462.8,93,.84,"The same river plane grows behind the opening and eventually fills the screen."),
]
for title,prior,k,phase,caption in cases:
    page('Before and after · decoded from the review exports')
    text(title,M,527,25,True)
    t=beat(k,phase)
    text('Previous computer cut '+stamp(prior),M,481,9,True,ACCENT)
    text('Revised computer cut '+stamp(t),M+368,481,9,True,ACCENT)
    end=shot(old,prior,M,468,351)
    shot(new,t,M+368,468,351)
    paragraph(caption,M,end-17,675,12,17)
    pdf.showPage()

for start in range(0,len(findings),8):
    page('Editorial findings · times are from the previous computer cut')
    text('What broke and what changed',M,530,24,True)
    text('Prior location',M,492,9,True,ACCENT)
    text('Finding',167,492,9,True,ACCENT)
    text('Applied correction',464,492,9,True,ACCENT)
    for j,(code,where,issue,fix) in enumerate(findings[start:start+8]):
        top=476-j*49
        if j%2==0:
            pdf.setFillColor(WASH);pdf.rect(M-4,top-40,W-2*M+8,48,fill=1,stroke=0)
        text(code,M,top,9.4,True)
        paragraph(where,M,top-8,112,8.5,11,MUTED)
        paragraph(issue,167,top+5,275,9.4,12,INK)
        paragraph(fix,464,top+5,282,9.4,12,INK)
    pdf.showPage()

for start in range(0,len(early),11):
    page('Retained picture passage · entrance, middle, and exit sampled for every beat')
    text('Early computer beats',M,525,24,True)
    text('Beat',M,490,9,True,ACCENT)
    text('Computer time',103,490,9,True,ACCENT)
    text('Observation',213,490,9,True,ACCENT)
    for j,(k,t,note) in enumerate(early[start:start+11]):
        y=468-j*35
        if j%2==0:
            pdf.setFillColor(WASH);pdf.rect(M-4,y-20,W-2*M+8,33,fill=1,stroke=0)
        text(k,M,y,9.6,True);text(t,103,y,9.6)
        paragraph(note,213,y+7,530,10,12)
    pdf.showPage()
pdf.save()
