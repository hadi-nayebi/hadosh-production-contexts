#!/usr/bin/env python3
"""Render a simple Markdown file to a large-print PDF (PIL). Tables become cards.
Usage: md_to_pdf_cards.py in.md out.pdf"""
import sys, re
from PIL import Image, ImageDraw, ImageFont

W, H, M = 1240, 1754, 80          # A4 at 150 dpi
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
fonts = {k: ImageFont.truetype(FB if b else F, s) for k, (s, b) in {
    "h1": (44, True), "h2": (36, True), "h3": (30, True), "b": (25, False), "bb": (25, True),
    "small": (21, False)}.items()}
INK, MUTED, ACC, CARD, LINE = (25, 25, 30), (90, 90, 100), (20, 90, 160), (243, 240, 232), (200, 195, 185)

def clean(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t); t = re.sub(r"\*(.+?)\*", r"\1", t)
    return t.replace("`", "").strip()

pages, img, d, y = [], None, None, 0
def newpage():
    global img, d, y
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); y = M; pages.append(img)
def wrap(text, font, width):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=font) <= width: line = t
        else:
            if line: out.append(line)
            line = w
    if line: out.append(line)
    return out or [""]
def need(h):
    if y + h > H - M: newpage()
def text(t, font, x=M, color=INK, gap=10, width=None):
    global y
    width = width or (W - x - M)
    for ln in wrap(t, font, width):
        lh = font.size + gap
        need(lh); d.text((x, y), ln, font=font, fill=color); y += lh

def card(header, row):
    global y
    title = clean(row[0]); lines = []
    for h, v in zip(header[1:], row[1:]):
        v = clean(v)
        if v: lines.append((clean(h), v))
    iw = W - 2 * M - 40
    # measure
    hgt = len(wrap(title, fonts["bb"], iw)) * 35 + 20
    for h, v in lines: hgt += len(wrap(f"{h}: {v}", fonts["b"], iw)) * 35 + 6
    hgt += 20
    need(min(hgt, H - 2 * M))
    top = y; d.rounded_rectangle((M, top, W - M, top + hgt), 14, fill=CARD, outline=LINE, width=2)
    y = top + 16
    text(title, fonts["bb"], M + 20, ACC, width=iw)
    for h, v in lines:
        y += 6
        lab = h + ": "
        first = True
        for ln in wrap(lab + v, fonts["b"], iw):
            need(35)
            if first:
                d.text((M + 20, y), lab, font=fonts["bb"], fill=INK)
                d.text((M + 20 + d.textlength(lab, font=fonts["bb"]), y), ln[len(lab):], font=fonts["b"], fill=INK)
                first = False
            else:
                d.text((M + 20, y), ln, font=fonts["b"], fill=INK)
            y += 35
    y = top + hgt + 18

def main(src, out):
    global y
    newpage()
    lines = open(src, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].rstrip()
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells): rows.append(cells)
                i += 1
            for r in rows[1:]: card(rows[0], r)
            continue
        if s.startswith("# "): text(clean(s[2:]), fonts["h1"], gap=14); y += 6
        elif s.startswith("## "):
            y += 14; need(120); text(clean(s[3:]), fonts["h2"], color=ACC, gap=12); y += 4
        elif s.startswith("### "): y += 8; need(100); text(clean(s[4:]), fonts["h3"], gap=12)
        elif s.startswith("---"): y += 8
        elif re.match(r"^\s*- ", s):
            ind = (len(s) - len(s.lstrip())) // 2
            x = M + 10 + ind * 36
            need(35); d.ellipse((x, y + 11, x + 10, y + 21), fill=ACC)
            text(clean(s.lstrip()[2:]), fonts["b"], x + 26)
            y += 4
        elif s.strip(): text(clean(s), fonts["b"]); y += 6
        else: y += 8
        i += 1
    for n, p in enumerate(pages, 1):
        ImageDraw.Draw(p).text((W - M - 140, H - 50), f"page {n} of {len(pages)}", font=fonts["small"], fill=MUTED)
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=150)
    print(out, len(pages), "pages")

main(sys.argv[1], sys.argv[2])
