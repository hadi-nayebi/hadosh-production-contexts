# Compose SLOT_OPTIONS_collage.png/.pdf: options A-H, lettered, 3-word label each (Hadi 14:26 item 4).
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(D, 'slot_options')
LAB = {'A': 'Glass reel machine', 'B': 'Rotary dial bank', 'C': 'Property card shuffle', 'D': 'Brass lever panel',
       'E': 'Glass lottery drum', 'F': 'Mixing desk faders', 'G': 'Wireframe reel machine', 'H': 'Orbiting property orbs'}
HOW = {'A': 'reels spin, stop one by one', 'B': 'three knobs click round', 'C': 'cards fan, three drop down',
       'D': 'levers pull, words light', 'E': 'balls tumble, three roll out', 'F': 'sliders glide to new values',
       'G': 'glowing wire, inside-computer look', 'H': 'orbs circle, dock into sockets'}
lets = [l for l in 'ABCDEFGH' if os.path.exists(f'{S}/opt_{l}.png')]
tw, th = 800, 450; cols = 2; rows = (len(lets) + 1) // 2; pad = 30; head = 150; cap = 70
W = cols * tw + (cols + 1) * pad; H = head + rows * (th + cap + pad) + pad
im = Image.new('RGB', (W, H), (245, 240, 228)); dr = ImageDraw.Draw(im)
def F(n, b=False):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if b else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()
dr.text((pad, 24), 'Unit 6 · B059.1 "So let\'s choose a different three" — pick the device', font=F(40, True), fill=(30, 30, 30))
dr.text((pad, 84), 'Same scene for all: straight arrows from the local origin, faded grey grid, camera shifted to open the right side. Reply with a letter.', font=F(24), fill=(70, 70, 70))
for i, l in enumerate(lets):
    x = pad + (i % cols) * (tw + pad); y = head + (i // cols) * (th + cap + pad)
    im.paste(Image.open(f'{S}/opt_{l}.png').convert('RGB').resize((tw, th)), (x, y))
    dr.ellipse((x + 14, y + 14, x + 84, y + 84), fill=(245, 240, 228), outline=(30, 30, 30), width=4)
    dr.text((x + 49, y + 49), l, font=F(44, True), fill=(30, 30, 30), anchor='mm')
    dr.text((x, y + th + 10), f'{l} · {LAB[l]}', font=F(30, True), fill=(30, 30, 30))
    dr.text((x, y + th + 44), HOW[l], font=F(22), fill=(90, 90, 90))
im.save(f'{D}/SLOT_OPTIONS_collage.png'); im.save(f'{D}/SLOT_OPTIONS_collage.pdf', resolution=150)
print(len(lets), im.size)
