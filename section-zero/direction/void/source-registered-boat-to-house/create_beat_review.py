"""Make a printable beat review using frames decoded from the assembled MP4."""
import argparse
import io
import json
from pathlib import Path
import subprocess as sp
from xml.sax.saxutils import escape

from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE=Path(__file__).resolve().parent
INK=colors.HexColor("#142b2a")
SUB=colors.HexColor("#42645f")
RULE=colors.HexColor("#c4d3cb")
PAPER=colors.HexColor("#f5f7f3")
WIDTH,HEIGHT=800,660
CLOCK=8962/30
FONT=Path("/usr/share/fonts/truetype/open-sans")
pdfmetrics.registerFont(TTFont("OpenSans",str(FONT/"OpenSans-Regular.ttf")))
pdfmetrics.registerFont(TTFont("OpenSansBold",str(FONT/"OpenSans-Bold.ttf")))


def stamp(seconds):
    ms=round(seconds*1000)
    minutes,remainder=divmod(ms,60000)
    return f"{minutes}:{remainder/1000:06.3f}"


def shot(mp4, seconds):
    jpeg=sp.check_output(["ffmpeg","-v","error","-ss",f"{seconds:.6f}","-i",str(mp4),"-frames:v","1",
                          "-vf","scale=960:540","-c:v","mjpeg","-threads","1","-q:v","3",
                          "-f","image2pipe","-"])
    return ImageReader(io.BytesIO(jpeg))


def write(c, body, x,y,width,size=10.8,leading=14.4):
    style=ParagraphStyle("copy",fontName="OpenSans",fontSize=size,leading=leading,textColor=INK)
    box=Paragraph(escape(body),style)
    _,h=box.wrap(width,500)
    box.drawOn(c,x,y-h)
    return y-h


def field(c, title, body, x,y,width):
    c.setFillColor(SUB)
    c.setFont("OpenSansBold",10)
    c.drawString(x,y,title)
    return write(c,body,x,y-7,width)-17


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("film",type=Path)
    cli.add_argument("pdf",type=Path)
    args=cli.parse_args()
    data=json.loads(args.film.with_suffix(".timing.json").read_text())
    notes=json.loads((BASE/"beat-review-details.json").read_text())
    c=canvas.Canvas(str(args.pdf),pagesize=(WIDTH,HEIGHT))
    c.setTitle("Section Zero | Text calculator beat review")
    for beat,row in data.items():
        note=notes[beat]
        start=CLOCK+row["offset"]
        finish=start+row["seconds"]
        samples=(.1,min(row["seconds"]-.2,4.6),row["seconds"]-.14)
        c.setFillColor(PAPER)
        c.rect(0,0,WIDTH,HEIGHT,fill=1,stroke=0)
        c.setFillColor(SUB)
        c.setFont("OpenSansBold",10)
        c.drawString(38,624,"HADOSH ACADEMY / SECTION ZERO")
        c.drawRightString(762,624,f"BEAT {beat}   /   {stamp(start)}–{stamp(finish)}")
        c.setFillColor(INK)
        c.setFont("OpenSansBold",27)
        c.drawString(38,588,note["title"])
        write(c,note["purpose"],38,568,724,12,15)
        for i,sec in enumerate(samples):
            x=38+i*246
            c.drawImage(shot(args.film,start+sec),x,403,232,130.5)
            c.setFont("OpenSans",9)
            c.setFillColor(SUB)
            c.drawString(x,387,("Entrance", "During the beat", "Exit")[i])
            c.drawRightString(x+232,387,stamp(start+sec))
        c.setStrokeColor(RULE)
        c.line(38,369,762,369)
        field(c,"Narration",row["line"],38,350,724)
        field(c,"Background",note["background"],38,269,346)
        field(c,"Independent elements",note["assets"],411,269,351)
        field(c,"Review notes",note["review"],38,160,724)
        c.setFillColor(SUB)
        c.setFont("OpenSans",9)
        c.drawString(38,40,"Timecodes refer to the computer-section cut.")
        c.drawRightString(762,40,f"{int(beat)-77} / {len(data)}")
        c.showPage()
    c.save()


if __name__=="__main__":
    main()
