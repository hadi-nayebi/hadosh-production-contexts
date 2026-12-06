"""Build the editorial review guide from the exact review exports."""
import argparse
from html import escape
import json
from pathlib import Path
import re

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

parser=argparse.ArgumentParser()
parser.add_argument('verification',type=Path)
parser.add_argument('images',type=Path)
parser.add_argument('audit',type=Path)
parser.add_argument('out',type=Path)
args=parser.parse_args()
checks=json.loads(args.verification.read_text())
change_lines=[]
for raw in args.audit.read_text().splitlines():
    if re.match(r'^\| N\d{2} \|',raw):
        change_lines.append([s.strip() for s in raw.strip('|').split('|')])
assert len(change_lines)>=47

W,H=792,612
M=38
BG=colors.HexColor('#f4f3ed')
INK=colors.HexColor('#172723')
ACCENT=colors.HexColor('#365750')
SECONDARY=colors.HexColor('#546460')
FAINT=colors.HexColor('#d9dfd6')
fonts=Path('/usr/share/fonts/truetype/open-sans')
pdfmetrics.registerFont(TTFont('OpenSans',str(fonts/'OpenSans-Regular.ttf')))
pdfmetrics.registerFont(TTFont('OpenSansBold',str(fonts/'OpenSans-Bold.ttf')))
pdf=canvas.Canvas(str(args.out),pagesize=(W,H),pageCompression=1)
pdf.setTitle('Hadosh Academy — Section Zero Direction story review')
pdf.setAuthor('Hadosh Academy')

def text(value,x,y,size=11,bold=False,color=INK):
    pdf.setFont('OpenSansBold' if bold else 'OpenSans',size)
    pdf.setFillColor(color)
    pdf.drawString(x,y,value)

def paragraph(value,x,top,w,size=11.5,leading=None,color=INK):
    style=ParagraphStyle('body',fontName='OpenSans',fontSize=size,leading=leading or size*1.38,
                         textColor=color,alignment=TA_LEFT)
    part=Paragraph(escape(value),style)
    _,height=part.wrap(w,1000)
    part.drawOn(pdf,x,top-height)
    return height

def page(page_number,section):
    pdf.setFillColor(BG); pdf.rect(0,0,W,H,fill=1,stroke=0)
    text('HADOSH ACADEMY  /  SECTION ZERO',M,H-29,9,True,ACCENT)
    pdf.setStrokeColor(SECONDARY)
    pdf.rect(W-222,H-34,9,9,fill=0,stroke=1)
    pdf.line(W-220,H-30,W-217,H-33); pdf.line(W-217,H-33,W-214,H-27)
    text('GARBAGE / REJECT THIS PAGE',W-207,H-32,8,True,SECONDARY)
    text('Editorial review open',W-207,H-44,7,False,SECONDARY)
    pdf.setStrokeColor(FAINT)
    pdf.line(M,42,W-M,42)
    text(section,M,27,8,False,SECONDARY)
    text(str(page_number),W-M-11,27,8,True,SECONDARY)

def fmt(n):
    return f'{int(n)//60}:{n%60:06.3f}'

def time(beat,which):
    return fmt(checks['timing'][str(beat)][which])

page(1,'Direction · computer-section review')
text('One question from the language map',M,517,33,True)
text('to the river',M,478,33,True)
paragraph('The old cut stopped the boat thread to show king and queen. It followed with another translation demonstration and a new token lesson. The revision keeps one target long enough for the viewer to recognize it in a different form.',M,444,651,14)
paragraph('Can the words in an English dictionary entry lead us back to boat without using the word itself? The calculator is named once the audience has seen what changes when the vessel is for storing water. The lake crossing then grows into a trip, a chapter and a book we can describe.',M,364,651,14)
milestones=(('The dictionary hides its answer',76),('Definition lands beside the phrase',84),
            ('The text calculator is named',86),('A journey becomes a book',91),
            ('The largest GPT-3 width',93),('Bank reaches the river window',96))
for i,(label,k) in enumerate(milestones):
    y=265-i*27
    if i==0:
        text('Computer clock',532,y+24,9,True,ACCENT)
        text('Full-film clock',655,y+24,9,True,ACCENT)
    text(label,M,y,11,True)
    text(time(k,'computer'),532,y,10)
    text(time(k,'full_film'),655,y,10)
text(f'{len(change_lines)} editorial findings  ·  {checks["new_spoken_beats"]} revised beats  ·  {fmt(checks["seconds"])} computer runtime',M,79,10,True,ACCENT)
pdf.showPage()

captions=[
  'A short callback to barco retains the same target. The question shifts from translating a word to recognizing its meaning without the word.',
  'The dictionary card withholds its headword. The viewer can supply the missing word before the arrows are asked to do the same work.',
  'The completed boatness word rejoins the other three words in the phrase. The reference stays visible as the card comes back.',
  'The definition keeps its own direction. Its point lands beside the phrase so the comparison retains two visible tips.',
  'The same card changes what the vessel does. Vessel and water stay in place long enough to see what the alteration does to the result.',
  'Only after both results have been seen does the viewer hear the name text calculator. Its input and result are already familiar.',
  'The carried middle paragraph now has a reason for the crossing and somebody waiting on the other side.',
  'The extra chapters change the scale of the story. The answer to what the book is about recalls boats without a glossary recap.',
  'The three workshop numbers set up a question about room. The count panel carries over into the visible direction space.',
  'The river is already present through the real aperture. The setting changes as the question about bank is heard.'
]

for j in range(0,len(captions),2):
    page(2+j//2,'Before and after · images decoded from the review films')
    for k in (j,j+1):
        img=args.images/f'{k+1:02}-pair.jpg'; src=Image.open(img)
        target_w=536; height=target_w*src.height/src.width
        yy=560-(k-j)*248-height
        pdf.drawImage(ImageReader(src),M,yy,target_w,height)
        paragraph(captions[k],M,yy-8,654,11,14)
    pdf.showPage()

for start in range(0,len(change_lines),8):
    page(7+start//8,'Editorial findings · baseline times use the previous computer cut')
    text('Editorial findings',M,544,26,True)
    text('ID / prior time',M,507,9,True,ACCENT)
    text('What broke the flow',164,507,9,True,ACCENT)
    text('Applied change',463,507,9,True,ACCENT)
    for i,(code,t,problem,fix) in enumerate(change_lines[start:start+8]):
        y=487-i*52
        if i%2==0:
            pdf.setFillColor(colors.HexColor('#e9ece4'));pdf.rect(M-4,y-40,W-2*M+8,49,stroke=0,fill=1)
        text(code,M,y,9.6,True)
        paragraph(t,M,y-8,108,8.5,11,SECONDARY)
        paragraph(problem,164,y+5,273,9.7,12)
        paragraph(fix,463,y+5,284,9.7,12)
    pdf.showPage()
pdf.save()
