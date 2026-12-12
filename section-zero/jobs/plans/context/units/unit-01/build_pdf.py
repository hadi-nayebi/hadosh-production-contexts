#!/usr/bin/env python3
"""Unit 1 comic-collage PDF builder (Section Zero).
Panels = real oned beat-PDF stills only (frames/*.png), undistorted 16:9.
Collage pages carry ONLY transcript wording in cloud balloons (+ few SFX words).
Final pages: written description table + OPEN items (r-107).
Uses PIL only (reportlab not installed in this environment).
"""
import math, os, textwrap
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(BASE, "frames")
OUT = os.path.join(BASE, "unit-01-comic-collage.pdf")
W, H = 2600, 1463  # 16:9 landscape
INK = (18, 16, 14)
PAPER = (246, 238, 220)
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)

# panel: frame, balloon text (exact transcript; B001 split across its 3 panels),
# balloon box (x,y,w), font size, tail target, sfx (word, x, y, colour) or None
PANELS = [
    # page 1
    dict(frame="b001-entry-0.00s.png",    text="Have you ever wondered how a language model",
         box=(90, 60, 860), fs=58, tail=(620, 430), sfx=None),
    dict(frame="b001-middle-2.63s.png",   text="turns words into numbers",
         box=(1560, 55, 780), fs=62, tail=(1980, 470), sfx=None),
    dict(frame="b001-handoff-5.27s.png",  text="without losing their meaning?",
         box=(110, 800, 760), fs=62, tail=(560, 1180), sfx=("DROP!", 980, 760, (232, 150, 30))),
    dict(frame="b002-middle-7.33s.png",   text="Suppose I gave you every word in English, and asked you to do one thing.",
         box=(1500, 770, 980), fs=54, tail=(2050, 1150), sfx=("FLY!", 1400, 700, (40, 140, 170))),
    # page 2
    dict(frame="b003-middle-11.97s.png",  text="Turn each word into numbers in such a way that a computer could understand what they mean.",
         box=(80, 50, 1020), fs=52, tail=(650, 520), sfx=None),
    dict(frame="b004-middle-15.33s.png",  text="Where would you begin?",
         box=(1620, 60, 760), fs=64, tail=(2050, 480), sfx=("DRAW!", 1450, 640, (190, 60, 90))),
    dict(frame="b005-handoff-19.57s.png", text="At a few points, we will stop just where that idea runs into trouble.",
         box=(90, 790, 940), fs=54, tail=(620, 1180), sfx=("FORK!", 1050, 720, (90, 150, 60))),
    dict(frame="b006-handoff-23.30s.png", text="Before the answer appears, try to find the next move.",
         box=(1520, 780, 940), fs=56, tail=(2150, 1120), sfx=None),
    # page 3
    dict(frame="b007-handoff-30.63s.png", text="Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built.",
         box=(60, 28, 1180), fs=42, tail=(330, 490), sfx=None),
    dict(frame="b008-middle-32.97s.png",  text="And the picture you develop here will be one of our tools throughout the rest of the series.",
         box=(1420, 55, 1060), fs=50, tail=(2000, 520), sfx=("CLEAR!", 1330, 660, (120, 90, 180))),
    dict(frame="b009-entry-35.30s-lets-try.png", text="Let's try the simplest thing.",
         box=(820, 765, 960), fs=72, tail=(1300, 1150), sfx=None),
]
# layout per page: (x, y, width, rotation_deg) — height = width*9/16, undistorted
LAYOUTS = [
    [(40, 40, 1260, -0.7), (1340, 55, 1220, 0.6), (60, 745, 1220, 0.5), (1330, 730, 1230, -0.6)],
    [(45, 45, 1280, 0.6), (1365, 40, 1195, -0.7), (40, 740, 1240, -0.5), (1320, 750, 1240, 0.7)],
    [(40, 40, 1260, -0.6), (1340, 50, 1220, 0.6), (670, 735, 1260, 0.0)],  # hinge centred, last
]

def paper():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    for y in range(30, H, 56):          # faint halftone dots
        for x in range(30 + (28 if (y // 56) % 2 else 0), W, 56):
            d.ellipse([x, y, x + 7, y + 7], fill=(232, 218, 188))
    return img

def paste_panel(page, frame, x, y, w, rot):
    h = round(w * 9 / 16)
    im = Image.open(os.path.join(FRAMES, frame)).convert("RGB").resize((w, h), Image.LANCZOS)
    framed = Image.new("RGBA", (w + 36, h + 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(framed)
    d.rectangle([6, 6, w + 30, h + 30], fill=(0, 0, 0, 90))          # shadow
    d.rectangle([0, 0, w + 24, h + 24], fill=(255, 255, 255, 255))   # white mat
    framed.paste(im, (12, 12))
    d.rectangle([0, 0, w + 24, h + 24], outline=INK + (255,), width=13)  # thick ink border
    if rot:
        framed = framed.rotate(rot, expand=True, resample=Image.BICUBIC)
    page.paste(framed, (x, y), framed)

def wrap(draw, text, f, maxw):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines

def cloud(page, box, text, fs, tail):
    """White scalloped cloud balloon, black outline, tail, bold dark text."""
    x, y, w = box
    f = font(fs)
    probe = ImageDraw.Draw(page)
    lines = wrap(probe, text, f, w - 150)
    lh = int(fs * 1.22)
    h = lh * len(lines) + 110
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # tail (black under, white over, slightly inset)
    cx, cy = x + w // 2, y + h // 2
    tx, ty = tail
    # tail base points perpendicular-ish near cloud edge toward target
    bx = cx + (tx - cx) * 0.32; by = cy + (ty - cy) * 0.42
    dx, dy = tx - bx, ty - by
    L = max(math.hypot(dx, dy), 1); px, py = -dy / L * 42, dx / L * 42
    d.polygon([(bx + px, by + py), (bx - px, by - py), (tx, ty)], fill=INK + (255,))
    d.polygon([(bx + px * 0.62, by + py * 0.62), (bx - px * 0.62, by - py * 0.62),
               (tx - dx / L * 16, ty - dy / L * 16)], fill=(255, 255, 255, 255))
    # scalloped cloud: black circles, then white smaller circles
    pts = []
    step = 78
    for xx in range(x + 40, x + w - 20, step): pts += [(xx, y + 42), (xx, y + h - 42)]
    for yy in range(y + 40, y + h - 20, step): pts += [(x + 42, yy), (x + w - 42, yy)]
    for (pxx, pyy) in pts:
        r = 56
        d.ellipse([pxx - r, pyy - r, pxx + r, pyy + r], fill=INK + (255,))
    d.rounded_rectangle([x + 18, y + 18, x + w - 18, y + h - 18], radius=70, fill=INK + (255,))
    for (pxx, pyy) in pts:
        r = 47
        d.ellipse([pxx - r, pyy - r, pxx + r, pyy + r], fill=(255, 255, 255, 255))
    d.rounded_rectangle([x + 27, y + 27, x + w - 27, y + h - 27], radius=62, fill=(255, 255, 255, 255))
    ty0 = y + (h - lh * len(lines)) // 2
    for i, line in enumerate(lines):
        tw = d.textlength(line, font=f)
        d.text((x + (w - tw) / 2, ty0 + i * lh), line, font=f, fill=(15, 15, 20, 255))
    page.paste(Image.alpha_composite(page.convert("RGBA"), ov).convert("RGB"), (0, 0))

def sfx(page, word, x, y, colour):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = font(64)
    tw = d.textlength(word, font=f)
    cx, cy, rx, ry = x + tw / 2, y + 42, tw / 2 + 58, 74
    star = []
    for i in range(24):
        ang = i * math.pi / 12
        rr = 1.0 if i % 2 == 0 else 0.72
        star.append((cx + rx * rr * math.cos(ang), cy + ry * rr * math.sin(ang)))
    d.polygon(star, fill=colour + (255,), outline=INK + (255,), width=6)
    d.text((x, y), word, font=f, fill=(255, 255, 255, 255),
           stroke_width=3, stroke_fill=INK + (255,))
    page.paste(Image.alpha_composite(page.convert("RGBA"), ov).convert("RGB"), (0, 0))

def collage_page(panels, layout):
    page = paper()
    for p, (x, y, w, rot) in zip(panels, layout):
        paste_panel(page, p["frame"], x, y, w, rot)
    for p in panels:  # balloons/SFX on top, unrotated for legibility
        cloud(page, p["box"], p["text"], p["fs"], p["tail"])
        if p["sfx"]:
            sfx(page, *p["sfx"])
    return page

# ---- description pages (not collage: small headings allowed) ----
ROWS = [
    ("[0.0-5.3s] B001", '"Have you ever wondered how a language model turns words into numbers without losing their meaning?"',
     "Static wide workshop: closed book left, blank teal CRT right. CRT reveals LLM, book opens, WORDS drops/lands under the book, NUMBERS drops/lands centre-table; settled hold.",
     "src/B001.md:17,117-127; final_script.json:3-5"),
    ("[5.3-9.4s] B002", '"Suppose I gave you every word in English, and asked you to do one thing."',
     "NUMBERS exits; dictionary sheets turn twice; ENGLISH flies out of the open book, touches table, settles front centre-right beside WORDS; slight push-in.",
     "src/B002.md:20,58,92-101"),
    ("[9.4-14.6s] B003", '"Turn each word into numbers in such a way that a computer could understand what they mean."',
     "ENGLISH shrinks/fades out; green curl arrow draws WORDS -> numbers then fades; '1, 2, 3...' emerges at the computer, travels left, lands full-size centre table.",
     "src/B003.md:20,55,115-122"),
    ("[14.6-16.1s] B004", '"Where would you begin?"',
     "Held tableau; blank card fades in centre-table; pencil flies in from the right and draws a single dark squiggle/arc left-to-right on the card.",
     "src/B004.md:39-47,50"),
    ("[16.1-19.6s] B005", '"At a few points, we will stop just where that idea runs into trouble."',
     "Junction ring travels right along the drawn curve; the route forks into two dashed branches right of the ring; slow camera push-in.",
     "src/B005.md:16,27-38"),
    ("[19.6-23.3s] B006", '"Before the answer appears, try to find the next move."',
     "Tableau held; LLM lettering fades on the CRT; the fork line draws itself on the CRT glass, stem splitting into two branches; tabletop fork stays visible.",
     "src/B006.md:28,37-45; final_script.json:53-55"),
    ("[23.3-30.7s] B007", '"Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built."',
     "WORDS/count pulse; CRT fork redraws; TRANSFORMER sign rises/lights on the back table with lamp glow; 'Google' appears on the CRT screen.",
     "src/B007.md:36-38,61-71; final_script.json:63-65"),
    ("[30.7-35.3s] B008", '"And the picture you develop here will be one of our tools throughout the rest of the series."',
     "Full table held, then clearing: WORDS/numbers/paper fade, book closes, sign gone, Google laptop replaced by blank CRT; empty-centre hold; pale ceramic tray lands centre table after the line.",
     "src/B008.md:32,51-71"),
    ("[35.3s-] B009 hinge", '"Let\'s try the simplest thing."',
     "Opening sentence of B009 only, as hinge: closed book left, celadon tray centre, static wide; the camera push/crane to the overhead tray follows after this line.",
     "src/B009.md:18-33,40; final_script.json:83-85"),
]
OPEN_ITEMS = [
    "OPEN - times in the table are beat chapter spans from oned timeline.json, not speech-onset times; speech-anchored times pending Ravi frame index (r-107 B).",
    "OPEN - boundary: \"Let's try the simplest thing.\" is B009's opening sentence, not part of B008; the tray already lands inside B008 and the camera push begins at B009. Shown here as a hinge panel only; needs Hadi/Ravi ruling reconciling the prose boundary with beat numbers.",
    "OPEN - B006 wording variant: final/live \"Before the answer appears, try to find the next move.\" (used on the collage) vs oned package \"See if you can find the next move before it appears on the screen.\" (oned/transcript.txt:11).",
    "OPEN - B007 wording variant: final/Hadi-reverted \"...behind the language model that researchers at Google built.\" (used on the collage) vs oned/voice-07 \"...behind the transformers that researchers at Google built.\"; no clean take of the final wording exists (src/B007.md:38).",
    "OPEN - panels pending Ravi live-player renders per r-107 A/B: this v1 uses oned beat-PDF stills (1152x648; B009 1280x720), Entry/Middle/Handoff instants only, no mid-motion frames.",
    "OPEN - B001 MEANING prop vs no-meaning note: beat file says no MEANING prop in B001, only the spoken word (src/B001.md, transcript-beats.md); the oned B001 handoff still nevertheless shows MEANING settled on the table. Panel kept as the real frame; conflict not resolved here.",
]

def desc_pages():
    pages, page = [], None
    d = None; y = 0
    cols = [(60, 300), (380, 760), (1180, 880), (2100, 440)]  # x, width
    def new_page(first=False):
        nonlocal page, d, y
        page = Image.new("RGB", (W, H), (252, 250, 244))
        d = ImageDraw.Draw(page)
        d.text((60, 42), "Unit 1 - written description (B001-B008 + B009 hinge)" if first
               else "Unit 1 - written description (continued)", font=font(46), fill=INK)
        y = 130
        for (x, w), head in zip(cols, ["[time] beat", "exact line", "on screen / what moves", "source cite"]):
            d.text((x, y), head, font=font(34), fill=(110, 90, 60))
        y += 56
        d.line([60, y, W - 60, y], fill=INK, width=4); y += 18
    new_page(first=True)
    for row in ROWS:
        cells = [wrap(d, c, font(32, bold=(i == 0)), cols[i][1] - 24) for i, c in enumerate(row)]
        rh = max(len(c) for c in cells) * 40 + 22
        if y + rh > H - 60:
            pages.append(page); new_page()
        for i, lines in enumerate(cells):
            for j, line in enumerate(lines):
                d.text((cols[i][0], y + j * 40), line, font=font(32, bold=(i == 0)), fill=INK)
        y += rh
        d.line([60, y - 14, W - 60, y - 14], fill=(200, 190, 170), width=2)
    # OPEN items
    y += 26
    if y > H - 420:
        pages.append(page); new_page()
    d.text((60, y), "OPEN items", font=font(46), fill=INK); y += 74
    for item in OPEN_ITEMS:
        lines = wrap(d, item, font(32, bold=False), W - 180)
        if y + len(lines) * 40 > H - 50:
            pages.append(page); new_page()
            d.text((60, y), "OPEN items (continued)", font=font(46), fill=INK); y += 74
        for line in lines:
            d.text((80, y), line, font=font(32, bold=False), fill=INK); y += 40
        y += 22
    pages.append(page)
    return pages

def main():
    pages = [collage_page(PANELS[0:4], LAYOUTS[0]),
             collage_page(PANELS[4:8], LAYOUTS[1]),
             collage_page(PANELS[8:11], LAYOUTS[2])]
    pages += desc_pages()
    pages[0].save(OUT, "PDF", save_all=True, append_images=pages[1:],
                  resolution=200.0, quality=90)
    print(f"wrote {OUT}: {len(pages)} pages, {os.path.getsize(OUT)} bytes")

if __name__ == "__main__":
    main()
