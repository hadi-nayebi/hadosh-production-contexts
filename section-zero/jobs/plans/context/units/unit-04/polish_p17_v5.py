#!/usr/bin/env python3
"""UPDF-99-U04 P17 polish BY CODE (no generator call): base = comic_v4/N17v4c-p16-composite-by-code.jpg (approved v4 P17).
(1) close ~3-char gap before ']' ; (2) second tick declined (no clean spot) ; (3) upward trial arrow declined (would cross the hull)."""
from PIL import Image, ImageDraw
import math
im = Image.open('comic_v4/N17v4c-p16-composite-by-code.jpg').convert('RGB')
# (1) bracket: move ']' 20 px left, refill vacated strip from empty tray to its right
br = im.crop((632, 545, 662, 592)); fill = im.crop((662, 545, 682, 592))
im.paste(fill, (642, 545)); im.paste(fill.crop((0,0,10,47)), (632, 545)); im.paste(br, (612, 545))
d = ImageDraw.Draw(im, 'RGBA')
TEAL = (38, 128, 112, 255); ORG = (232, 150, 70)
cx, cy = 830, 585
# (2) DECLINED: the existing corner square already fills the only free spot between the axes; an added L tick floated off the true corner (tested, /tmp/n17tick.png) -> left out, not trivial
# (3) DECLINED: any upward-leaning trial arrow from this corner crosses the houseboat hull (tested 02:59, /tmp/n17v5.png) -> optional, left out
im.save('comic_v5/N17v5-polish-by-code.jpg', quality=95)
