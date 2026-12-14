#!/usr/bin/env python3
"""Row 52138 ESC-U07-COVER-RESCORE-1330 (2026-12-14).
Rebuild p.1 cover (no longer claims P9/P10 unfixed) + re-score, on a candidate
reconstructed from unit07-v6-next-exec1241.pdf (sha256 de0fec52, Drive
1coczDRWaYHxUFZFI8X6vNNk6asT_skWS) because unit07-v6-next-exec1311.pdf
(sha256 ecc7044e) is absent from this tree and from Drive (checked 13:37 EST).
Pages 2,3,5,6 keep their exec1241 page images untouched; p.4 keeps P11/P12 and
swaps only the P9/P10 panels for render_v7/p09_lettered.jpg + p10_lettered.jpg
(the 50835 redraw, fwd1313 PASS); p.7 narration rebuilt as exactly 20 panel
lines P1-P20 (exec1241 listed 25 lines under a 20-line header, fwd1243 defect).
Embedded narration mp3 attachment is carried over unchanged.
Usage: PYTHONPATH=<pypdf+reportlab> cover_rescore_52138.py <base.pdf> <out.pdf>
Score arithmetic (consolidation_v6 items, re-measured 52138):
 frames 15x0.6=9.0  words 10x1.0=10.0  fresh 14x0.9=12.6  desc 15x0.9=13.5
 clock 10x0.6=6.0   comic 15x0.9=13.5  collage 10x0.9=9.0  noema 5x0=0
 transcript 5x1.0=5.0  approval 1x0=0   total 78.6, capped 79, no stamp.
Clock 0.5->0.6: narration mp3 (89.9s, 20 panel lines) + p.7 give one candidate
clock; still no locked take / staging window, so no more.
All 20 panels carry actual visuals (fwd1223 all-pages + fwd1313 p.4/p.7), so
the cap is the unstamped cap, not the missing-visual cap."""
import io, json, os, sys, hashlib
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, A4

H = os.path.dirname(os.path.abspath(__file__))
base_path, out_path = sys.argv[1], sys.argv[2]
W, HH = 3508, 2480
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
INK, GREY, RED, GREEN = (25, 25, 25), (105, 105, 105), (185, 40, 40), (30, 110, 50)

SCORE_LINES = [
    ("Frames from our own player", "15 x 0.6 = 9.0", "shared Blender panels, no player frames yet"),
    ("Balloon words exact (locked transcript)", "10 x 1.0 = 10.0", "20 panels, locked words lettered in-panel"),
    ("Fresh check: 0 content / 0 look issues", "14 x 0.9 = 12.6", "fwd1313 PASS p.4+p.7, fwd1223 all pages; P15 remnant partial"),
    ("Every line: time + what moves", "15 x 0.9 = 13.5", "desc_v6 moves+balloons; times proposed"),
    ("One clock (screen vs JSON times)", "10 x 0.6 = 6.0", "candidate narration clock; no locked take/staging window"),
    ("Comic-style restyle tested + applied", "15 x 0.9 = 13.5", "dark void glowing arrows, no cel restyle"),
    ("Final pages as a real comic collage", "10 x 0.9 = 9.0", "2x2 storyboard pages, every panel once; hand-font owed"),
    ("Noema cross-check / description", "5 x 0.0 = 0.0", "desc_noema absent"),
    ("Transcript locked by Hadi", "5 x 1.0 = 5.0", "locked 2026-12-13 01:00"),
    ("Hadi approval", "1 x 0.0 = 0.0", "Hadi last 1%"),
]

def cover_image():
    pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg); mar = 120
    d.text((mar, 70), 'Section Zero · Unit 7 · v6 next candidate · cover+re-score row 52138',
           font=fnt(64, True), fill=INK)
    d.rounded_rectangle([mar, 180, W - mar, 560], 40, fill=(250, 244, 226),
                        outline=(200, 160, 60), width=8)
    d.text((mar + 60, 220), 'Consolidated: 78.6%  (capped 79, unstamped)', font=fnt(110, True), fill=INK)
    d.text((mar + 60, 370), 'Re-scored 2026-12-14 on this corrected-cover candidate. Was 77.6 carried.',
           font=fnt(44, True), fill=(120, 80, 10))
    d.text((mar + 60, 440), 'P9/P10 redraw CLOSED (fwd1313 PASS): fan tips + brick label clear the balloons.',
           font=fnt(44, True), fill=GREEN)
    y = 640
    d.text((mar, y), 'Score arithmetic (weights add to 100)', font=fnt(54, True), fill=INK); y += 90
    for label, arith, ev in SCORE_LINES:
        d.text((mar, y), label, font=fnt(40), fill=INK)
        d.text((mar + 1500, y), arith, font=fnt(40, True), fill=INK)
        d.text((mar + 1950, y), ev, font=fnt(34), fill=GREY)
        y += 62
    d.text((mar, y + 10), 'Total 9.0+10.0+12.6+13.5+6.0+13.5+9.0+0+5.0+0 = 78.6', font=fnt(46, True), fill=INK)
    y += 110
    notes = [
        ('All 20 panels carry actual visuals. Cap 79 = unstamped, not missing visuals.', GREEN),
        ('Narration: unit07-narration-exec1211.mp3 embedded (sha256 84075689, 89.9s), candidate, not a locked take. p.7 = exactly 20 panel lines.', INK),
        ('Still owed: player/staging frames, Noema cross-check, locked-take clock, final collage lettering, Hadi stamp/approval.', RED),
        ('Candidate only: no stamp / 99 / MATCH until score + Hadi. Forward producer-excluded check owed on this sha.', RED),
        ('Source note: exec1311 pdf (ecc7044e) absent in tree+Drive; rebuilt from exec1241 (de0fec52) + render_v7 P9/P10 lettered panels.', GREY),
    ]
    for text, col in notes:
        d.text((mar, y), text, font=fnt(36), fill=col); y += 58
    return pg

def narration_image():
    desc = json.load(open(os.path.join(H, 'desc_v6.json')))
    pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg); mar = 120
    d.text((mar, 70), 'Unit 7 narration (candidate, not locked take) · row 52138',
           font=fnt(64, True), fill=INK)
    d.text((mar, 170), 'Audio embedded in this PDF as attachment unit07-narration-exec1211.mp3 '
                        '(sha256 84075689, 89.9s). Exactly 20 panel lines P1-P20.',
           font=fnt(38), fill=GREY)
    d.text((mar, 225), 'Score 78.6 capped 79. P9/P10 redraw CLOSED (fwd1313). No stamp/99/MATCH.',
           font=fnt(38), fill=GREY)
    y = 330
    for p in desc['panels']:
        line = ' '.join(p['balloons'])
        d.text((mar, y), f"P{p['panel']:02d} {p['beat']}", font=fnt(38, True), fill=INK)
        d.text((mar + 420, y), line, font=fnt(38), fill=INK)
        y += 100
    return pg

def img_page(img):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=landscape(A4))
    tmp = io.BytesIO(); img.save(tmp, 'JPEG', quality=92); tmp.seek(0)
    from reportlab.lib.utils import ImageReader
    c.drawImage(ImageReader(tmp), 0, 0, width=landscape(A4)[0], height=landscape(A4)[1])
    c.showPage(); c.save(); buf.seek(0)
    return PdfReader(buf).pages[0]

def main():
    reader = PdfReader(base_path)
    assert len(reader.pages) == 7, len(reader.pages)
    # p.4: swap P9 (top-left) + P10 (top-right) panels only
    p4 = reader.pages[3].images[0].image.convert('RGB')
    assert p4.size == (W, HH), p4.size
    for name, box in [('p09_lettered.jpg', (120, 160)), ('p10_lettered.jpg', (1780, 160))]:
        panel = Image.open(os.path.join(H, 'render_v7', name)).convert('RGB').resize((1600, 900), Image.LANCZOS)
        p4.paste(panel, box)
    writer = PdfWriter()
    writer.add_page(img_page(cover_image()))
    writer.add_page(reader.pages[1])
    writer.add_page(reader.pages[2])
    writer.add_page(img_page(p4))
    writer.add_page(reader.pages[4])
    writer.add_page(reader.pages[5])
    writer.add_page(img_page(narration_image()))
    for name, blobs in reader.attachments.items():
        writer.add_attachment(name, blobs[0])
    with open(out_path, 'wb') as f:
        writer.write(f)
    data = open(out_path, 'rb').read()
    print(out_path, len(data), 'sha256', hashlib.sha256(data).hexdigest())

if __name__ == '__main__':
    main()
