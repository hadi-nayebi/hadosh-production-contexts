"""Printable shot review from decoded workshop and computer frames."""
import argparse
import csv
import io
import json
from pathlib import Path
import subprocess as sp
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT=Path(__file__).resolve().parent
FONT=Path("/usr/share/fonts/truetype/open-sans")
FONT_DIR="Open Sans"
pdfmetrics.registerFont(TTFont("OpenSans",str(FONT/"OpenSans-Regular.ttf")))
pdfmetrics.registerFont(TTFont("OpenSansBold",str(FONT/"OpenSans-Bold.ttf")))
PAGE=(800,660)
TEXT=colors.HexColor("#142823")
MUTED=colors.HexColor("#3d6057")
BG=colors.HexColor("#f2f5f0")
RULE=colors.HexColor("#c8d4cb")
CLOCK=8962/30

WORKSHOP=[
    ("The first question and the physical props", (3.45,10.52,29.03),
     "The source workshop. Book, word blocks, numeral group, CRT, fold and reflection remain independent visual cues.",
     "The words, the numeral landing and the screen reflection have separate peaks. The original voice and book turns keep the opening recognizable."),
    ("Give a number to every boat", (37.13,44.89,59.55),
     "The original camera move onto the tray. Tray, canoe, yacht, galleon, number tags and size line remain in their existing positions.",
     "Measured camera easing leads into the tray. Two, four and eight keep their readable landings. The test of twice the number keeps both values visible."),
    ("From a size rail to the plane", (97.90,121.24,126.96),
     "The existing tabletop and tray projection. Era tag, galleon, size rail, signed bracket and camera pose.",
     "The era cue and the rail read together. The move into the signed two-number coordinate uses the original footage at a corrected time curve."),
    ("Reading the direction fan", (153.96,171.37,205.40),
     "The same tray exposed as a plane. Runabout, neighboring canoe/kayak, yacht, named fan rays and the first snapshot.",
     "Named examples have shorter, local emphasis. The wide fan keeps its geometry. The highlight shoulder at the first shutter rolls off faster."),
    ("Independent speed and purpose", (239.60,249.91,278.94),
     "The registered lowered tray view. Lifted boat model, measurement point, 3D axes, actual 3D snapshot, cutter and houseboat cabin.",
     "Ease the camera into the third axis. Keep the badge readable, give the fixed floor mark its own cue, and pick out the cabin before asking about purpose."),
    ("Through the CRT into the computer", (289.59,300.62,304.50),
     "The original workshop desktop plates and solid CRT. Number list, keyboard, monitor, room backdrop and the final point.",
     "Clear space around the fourth number. Taper the screen reflection and the lateral music during the approach. The next cut begins at the matching point."),
]
TITLES=[
    "Can a definition find the same idea?",
    "Look below the original words",
    "One written word, two token pieces",
    "Build the composite word",
    "Combine the whole phrase",
    "Try the definition",
    "Land in the same neighborhood",
    "Keep the words and change the meaning",
    "Training shapes the space",
    "A sentence adds a crossing",
    "A paragraph carries a small story",
    "Paragraphs inside a chapter",
    "Chapters inside a book",
    "What the text calculator combines",
    "Return to the workshop axes",
    "12,288 dimensions",
    "One view of a wider space",
    "The map stays inside the CRT",
    "The window opens onto the river",
]


def stamp(t):
    n=round(t*1000)
    m,r=divmod(n,60000)
    return f"{m}:{r/1000:06.3f}"


def snap(path,t):
    args=["ffmpeg","-nostdin","-v","error","-ss",f"{t:.6f}","-i",str(path),
          "-frames:v","1","-vf","scale=960:540","-c:v","mjpeg","-q:v","3","-threads","1","-f","image2pipe","-"]
    return ImageReader(io.BytesIO(sp.check_output(args)))


def paragraph(c,s,x,top,width,size=11,leading=15):
    style=ParagraphStyle("copy",fontName="OpenSans",fontSize=size,leading=leading,textColor=TEXT)
    p=Paragraph(escape(s),style)
    _,h=p.wrap(width,530)
    p.drawOn(c,x,top-h)
    return top-h


def field(c,label,s,x,top,width):
    c.setFillColor(MUTED)
    c.setFont("OpenSansBold",11)
    c.drawString(x,top,label)
    return paragraph(c,s,x,top-10,width)


def page(c,k,title,context):
    c.setFillColor(BG);c.rect(0,0,*PAGE,fill=1,stroke=0)
    c.setFillColor(MUTED)
    c.setFont("OpenSansBold",10)
    c.drawString(38,624,"HADOSH ACADEMY / SECTION ZERO")
    c.drawRightString(762,624,k)
    c.setFillColor(TEXT)
    c.setFont("OpenSansBold",26)
    c.drawString(38,588,title)
    paragraph(c,context,38,569,724,11,15)


def frame_row(c,media,times):
    for i,at in enumerate(times):
        x=38+i*246
        c.drawImage(snap(media,at),x,392,232,130.5)
        c.setFillColor(MUTED)
        c.setFont("OpenSans",9)
        c.drawString(x,378,("Entrance or before","Cue in context","Result or hold")[i])
        c.drawRightString(x+232,378,stamp(at))
    c.setStrokeColor(RULE);c.line(38,359,762,359)


def footer(c,string):
    c.setFont("OpenSans",9);c.setFillColor(MUTED);c.drawString(38,34,string)
    c.showPage()


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("workshop",type=Path)
    cli.add_argument("computer",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--previous",type=Path)
    a=cli.parse_args()
    plan=json.loads(a.computer.with_suffix(".timing.json").read_text())
    with a.ledger.open(newline="",encoding="utf-8") as f:
        ledger=list(csv.DictReader(f))
    c=canvas.Canvas(str(a.output),pagesize=PAGE)
    c.setTitle("Section Zero / Direction refinement review")
    page(c,"REVISION GUIDE","Direction refinement","Review the two sections separately. The new calculator passage begins at 4:58.733 on the computer clock.")
    final=plan["96"]["offset"]+CLOCK
    frame_row(c,a.computer,(CLOCK+.1,CLOCK+plan["93"]["offset"]+4.20,final+7.45))
    field(c,"Workshop pass","The workshop is 5:04.567. The footage has four retimed camera moves and localized lighting, legibility and stereo-bed adjustments. The narration and the scene boundary carry forward.",38,336,350)
    field(c,"Calculator pass",f"The new computer passage runs from {stamp(CLOCK)} through {stamp(final+plan['96']['seconds'])}. It develops the definition question, the text hierarchy, GPT-3’s 12,288-dimensional representation, and a continuous open-window exit.",410,336,350)
    field(c,"Change register",f"The companion register contains {len(ledger)} applied, time-indexed items. The pages in this guide show the actual encoded picture, use the section-local clock, and keep spoken narration distinct from production notes.",38,226,724)
    field(c,"Dimension reference","Brown et al., Language Models are Few-Shot Learners (2020), Table 2.1. The largest 175B GPT-3 configuration has d_model = 12,288. The plotted angles are illustrative.",38,149,724)
    footer(c,"Direction ends outside at the riverbank. The bank comparison belongs to Attention.")

    if a.previous:
        comparisons=[
            ("The definition earns its landing",331.05,"84",3.42,
             "The earlier pair of rays arrived as a quick visual. This revision asks the question first, carries forward the directions under both expressions, and resolves it by holding the two neighboring tips."),
            ("The river is present before the crossing",381.96,"96",2.91,
             "The earlier crossing enlarged a soft window plate and introduced the river as a new shot. The updated room has an open aperture. The same river image is visible throughout the crossing, with separate near and far motion."),
        ]
        for i,(title,previous,beat,elapsed,description) in enumerate(comparisons,1):
            page(c,f"COMPARISON  /  {i} OF 2",title,"Both pictures below are decoded from the review movies.")
            t=CLOCK+plan[beat]["offset"]+elapsed
            for j,(x,file,where,caption) in enumerate(((38,a.previous,previous,"Earlier cut"),(409,a.computer,t,"Revised cut"))):
                c.drawImage(snap(file,where),x,327,352,198)
                c.setFillColor(MUTED)
                c.setFont("OpenSansBold",10)
                c.drawString(x,309,caption)
                c.drawRightString(x+352,309,stamp(where))
            c.setStrokeColor(RULE)
            c.line(38,292,762,292)
            field(c,"What changed",description,38,270,723)
            footer(c,"Times are in the respective computer-only cuts.")

    for i,(title,times,assets,notes) in enumerate(WORKSHOP,1):
        page(c,f"WORKSHOP  /  {i} OF 6",title,"The discussion stays on numbers, measured coordinates, purpose, and entering the computer.")
        frame_row(c,a.workshop,times)
        field(c,"Background and separate elements",assets,38,321,724)
        field(c,"Applied treatment",notes,38,227,724)
        footer(c,"Times on this page start at the workshop opening.")

    for i,(beat,row) in enumerate(plan.items()):
        start=CLOCK+row["offset"]
        stop=start+row["seconds"]
        if beat=="95":
            times=(start+.15,start+3.82,stop-.11)
        elif beat=="96":
            times=(start+.22,start+3.53,stop-.13)
        else:
            times=(start+.08,start+min(4.72,row["seconds"]*.57),stop-.13)
        track=[r for r in ledger if r["Change ID"].startswith("D"+beat+".")]
        page(c,f"BEAT {beat}  /  {stamp(start)}–{stamp(stop)}",TITLES[i],track[0]["Applied change"])
        frame_row(c,a.computer,times)
        field(c,"Spoken line",row["line"],38,336,723)
        desc={
            "78":"Existing English concept fan and dark workspace. Word glyphs, directional spheres, reference light and split labels move independently.",
            "92":"The original 3D workshop photograph over the computer void. The source photo, origin markers, three projected axes and their labels are separate elements.",
            "93":"Dark computer plate. Exact coordinate field, dimensions count and GPT-3 label are independently positioned.",
            "94":"One computer plate. Coordinate field, three lines of text, several rays and direction fan remain separate layers.",
            "95":"The focused workshop background. Registered CRT and keyboard, contact shadow, projected glass texture, screen reflection and visible river are separate elements.",
            "96":"Foreground wood shutters and sharp workshop plate, tracked open aperture and independently projected river. Only the reflection region of the exterior plate deforms.",
        }
        field(c,"Background and independent elements",desc.get(beat,"The established working map over the computer void. Text units, wire-sphere arrows, light paths, ray tips, camera geometry and result labels use distinct layers."),38,253,723)
        field(c,"What changed in this beat"," ".join(r["Applied change"] for r in track[1:4]),38,165,723)
        footer(c,"Times on this page start at the entrance to the computer.")
    c.save()


if __name__=="__main__":
    main()
