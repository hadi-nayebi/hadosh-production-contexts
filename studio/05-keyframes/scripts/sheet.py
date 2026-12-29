"""Contact sheet of the key frames in film order, the line's words and the shot under each (keyframes-sheet.jpg)."""
import glob, os, json, textwrap
from PIL import Image, ImageDraw, ImageFont
ROOT = '/home/claude/q4/wt/studio/05-keyframes'
# round 3: each frame's camera from measure3/KFnn.json (r3run.py), its time in m:ss.s
M = {}
for _p in glob.glob(os.path.join(ROOT, 'measure3', 'KF*.json')):
    _m = json.load(open(_p)); _m['t'] = '%d:%04.1f' % (int(_m['t'] // 60), _m['t'] % 60)
    M[os.path.basename(_p)[:4]] = _m
CAP = {
 'KF01': ('1 "Did you know?"', 'Her window at the river mouth, 40 deg off: she types; the question in the opening'),
 'KF02': ('2 "Three point two quadrillion tokens..."', 'Rising from her window: her line climbs toward the hero cloud up the river'),
 'KF03': ('3 "A token is a word, or a piece of one."', 'Over the river mouth: the line splits into tokens on its way to the cloud'),
 'KF04': ('4 "...Google alone, by Google\'s own count."', 'Out at sea: one hero cloud over the city; headland, station'),
 'KF05': ('5 "...grew by more than 300 times in two years."', 'May 2024: one small cloud (1/333 of today\'s) where the hero will stand'),
 'KF06': ('6-7 "...usable public text... 300 trillion tokens."', 'Pages rise from coastal windows in streams to the strip at the cloud\'s foot'),
 'KF07': ('8 "That\'s about a tenth of Google\'s monthly volume."', 'The whole cloud from the sea; the strip at its face\'s foot: a tenth'),
 'KF08': ('9-10 "...more than ten times the estimated..."', '10 2/3 copies stacked on the face between its buttresses, top on its top line'),
 'KF09': ('11 "The same words, passing through again..."', 'Along the rows: each comes out of one buttress and goes into the other'),
 'KF10': ('12-13 "...every token of it goes to work."', 'Her roof: three threads arc in from the cloud\'s base onto her skylights'),
 'KF11': ('14 "A search comes back as a written answer."', 'Her room, closest: the answer in the opening, rail under the desk'),
 'KF12': ('15 "A voice becomes text;"', 'Next door: she speaks at the rail in profile; rings, then words'),
 'KF13': ('16 "a long document, a summary."', 'Lower, looking up: the lease pages leave past the window head'),
 'KF14': ('17 "Words written in one language..."', 'He holds the card to the light; Spanish lifts, English forms'),
 'KF15': ('18-19 "...millions of hours of speech become text."', 'Lifting off: rings become words along the north bank'),
 'KF16': ('20-21 "Billions of searches... One stream..."', 'Over the mouth: the one cloud raining on every roof under it'),
 'KF17': ('22 "If the electron stream... token stream..."', 'Station left, hero cloud right: current and one token stream reach one office'),
 'KF18': ('23 "...humanity, with its machines... this scale."', 'Climbing from the sea: the cloud over city, harbour, station, ships'),
 'KF19': ('23-24 "...this scale. Think about it."', 'Above: our coast, the hero cloud over the city, lights beyond'),
 'KF20': ('25 "If the industrial revolution multiplied..."', 'The industrial grid: blue-white lines between the towns'),
 'KF21': ('25 "...a cognitive revolution..."', 'Each town\'s own small cloud on its honey thread to the horizon'),
 'KF22': ('26 "What set this in motion?"', 'The rewind: threads climb away; one stays on the 2017 building'),
 'KF23': ('27 "The trail leads back to a paper from 2017:"', 'The lane: the thread into the two lit windows'),
 'KF24': ('28 "Attention Is All You Need."', 'Over his shoulder: the title, his thumb, a pencil mark'),
 'KF25': ('29 "...understand and translate... holy grail."', 'The room: she writes the third translation; the team'),
 'KF26': ('30 "...predict the next word..."', 'Her marker on the p of "cup", the blank filled'),
 'KF27': ('31 "So a team at Google built a new architecture..."', 'The attention motif first, then the stacks; she draws beside them'),
 'KF28': ('32 "...which earlier words mattered..."', 'Arcs from "poured", "coffee", "her" land on "cup"'),
 'KF29': ('33 "The Transformer was born..."', 'The board glows; words stream in over their heads'),
 'KF30': ('34 "Today, it is the T in ChatGPT."', 'The glyph rides the motes into a newborn cloud; a thread to today'),
 'KF31': ('35 "...how one ability grew into another:"', 'One thread to the lane, then a branching flow across the town'),
 'KF32': ('36 "...became agentic systems doing jobs."', 'The harbour: threads land on the office, crane, truck, train'),
 'KF33': ('37 "...from 2017 to today..."', 'Up the river from the mouth: her block near, the old town far'),
 'KF34': ('38 "how to use it, and how to live through it."', 'Her neighbours at dinner, the rail below the table'),
 'KF35': ('39 "And we\'ll begin with a simple question:"', 'Her again, closer: one word typed, "river"'),
 'KF36': ('40 "how could a computer turn a word into numbers..."', 'From the south quay: "river" rises over the water'),
}
files = sorted(glob.glob(os.path.join(ROOT, 'thumbs', 'KF*.png')))
cols, TW, TH, CH = 6, 480, 270, 66
rows = (len(files) + cols - 1) // cols
im = Image.new('RGB', (cols * TW + (cols + 1) * 8, rows * (TH + CH) + 70), (24, 23, 28))
d = ImageDraw.Draw(im)
fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
fr = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
d.text((10, 14), 'Quadrillion - key frames ROUND 3 (style bible kit, Cycles painted light, 1920x1080, 16 spp; one hero cloud in Acts 1-3), film order. Film clock = v8 take + 1.600 s', fill=(235, 230, 220), font=fb)
d.text((10, 38), 'Each tile: KF, film time, lens, camera height; the line; the shot.', fill=(180, 176, 170), font=fr)
for k, f in enumerate(files):
    key = os.path.basename(f)[:4]
    x = 8 + (k % cols) * (TW + 8); y = 64 + (k // cols) * (TH + CH)
    im.paste(Image.open(f).convert('RGB').resize((TW, TH), Image.LANCZOS), (x, y))
    m = M.get(key, {})
    d.text((x, y + TH + 4), '%s  %s  %smm  h %sm' % (key, m.get('t', ''), m.get('lens', ''), int(round(m.get('height', 0)))), fill=(240, 205, 140), font=fb)
    ln, shot = CAP.get(key, ('', ''))
    d.text((x, y + TH + 24), textwrap.shorten(ln, 62), fill=(230, 226, 216), font=fr)
    d.text((x, y + TH + 42), textwrap.shorten(shot, 66), fill=(170, 168, 160), font=fr)
im.save(os.path.join(ROOT, 'keyframes-sheet.jpg'), quality=90)
print(im.size)
