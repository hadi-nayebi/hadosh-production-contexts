"""Compose the figure design sheet: the cast at window scale, a close view of her, the people as SF7 sees them."""
from PIL import Image, ImageDraw, ImageFont
import os
D = os.path.dirname(os.path.abspath(__file__))+'/..'
F = '/home/claude/q4/wt/assets/fonts/Lora-SemiBold.ttf'
wide = Image.open(D+'/figures/figure_sheet.png').convert('RGB').crop((0, 360, 1920, 700))
close = Image.open(D+'/figures/figure_close.png').convert('RGB').crop((250, 140, 1700, 900))
sf7 = Image.open(D+'/frames/sf7_0045.png').convert('RGB').crop((250, 300, 1560, 800))
W = 1920
sheet = Image.new('RGB', (W, 60+340+20+760+20+500+40), (32, 28, 30))
d = ImageDraw.Draw(sheet)
f1 = ImageFont.truetype(F, 30); f2 = ImageFont.truetype(F, 20)
d.text((20, 14), 'Quadrillion - figure design sheet v3 (stage 3): one design for every person in the film', fill=(243, 230, 200), font=f1)
y = 60
sheet.paste(wide, (0, y)); y += 340+20
sheet.paste(close.resize((int(1450*0.96), int(760*0.96))), (0, y))
notes = ['Soft, simple, general-audience people,', 'seen through windows at 130-500 px tall.', '',
         'Rounded forms that merge (metaballs),', 'never rigid parts on show.', '',
         'About 6.5 heads tall; neck, shoulders', 'wider than hips, mitten hands, shoes.', '',
         'Face: two dot eyes and a small mouth', 'line (enough to smile at 30-40 px).', '',
         'Hair mass tells people apart:', 'bun, curls, crop, bob, grey fringe.', '',
         'One warm muted top and one bottom', 'colour each, a step lighter than', 'the dim room behind them.', '',
         'Pre-lit like the stage: the room', 'lamp warms them; never graded.', '',
         'The plan has no person in the 2017', 'office (the board writes itself).']
for i, t in enumerate(notes):
    d.text((1440, y+10+i*29), t, fill=(220, 208, 186), font=f2)
y += 760+20
sheet.paste(sf7, (int((W-1310)/2), y))
d.text((20, y+10), 'As SF7 (0:45)', fill=(220, 208, 186), font=f2)
d.text((20, y+40), 'sees them', fill=(220, 208, 186), font=f2)
sheet.save(D+'/figures/figure_design_sheet.jpg', quality=92)
print(sheet.size)
