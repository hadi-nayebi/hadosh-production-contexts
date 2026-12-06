"""Lay out frame evidence and the individual decisions for Direction review."""
import csv
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, KeepTogether, Paragraph, PageBreak, SimpleDocTemplate, Spacer, Table, TableStyle,
)

D = Path(__file__).resolve().parent
for name, face in [('R', 'Regular'), ('B', 'Bold')]:
    pdfmetrics.registerFont(TTFont(name, f'/usr/share/fonts/truetype/noto/NotoSans-{face}.ttf'))
INK = colors.HexColor('#20392F')
TINT = colors.HexColor('#55655D')
ACCENT = colors.HexColor('#A06A34')
SAND = colors.HexColor('#EEE8DB')
WHITE = colors.HexColor('#FCFAF6')

def style(size, lead=None, color=INK, face='R'):
    return ParagraphStyle('local', fontName=face, fontSize=size, leading=lead or size*1.38,
                          textColor=color, alignment=TA_LEFT)

TITLE = style(31, 36, face='B')
H2 = style(18, 22, face='B')
BODY = style(10.4, 15)
SMALL = style(8.75, 12, TINT)
TH = style(8.2, 10.5, color=colors.white, face='B')
CELL = style(8.5, 11.5)
TIME = style(8.1, 11.3, ACCENT, 'B')

def p(s, typ=BODY):
    return Paragraph(escape(s), typ)

def time(seconds):
    ms = round(seconds*1000)
    return f'{ms//60000}:{ms//1000%60:02}.{ms%1000:03}'

plan = json.loads((D/'timeline.json').read_text())
rows = list(csv.reader((D/'changes.tsv').open(), delimiter='\t'))
computer_origin = 9137/30
first_edit = 6169/30
length = first_edit + sum(v['seconds'] for v in plan.values())

def starts(n):
    return first_edit+plan[str(n)]['offset']

def stamp(n, offset=0):
    t=starts(n)+offset
    return f'Computer {time(t)}  ·  Full film {time(t+computer_origin)}'

def still(name, label, width=490):
    pic = Image(str(D/'review-stills'/f'{name}.jpg'), width=width, height=width*9/16)
    return KeepTogether([pic,Spacer(1,5),p(label,SMALL)])

def draw_footer(can, doc):
    can.setStrokeColor(SAND)
    can.line(54,45,558,45)
    can.setFillColor(TINT)
    can.setFont('R',8)
    can.drawString(54,30,'HADOSH ACADEMY   /   SECTION ZERO')
    can.drawRightString(558,30,str(doc.page))

flow=[p('SECTION ZERO  /  DIRECTION',TIME), Spacer(1,11),
      p('From a word to a book',TITLE),Spacer(1,7),
      p('Revised computer passage and workshop-to-river transition',H2),Spacer(1,10),
      p(f'{len(rows)} documented changes, with full-film timecodes and editorial reasons.',TIME),Spacer(1,10),
      p(f'Computer review cut {time(length)}. Full-film timestamps put the computer entry at 5:04.567. The first edit in this review starts at {stamp(67).lower()}.'),Spacer(1,10),
      p('The clay boat lesson asks what one direction can carry. A wooden boat introduces a shared feature, barco keeps the idea while changing the word, then a masked definition asks whether several words can reach a similar region. A single lake crossing carries the calculation from tokens to a bound book. The camera leaves the workshop with the result still on the computer and uses the actual river to ask what happens to bank in context.'),Spacer(1,14),
      still('room','The original CRT mesh at the right, with the high-dimensional map on its screen. The rendered casements attach to the same jambs the camera passes.'),Spacer(1,11),
      p('The 15 directions count the construction in the diagram. Model width is verified separately in Brown et al., Language Models are Few-Shot Learners, Table 2.1. The boatness split and the text calculator are teaching illustrations of composition and similarity. They do not specify a universal token split or a model’s literal pooling algorithm.',SMALL),
      p('Source  https://arxiv.org/pdf/2005.14165',SMALL),PageBreak()]

for title, lo, hi in [('Material, dimensions and language',67,72),('A route from words to an idea',73,78),('How the text becomes a book',79,84),('Leaving the computer',85,87)]:
    sel=[(n,a,b,c) for n,a,b,c in rows if lo<=int(n)<=hi]
    flow.extend([p(title,H2),Spacer(1,4),p(stamp(lo),SMALL),Spacer(1,10)])
    grid=[[p('FULL FILM',TH),p('PROBLEM IN THE PRIOR CUT',TH),p('APPLIED CHANGE',TH),p('WHY IT HELPS',TH)]]
    for n,a,b,c in sel:
        grid.append([p(time(starts(n)+computer_origin),TIME),p(a,CELL),p(b,CELL),p(c,CELL)])
    table=Table(grid,colWidths=[51,135,158,160],repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),INK),('VALIGN',(0,0),(-1,-1),'TOP'),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,SAND]),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    flow += [table, PageBreak()]

for title, frames in [
 ('The conceptual progression', [('map','Four local neighborhoods sit in the global sketch. Gray marks suggest more features.'),('languages','The atlas widens from two established origins to twelve.')]),
 ('The nested text', [('phrases','Both source phrases remain visible as distinct inputs in the complete sentence.'),('paragraph','The same sentence appears between the lantern and keeper sentences, then all three feed one paragraph direction.')]),
 ('The book and the open window', [('book','A bound physical book carries the three chapters in its colored page tabs.'),('crossing','The same sill, jamb and plants stay in perspective as the camera reaches the opening.')]),
 ('At the river', [('river','The geometry and lighting continue on the other side of the wall. The cut ends here before the Attention explanation.')]),
]:
    flow += [p(title,H2),Spacer(1,14)]
    for name, desc in frames:
        flow += [still(name,desc,484),Spacer(1,14)]
    if name!='river':
        flow += [PageBreak()]

SimpleDocTemplate('Section-Zero-Direction-Unified-Review.pdf',pagesize=letter,leftMargin=54,rightMargin=54,
                  topMargin=46,bottomMargin=60,title='Section Zero Direction | From a word to a book',
                  author='Hadosh Academy').build(flow,onFirstPage=draw_footer,onLaterPages=draw_footer)
