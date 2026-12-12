#!/usr/bin/env python3
"""Unit 1 comic-collage PDF builder v2 (Section Zero, 2026-12-12).
Hadi 12:50 defects + coordinator decisions: clouds smaller (auto-fit, splits
B003->2, B007->3, B008->2; measured in v2-measurements.md); cloud fill cream
#FFF8E7 alpha 0.90 exactly, outline/text opaque; dyslexic handwriting per
dyslexic-typography-spec.md (vendored OFL Patrick Hand/Kalam/Comic Neue in
fonts/, per-word hand/size variation, per-glyph seeded jitter, keywords
bigger/bold 1-3/cloud, small italic runs <=4 floor 46px, line height 1.5,
left ragged); frame fixes per frame-fixes-v2.md (crops/swaps, MEANING out of
1.3, DROP!/FLY! removed, disclosed code-drawn curl arrow overlay in 2.1, LLM
NOT drawn in). Collage: transcript balloons + minimal SFX only, no labels."""
import math, os, random, statistics
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

BASE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(BASE, "frames"); FONTS = os.path.join(BASE, "fonts")
OUT = os.path.join(BASE, "unit-01-comic-collage.pdf")
OUT2 = os.path.expanduser("~/workspace/your_files/unit-01-comic-collage-v2-20261212.pdf")
PREVIEW = os.path.join(BASE, "preview-v2")
W, H = 2600, 1463
INK = (26, 23, 18); PAPER = (246, 238, 220); CREAM = (255, 248, 231)
CLOUD_ALPHA = 230  # 0.90 exactly (230/255); STANDARDS alpha>=0.9 floor
FONT_FILES = {"patrick": "PatrickHand-Regular.ttf", "kalam": "Kalam-Regular.ttf",
              "kalam_bold": "Kalam-Bold.ttf", "comic": "ComicNeue-Regular.ttf",
              "comic_bold": "ComicNeue-Bold.ttf", "comic_italic": "ComicNeue-Italic.ttf"}
_cache = {}
def font(hand, size):
    key = (hand, int(round(size)))
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join(FONTS, FONT_FILES[hand]), key[1])
    return _cache[key]

# Markup: **keyword**, ~small~ italic function word.
PANELS = [
    dict(id="1.1 B001a", frame="b001-entry-0.00s.png", crop=None,
         text="Have ~you~ ever wondered ~how~ ~a~ **language** **model**",
         anchor=(80, 70), tail=(620, 430), sfx=None, B=54, maxw=700),
    dict(id="1.2 B001b", frame="b001-middle-2.63s.png", crop=(192, 162, 1056, 648),
         text="turns **words** ~into~ numbers",
         anchor=(1450, 85), tail=(1850, 560), sfx=None, B=56, maxw=640),
    dict(id="1.3 B001c", frame="b001-handoff-5.27s.png", crop=(107, 0, 1045, 528),
         text="without losing ~their~ **meaning?**",
         anchor=(180, 780), tail=(560, 1240), sfx=None, B=56, maxw=640),
    dict(id="1.4 B002", frame="b002-handoff-9.33s.png", crop=(192, 162, 1056, 648),
         text="Suppose ~I~ gave ~you~ every **word** ~in~ **English,** ~and~ asked ~you~ ~to~ do one **thing.**",
         anchor=(1420, 765), tail=(2050, 1150), sfx=None, B=54, maxw=760),
    dict(id="2.1 B003a", frame="b003-middle-11.97s.png", crop=(144, 108, 1104, 648),
         text="Turn each word ~into~ **numbers** ~in~ such ~a~ way",
         anchor=(80, 70), tail=(500, 500), sfx=None, B=56, maxw=640),
    dict(id="2.2 B003b", frame="b003-middle-11.97s.png", crop=None,
         text="~that~ ~a~ **computer** could understand what they **mean.**",
         anchor=(1450, 75), tail=(2050, 520), sfx=None, B=54, maxw=720),
    dict(id="2.3 B004", frame="b004-handoff-16.07s.png", crop=(288, 162, 1152, 648),
         text="Where would ~you~ **begin?**",
         anchor=(110, 775), tail=(700, 1180), sfx=("DRAW!", 980, 800, (190, 60, 90)), B=56, maxw=640),
    dict(id="2.4 B005", frame="b005-handoff-19.57s.png", crop=(288, 162, 1152, 648),
         text="~At~ ~a~ few **points,** ~we~ ~will~ stop just where ~that~ idea runs ~into~ **trouble.**",
         anchor=(1400, 785), tail=(2050, 1180), sfx=("FORK!", 2280, 1310, (90, 150, 60)), B=54, maxw=760),
    dict(id="3.1 B006", frame="b006-handoff-23.30s.png", crop=None,
         text="Before ~the~ **answer** appears, try ~to~ find ~the~ next **move.**",
         anchor=(80, 70), tail=(700, 500), sfx=None, B=54, maxw=720),
    dict(id="3.2 B007a", frame="b007-entry-23.33s.png", crop=None,
         text="Starting ~with~ ~what~ ~you~ already know about **words** ~and~ **numbers,**",
         anchor=(1430, 85), tail=(2050, 520), sfx=None, B=54, maxw=720),
    dict(id="3.3 B007b", frame="b007-middle-27.00s.png", crop=None,
         text="~you~ ~can~ discover some ~of~ ~the~ **reasoning** behind ~the~ **language** **model**",
         anchor=(100, 780), tail=(650, 1200), sfx=None, B=54, maxw=760),
    dict(id="3.4 B007c", frame="b007-handoff-30.63s.png", crop=None,
         text="~that~ researchers ~at~ **Google** built.",
         anchor=(1450, 765), tail=(2050, 1150), sfx=None, B=56, maxw=640),
    dict(id="4.1 B008a", frame="b008-entry-30.67s.png", crop=None,
         text="~And~ ~the~ **picture** ~you~ develop here ~will~ ~be~ one",
         anchor=(80, 70), tail=(700, 500), sfx=None, B=54, maxw=720),
    dict(id="4.2 B008b", frame="b008-middle-32.97s.png", crop=None,
         text="~of~ our **tools** throughout ~the~ rest ~of~ ~the~ **series.**",
         anchor=(1450, 85), tail=(2050, 520), sfx=("CLEAR!", 2280, 620, (120, 90, 180)), B=56, maxw=640),
    dict(id="4.3 B009 hinge", frame="b009-entry-35.30s-lets-try.png", crop=None,
         text="Let's try ~the~ **simplest** thing.",
         anchor=(930, 775), tail=(1300, 1150), sfx=None, B=54, maxw=640),
]
LAYOUTS = [
    [(40, 40, 1260, -0.7), (1340, 55, 1220, 0.6), (60, 745, 1220, 0.5), (1330, 730, 1230, -0.6)],
    [(45, 45, 1280, 0.6), (1365, 40, 1195, -0.7), (40, 740, 1240, -0.5), (1320, 750, 1240, 0.7)],
    [(40, 40, 1260, -0.6), (1340, 50, 1220, 0.6), (60, 745, 1220, 0.5), (1330, 730, 1230, -0.6)],
    [(40, 40, 1260, -0.6), (1340, 50, 1220, 0.6), (670, 735, 1260, 0.0)],
]
MEASUREMENTS = []

def paper():
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    for y in range(30, H, 56):
        for x in range(30 + (28 if (y // 56) % 2 else 0), W, 56):
            d.ellipse([x, y, x + 7, y + 7], fill=(232, 218, 188))
    return img

def paste_panel(page, frame, crop, x, y, w, rot):
    h = round(w * 9 / 16)
    im = Image.open(os.path.join(FRAMES, frame)).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.resize((w, h), Image.LANCZOS)
    framed = Image.new("RGBA", (w + 36, h + 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(framed)
    d.rectangle([6, 6, w + 30, h + 30], fill=(0, 0, 0, 90))
    d.rectangle([0, 0, w + 24, h + 24], fill=(255, 255, 255, 255))
    framed.paste(im, (12, 12))
    d.rectangle([0, 0, w + 24, h + 24], outline=INK + (255,), width=13)
    if rot: framed = framed.rotate(rot, expand=True, resample=Image.BICUBIC)
    page.paste(framed, (x, y), framed)
    return w, h

def curl_arrow(page):
    """Disclosed code-drawn WORDS->numbers curl overlay, panel 2.1,
    per frame-fixes-v2.md; stands in for transient 10.2-11.4s film arrow."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    p0, p1, p2, p3 = (450, 618), (520, 540), (600, 640), (648, 562); pts = []
    for i in range(61):
        t = i / 60; mt = 1 - t
        pts.append((mt**3*p0[0]+3*mt**2*t*p1[0]+3*mt*t**2*p2[0]+t**3*p3[0],
                    mt**3*p0[1]+3*mt**2*t*p1[1]+3*mt*t**2*p2[1]+t**3*p3[1]))
    d.line(pts, fill=INK + (255,), width=23, joint="curve")
    d.line(pts, fill=(46, 160, 80, 255), width=15, joint="curve")
    d.polygon([(672, 548), (622, 540), (634, 586)], fill=(46, 160, 80, 255),
              outline=INK + (255,), width=5)
    page.paste(Image.alpha_composite(page.convert("RGBA"), ov).convert("RGB"), (0, 0))

def parse_tokens(text):
    out = []
    for raw in text.split():
        if raw.startswith("**"): out.append((raw[2:-2], "keyword"))
        elif raw.startswith("~"): out.append((raw[1:-1], "small"))
        else: out.append((raw, "normal"))
    return out

def layout_cloud(panel):
    B, maxw = panel["B"], panel["maxw"]
    rng = random.Random("unit01-v2-" + panel["id"])
    words, prev = [], None
    for wi, (word, cls) in enumerate(parse_tokens(panel["text"])):
        r = random.Random(f"unit01-v2-{panel['id']}-{wi}")
        if cls == "keyword":
            hand, size = "kalam_bold", min(B * r.uniform(1.28, 1.38), 88)
        elif cls == "small":
            hand, size = "comic_italic", max(B * r.uniform(0.82, 0.90), 46)
        else:
            u = r.random()
            hand = "patrick" if u < 0.70 else ("kalam" if u < 0.90 else "comic")
            mult = r.uniform(0.94, 1.10)
            if prev is not None and abs(mult - prev) < 0.02:
                mult = max(0.94, min(1.10, prev + (0.03 if mult >= prev else -0.03)))
            prev, size = mult, B * mult
        tracking = r.uniform(0.03, 0.05) * size
        f = font(hand, size)
        words.append(dict(word=word, cls=cls, hand=hand, size=size, wi=wi,
                          tracking=tracking, slope=math.radians(r.uniform(-1.2, 1.2)),
                          width=sum(f.getlength(c) + tracking for c in word)))
    lines, cur, cur_w = [], [], 0.0
    for wd in words:
        gap = rng.uniform(0.32, 0.38) * B if cur else 0
        if cur and cur_w + gap + wd["width"] > maxw:
            lines.append(cur); cur, cur_w, gap = [], 0.0, 0
        cur.append(dict(wd, gap=gap)); cur_w += gap + wd["width"]
    if cur: lines.append(cur)
    line_ws, line_hs = [], []
    for line in lines:
        x = rng.uniform(0, 8)
        for wd in line:
            x += wd["gap"]; wd["x"] = x; x += wd["width"]
        line_ws.append(x); line_hs.append(1.5 * B)
    return lines, line_hs, int(max(line_ws) + 72), int(sum(line_hs) + 56), words

def draw_glyph(img, ch, hand, size, x, baseline, rot, hscale):
    f = font(hand, size); asc, desc = f.getmetrics(); pad = 14
    tw = int(f.getlength(ch)) + 2 * pad + 8
    tile = Image.new("RGBA", (tw, asc + desc + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((pad, pad), ch, font=f, fill=INK + (255,), anchor="la")
    if abs(hscale - 1) > 0.005:
        tile = tile.resize((max(1, int(tile.width * hscale)), tile.height), Image.BICUBIC)
    if abs(rot) > 0.05:
        tile = tile.rotate(rot, expand=True, resample=Image.BICUBIC)
    cx, cy = x + tw / 2 - pad, baseline - asc / 2 + desc / 2
    img.alpha_composite(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)))

def cloud(page, panel, pw, ph):
    lines, line_hs, cw, chh, words = layout_cloud(panel)
    x, y = panel["anchor"]
    mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
    cx, cy = x + cw / 2, y + chh / 2; tx, ty = panel["tail"]
    bx, by = cx + (tx - cx) * 0.30, cy + (ty - cy) * 0.38
    dx, dy = tx - bx, ty - by; L = max(math.hypot(dx, dy), 1)
    px, py = -dy / L * 34, dx / L * 34
    md.polygon([(bx + px, by + py), (bx - px, by - py), (tx, ty)], fill=255)
    pts = []
    for xx in range(x + 38, x + cw - 20, 64): pts += [(xx, y + 38), (xx, y + chh - 38)]
    for yy in range(y + 38, y + chh - 20, 64): pts += [(x + 38, yy), (x + cw - 38, yy)]
    for pxx, pyy in pts: md.ellipse([pxx - 38, pyy - 38, pxx + 38, pyy + 38], fill=255)
    md.rounded_rectangle([x + 14, y + 14, x + cw - 14, y + chh - 14], radius=52, fill=255)
    img = page.convert("RGBA")
    img.paste(Image.new("RGBA", (W, H), CREAM + (CLOUD_ALPHA,)), (0, 0),
              mask.point(lambda a: a * CLOUD_ALPHA // 255))
    dilated = mask.filter(ImageFilter.MaxFilter(13))
    ring = ImageChops.subtract(dilated, mask)
    img.paste(Image.new("RGBA", (W, H), INK + (255,)), (0, 0), ring)
    seen, prev_off, ty0 = set(), 0.0, y + 28
    for li, line in enumerate(lines):
        baseline = ty0 + line_hs[li] * 0.68
        for wd in line:
            gx, switches = x + 36 + wd["x"], 0
            for gi, ch in enumerate(wd["word"]):
                r = random.Random(f"unit01-v2-{panel['id']}-{wd['wi']}-{gi}")
                hand = wd["hand"]
                if ch.lower() in seen and wd["cls"] == "normal" and switches < 2 and r.random() < 0.5:
                    hand = {"patrick": "kalam", "kalam": "patrick", "comic": "patrick"}[hand]
                    switches += 1
                seen.add(ch.lower())
                gsize = max(44, wd["size"] * r.uniform(0.94, 1.06))
                rot = r.uniform(-1.5, 1.5) if wd["cls"] == "keyword" else r.uniform(-2.5, 2.5)
                off = max(prev_off - 0.06 * wd["size"],
                          min(prev_off + 0.06 * wd["size"], r.uniform(-0.045, 0.045) * wd["size"]))
                prev_off = off
                draw_glyph(img, ch, hand, gsize, gx,
                           baseline + off + math.tan(wd["slope"]) * (gx - x - 36 - wd["x"]),
                           rot, r.uniform(0.96, 1.04))
                gx += font(hand, gsize).getlength(ch) + wd["tracking"]
        ty0 += line_hs[li]
    page.paste(img.convert("RGB"), (0, 0))
    MEASUREMENTS.append(dict(id=panel["id"], words=len(words),
        keywords=sum(1 for w in words if w["cls"] == "keyword"), lines=len(lines),
        B=panel["B"], min_size=min(w["size"] for w in words),
        max_size=max(w["size"] for w in words), cloud=(cw, chh), panel=(pw, ph),
        pct=100.0 * cw * chh / (pw * ph)))

def sfx(page, word, x, y, colour):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = font("kalam_bold", 58); tw = d.textlength(word, font=f)
    cx, cy, rx, ry = x + tw / 2, y + 38, tw / 2 + 52, 68; star = []
    for i in range(24):
        ang = i * math.pi / 12; rr = 1.0 if i % 2 == 0 else 0.72
        star.append((cx + rx * rr * math.cos(ang), cy + ry * rr * math.sin(ang)))
    d.polygon(star, fill=colour + (255,), outline=INK + (255,), width=6)
    d.text((x, y), word, font=f, fill=(255, 255, 255, 255), stroke_width=3,
           stroke_fill=INK + (255,))
    page.paste(Image.alpha_composite(page.convert("RGBA"), ov).convert("RGB"), (0, 0))

def collage_page(panels, layout, arrow=False):
    page = paper()
    dims = [paste_panel(page, p["frame"], p["crop"], x, y, w, rot)
            for p, (x, y, w, rot) in zip(panels, layout)]
    if arrow: curl_arrow(page)
    for p, (pw, ph) in zip(panels, dims):
        cloud(page, p, pw, ph)
        if p["sfx"]: sfx(page, *p["sfx"])
    return page

ROWS = [
    ("[0.0-5.3s] B001", '"Have you ever wondered how a language model turns words into numbers without losing their meaning?"',
     "Film: static wide workshop; CRT reveals LLM, book opens, WORDS and NUMBERS land. Panels: CRT blank in stills; LLM reveal pending live render, not drawn in. MEANING excluded by crop in panel 1.3 (source still contains it).",
     "src/B001.md:17,117-127; final_script.json:3-5"),
    ("[5.3-9.4s] B002", '"Suppose I gave you every word in English, and asked you to do one thing."',
     "NUMBERS exits; dictionary sheets turn twice; ENGLISH flies out of the open book and settles front beside WORDS. Panel uses handoff still cropped, so ENGLISH reads settled, not flying.",
     "src/B002.md:20,58,92-101,127-135"),
    ("[9.4-14.6s] B003", '"Turn each word into numbers in such a way that a computer could understand what they mean."',
     "ENGLISH fades; green curl arrow WORDS -> numbers (transient in film); '1, 2, 3...' emerges at the computer and lands centre table. Panel 2.1 arrow is a disclosed code-drawn overlay; no existing still shows it.",
     "src/B003.md:20,55,115-122"),
    ("[14.6-16.1s] B004", '"Where would you begin?"',
     "Held tableau; blank card fades in centre-table; pencil flies in and draws a dark squiggle/arc on the card. Panel uses handoff still cropped: squiggle complete, pencil tip at stroke end.",
     "src/B004.md:39-47,50"),
    ("[16.1-19.6s] B005", '"At a few points, we will stop just where that idea runs into trouble."',
     "Junction ring travels along the drawn curve; route forks into two dashed branches; slow push-in. Panel cropped so fork card reads larger.",
     "src/B005.md:16,27-38,109-121"),
    ("[19.6-23.3s] B006", '"Before the answer appears, try to find the next move."',
     "Tableau held; LLM lettering fades on CRT; fork line draws itself on the CRT glass; tabletop fork stays visible.",
     "src/B006.md:28,37-45; final_script.json:53-55"),
    ("[23.3-30.7s] B007", '"Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built."',
     "WORDS/count pulse; CRT fork redraws; TRANSFORMER sign rises/lights; 'Google' appears on CRT. Line split across 3 clouds/panels (entry/middle/handoff stills) in v2.",
     "src/B007.md:36-38,61-71; final_script.json:63-65"),
    ("[30.7-35.3s] B008", '"And the picture you develop here will be one of our tools throughout the rest of the series."',
     "Clearing: WORDS/numbers/paper fade, book closes, sign gone, Google laptop replaced by blank CRT; empty-centre hold; tray lands after the line. Line split across 2 clouds/panels in v2.",
     "src/B008.md:32,51-71"),
    ("[35.3s-] B009 hinge", "\"Let's try the simplest thing.\"",
     "Opening sentence of B009 only, as hinge: closed book left, celadon tray centre, static wide; no CRT in frame. Camera push to overhead tray follows after this line.",
     "src/B009.md:18-33,40; final_script.json:83-85"),
]
OPEN_ITEMS = [
    "OPEN - Ravi live-player renders requested: t~2.0s (LLM reveal, panel 1.2), t~3.5s (WORDS+NUMBERS+LLM, no MEANING, replaces 1.3 crop), t~10.4s (real curl arrow held, retires code-drawn overlay in 2.1). Until then LLM is honestly absent and flagged, not faked.",
    "OPEN - MEANING clean frame: panel 1.3 crop (107,0,1045,528) excludes MEANING (and WORDS) by the crop edge; source still contains MEANING. Clean fix is the t~3.5s live render above.",
    "OPEN - arrow retire: 2.1 curl arrow is a disclosed code-drawn comic overlay standing in for the transient 10.2-11.4s film arrow; delete it when the t~10.4s render lands.",
    "OPEN - boundary: \"Let's try the simplest thing.\" is B009's opening sentence, not part of B008; tray already lands inside B008. Shown as hinge panel only; needs Hadi/Ravi ruling.",
    "OPEN - SFX sanction: DROP!/FLY! removed in v2. DRAW!/FORK!/CLEAR! kept as minimal comic SFX pending Hadi/Ravi ruling (transcript-only vs sanctioned SFX).",
    "OPEN - times in the table are beat chapter spans, not speech-onset times; speech-anchored times pending Ravi frame index.",
    "OPEN - B006/B007 wording variants: final/live wording used on collage; oned variants differ, no clean take of B007 final wording exists.",
]

def wrap_text(draw, text, f, maxw):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines

def desc_pages():
    pcts = [m["pct"] for m in MEASUREMENTS]
    summary = (f"V2 measured: cloud area median {statistics.median(pcts):.1f}% of panel "
               f"(v1 median 37.2%), max {max(pcts):.1f}% (v1 max 53.1%), min {min(pcts):.1f}%. "
               f"Fill cream #FFF8E7 alpha 0.90 (v1 opaque white 1.00); ink #1A1712 contrast "
               f"~15:1 at alpha 0.90 over a dark frame (target 7:1, floor 4.5:1). Base B 54-56px, "
               f"keywords to {max(m['max_size'] for m in MEASUREMENTS):.0f}px, smallest word "
               f"{min(m['min_size'] for m in MEASUREMENTS):.0f}px (floor 46). See v2-measurements.md.")
    sections = [
        ("V2 changes (Hadi 12:50 defects)", [
            "Clouds smaller: auto-fit width, tighter padding, smaller scallops; B003 split into 2 clouds, B007 into 3, B008 into 2 (extra panels, exact transcript, order preserved).",
            "Cloud background more transparent: cream #FFF8E7 at alpha 0.90 exactly (Hadi transparency + STANDARDS alpha>=0.9 floor); outline and text opaque, a little of the frame shows through.",
            "Dyslexic handwriting variation: Patrick Hand / Kalam / Comic Neue (vendored OFL fonts), letters in multiple versions (hand-switching + per-glyph jitter), word sizes/fonts not uniform, keywords bigger and bold, small italic function-word runs, line height 1.5, left ragged.",
            "MEANING removed: panel 1.3 cropped above the WORDS/MEANING row; DROP! removed. Words->numbers arrow visible: disclosed code-drawn curl overlay in panel 2.1. ENGLISH/pencil/fork: frame swaps + zoom crops (1.4, 2.3, 2.4, 1.2).",
            summary]),
        ("Research cites (summary; full spec dyslexic-typography-spec.md)", [
            "British Dyslexia Association Dyslexia Style Guide 2018: sans incl. Comic Sans, letter/word spacing, 1.5 line spacing, left align, bold emphasis, dark-not-black on cream-not-white, avoid italics/caps (italics here only short small runs per Hadi, floored 46px).",
            "WCAG 1.4.3/1.4.6 contrast 4.5:1 floor / 7:1 target; local STANDARDS/LEGIBILITY plaque alpha >=0.9, cap-height/clutter limits behind cloud targets (<=25% typical, 30% hard max, <=18% short lines).",
            "Comic lettering ~25 words/balloon pulled well below here (target 6-12, hard max 15) for one dyslexic reader; specialist dyslexia fonts show no reliable benefit, spacing drives gains."]),
        ("OPEN items", OPEN_ITEMS)]
    pages, cols = [], [(60, 300), (380, 760), (1180, 880), (2100, 440)]
    state = {}
    def new_page(title):
        state["page"] = Image.new("RGB", (W, H), (252, 250, 244))
        state["d"] = ImageDraw.Draw(state["page"])
        state["d"].text((60, 42), title, font=font("kalam_bold", 46), fill=INK)
        state["y"] = 130
    new_page("Unit 1 - written description (B001-B008 + B009 hinge) - v2")
    d, y = state["d"], state["y"]
    for (x, w), head in zip(cols, ["[time] beat", "exact line", "on screen / what moves", "source cite"]):
        d.text((x, y), head, font=font("patrick", 34), fill=(110, 90, 60))
    y += 56; d.line([60, y, W - 60, y], fill=INK, width=4); y += 18
    for row in ROWS:
        cells = [wrap_text(d, c, font("patrick", 32), cols[i][1] - 24) for i, c in enumerate(row)]
        rh = max(len(c) for c in cells) * 46 + 22
        if y + rh > H - 60:
            pages.append(state["page"]); new_page("Unit 1 - written description (continued)")
            d, y = state["d"], state["y"]
        for i, lines in enumerate(cells):
            for j, line in enumerate(lines):
                d.text((cols[i][0], y + j * 46), line, font=font("patrick", 32), fill=INK)
        y += rh; d.line([60, y - 14, W - 60, y - 14], fill=(200, 190, 170), width=2)
    for title, items in sections:
        if y > H - 300:
            pages.append(state["page"]); new_page("Unit 1 - v2 notes (continued)"); d, y = state["d"], state["y"]
        y += 30; d.text((60, y), title, font=font("kalam_bold", 42), fill=INK); y += 68
        for item in items:
            lines = wrap_text(d, "- " + item, font("patrick", 32), W - 180)
            if y + len(lines) * 46 > H - 50:
                pages.append(state["page"]); new_page("Unit 1 - v2 notes (continued)"); d, y = state["d"], state["y"]
            for line in lines:
                d.text((80, y), line, font=font("patrick", 32), fill=INK); y += 46
            y += 18
    pages.append(state["page"])
    return pages

V1_PCT = {"1.1": 34.6, "1.2": 27.8, "1.3": 27.1, "1.4": 39.4, "2.1": 44.3, "2.2": 44.3,
          "2.3": 28.8, "2.4": 37.2, "3.1": 38.2, "3.2": 53.1, "3.3": 53.1, "3.4": 53.1,
          "4.1": 49.7, "4.2": 49.7, "4.3": 34.5}
def write_measurements():
    pcts = [m["pct"] for m in MEASUREMENTS]
    out = ["# Unit 1 comic PDF v2 — cloud measurements (before/after)", "",
           "Measured from `build_pdf.py` v2 geometry after build (cloud bbox incl.",
           "scallops ÷ panel area; same measure as `cloud-measurements-v1.md`).",
           "Targets: ≤25% typical, 30% hard max, ≤18% short lines; fill cream",
           "#FFF8E7 alpha 0.90 exactly, outline/text opaque; ink #1A1712 on cream",
           "≈16.9:1 solid, ~15:1 composited at alpha 0.90 over a dark frame",
           "(WCAG target 7:1, floor 4.5:1). B 54–56px, keywords 1.28–1.38×B",
           "Kalam Bold (cap 88px), small italic floor 46px, line height 1.5,",
           "tracking 0.03–0.05em, word spacing 0.32–0.38em. Fonts vendored OFL",
           "in `fonts/`: Patrick Hand, Kalam + Bold, Comic Neue + Bold/Italic",
           "(Google Fonts GitHub raw; licence files beside each family).", "",
           "| panel | words | kw | lines | B px | word px min–max | cloud px | panel px | v1 % | v2 % |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for m in MEASUREMENTS:
        out.append(f"| {m['id']} | {m['words']} | {m['keywords']} | {m['lines']} | {m['B']} | "
                   f"{m['min_size']:.0f}–{m['max_size']:.0f} | {m['cloud'][0]}×{m['cloud'][1]} | "
                   f"{m['panel'][0]}×{m['panel'][1]} | {V1_PCT[m['id'][:3]]:.1f}% | **{m['pct']:.1f}%** |")
    out += ["", f"- V2 cloud % of panel: min {min(pcts):.1f}%, median {statistics.median(pcts):.1f}%, "
            f"mean {statistics.mean(pcts):.1f}%, max {max(pcts):.1f}% "
            "(v1: min 27.1%, median 37.2%, mean 37.7%, max 53.1%).",
            "- Splits: B003 v1 44.3% one cloud → 2; B007 v1 53.1% → 3; B008 v1 49.7% → 2.",
            "  V1 % repeats per split panel for comparison.",
            "- Alpha: v1 1.00 opaque white → v2 0.90 cream (230/255), outline/text opaque.",
            "- Font: v1 DejaVu Sans Bold uniform 42–72px → v2 handwriting mix, B 54–56px,",
            "  per-word variation, smallest word ≥46px, largest keyword ≤88px.", ""]
    with open(os.path.join(BASE, "v2-measurements.md"), "w") as fh:
        fh.write("\n".join(out))

def main():
    pages = [collage_page(PANELS[0:4], LAYOUTS[0]),
             collage_page(PANELS[4:8], LAYOUTS[1], arrow=True),
             collage_page(PANELS[8:12], LAYOUTS[2]),
             collage_page(PANELS[12:15], LAYOUTS[3])]
    pages += desc_pages()
    os.makedirs(os.path.dirname(OUT2), exist_ok=True); os.makedirs(PREVIEW, exist_ok=True)
    for i, p in enumerate(pages, 1):
        p.resize((1300, 732), Image.LANCZOS).save(os.path.join(PREVIEW, f"page-{i}.png"))
    for out in (OUT, OUT2):
        pages[0].save(out, "PDF", save_all=True, append_images=pages[1:],
                      resolution=200.0, quality=90)
    write_measurements()
    print(f"wrote {OUT} + {OUT2}: {len(pages)} pages, {os.path.getsize(OUT)} bytes, "
          f"{len(MEASUREMENTS)} panels/clouds")
    for m in MEASUREMENTS:
        print(f"  {m['id']}: {m['words']}w {m['lines']} lines {m['cloud'][0]}x{m['cloud'][1]} "
              f"= {m['pct']:.1f}% panel, sizes {m['min_size']:.0f}-{m['max_size']:.0f}px")

if __name__ == "__main__":
    main()
