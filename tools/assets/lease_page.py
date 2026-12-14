"""The printed page of U2's long document (L10 'a long document, a summary'): a one-page residential lease,
set in IBM Plex Serif like a real agreement. Written for this film; no real person, address or party.

Writes tools/blender/textures/lease_page.png (1440x1920, the sheet's texture in tools/blender/u2_objects.py) and
tools/blender/textures/lease_page.json: the boxes of the three clauses the summary takes (as fractions of the page,
x and y from the top left), and the top of the empty band where the summary is written.
Usage: python3 tools/assets/lease_page.py"""
import json, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'blender', 'textures')
SERIF = '/home/claude/tools/fonts/ttf/IBMPlexSerif-Regular.ttf'
SERIF_B = '/home/claude/tools/fonts/ttf/IBMPlexSerif-Bold.ttf'
for p in (SERIF, SERIF_B):
    if not os.path.exists(p): raise SystemExit('missing font ' + p)
W, H, M = 1440, 1920, 120
paper = (238, 233, 222); ink = (38, 36, 40)
im = Image.new('RGB', (W, H), paper); d = ImageDraw.Draw(im)
fh = ImageFont.truetype(SERIF_B, 54); fb = ImageFont.truetype(SERIF, 30); fbb = ImageFont.truetype(SERIF_B, 30); fs = ImageFont.truetype(SERIF, 24)
d.text((W / 2, 150), 'RESIDENTIAL LEASE AGREEMENT', font=fh, fill=ink, anchor='mm')
d.line((M, 205, W - M, 205), fill=ink, width=3)
paras = [
 ('', 'This Residential Lease Agreement is made between the Landlord and the Tenant named in Schedule A, for the home at the address listed there, on the terms below.'),
 ('1. TERM. ', 'The lease runs for [a term of 12 months] from the start date in Schedule A, and ends on the last day of the twelfth month.'),
 ('2. RENT. ', 'The monthly rent is set out in Schedule A. [Rent is due on the 1st] of each month, paid in advance, and is late after the 5th.'),
 ('3. DEPOSIT. ', "A deposit equal to one month's rent is held by the Landlord and returned within 30 days after the Tenant moves out, less lawful deductions."),
 ('4. UTILITIES. ', 'The Tenant pays for electricity, gas, water and internet unless Schedule A says otherwise.'),
 ('5. NOTICE. ', "Either party may end this lease at the end of the term by giving at least [60 days' written notice] to the other party."),
 ('6. USE AND CARE. ', 'The home is to be used as a private residence only. The Tenant keeps it clean and reports any damage promptly.'),
 ('7. ENTRY. ', "The Landlord may enter with 24 hours' notice, except in an emergency."),
]
y = 260; LEAD = 46; keys = []
for head, body in paras:
    words = [(head, fbb, False)] if head else []
    hl = False
    for w in body.split(' '):
        s = w
        if s.startswith('['): hl = True; s = s[1:]
        end = s.endswith(']') or s.endswith('],') or s.endswith('].')
        s = s.replace(']', '')
        words.append((s + ' ', fb, hl))
        if end: hl = False
    x = M; cur = None
    for text, font, h in words:
        wpx = d.textlength(text, font=font)
        if x + wpx > W - M + 2: x = M; y += LEAD
        if h:
            if cur and cur['y'] == y: cur['x1'] = x + d.textlength(text.rstrip(), font=font)
            else: cur = {'x0': x, 'x1': x + d.textlength(text.rstrip(), font=font), 'y': y}; keys.append(cur)
        else: cur = None if not h else cur
        d.text((x, y), text, font=font, fill=ink); x += wpx
    y += LEAD + 18
body_end = y
# signature block at the foot of the page
for i, who in enumerate(('Landlord', 'Tenant')):
    x0 = M + i * (W - 2 * M) / 2
    d.line((x0, H - 190, x0 + 520, H - 190), fill=ink, width=2); d.text((x0, H - 175), who + ' signature and date', font=fs, fill=ink)
d.text((W / 2, H - 70), 'Page 1 of 1', font=fs, fill=ink, anchor='mm')
os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, 'lease_page.png'))
info = {'size': [W, H], 'keys': [[round(k['x0'] / W, 4), round(k['y'] / H, 4), round((k['x1'] - k['x0']) / W, 4), round(38 / H, 4)] for k in keys],
        'summary_top': round((body_end + 30) / H, 4), 'summary_bottom': round((H - 240) / H, 4),
        'why': 'clauses 1, 2 and 5 hold the three facts the summary keeps (term, rent day, notice); boxes are fractions of the page from its top left'}
json.dump(info, open(os.path.join(OUT, 'lease_page.json'), 'w'), indent=1); print(info)
