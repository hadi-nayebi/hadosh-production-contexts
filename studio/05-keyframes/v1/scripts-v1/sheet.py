"""Contact sheet of the key frames in film order, the line's words and the shot under each (keyframes-sheet.jpg)."""
import glob, os, json, textwrap
from PIL import Image, ImageDraw, ImageFont
ROOT = '/home/claude/q4/wt/studio/05-keyframes'
M = json.load(open(os.path.join(ROOT, 'measure.json')))
CAP = {
 'KF01': ('1 "Did you know?"', 'Her French window at 3/4: she types; her question lifts into the opening'),
 'KF02': ('2 "Three point two quadrillion tokens..."', 'Crane in the river canyon: her line rises with words from every window'),
 'KF03': ('3 "A token is a word, or a piece of one."', 'Under the deck: the line splits into honey tokens at the base'),
 'KF04': ('4 "...Google alone, by Google\'s own count."', 'Pulled out to sea: the cliff of cloud recedes up the coast, no end'),
 'KF05': ('5 "...grew by more than 300 times in two years."', 'May 2024: the month a thin bright film over the coast; then the swell'),
 'KF06': ('6-7 "...usable public text... 300 trillion tokens."', 'Pages leave the coast\'s windows and gather into the strip at the foot'),
 'KF07': ('8 "That\'s about a tenth of Google\'s monthly volume."', 'The whole wall at 3/4 from mid-height; the strip at its foot, a tenth'),
 'KF08': ('9-10 "...more than ten times the estimated..."', 'Ten and two-thirds identical copies stand in one column on the face'),
 'KF09': ('11 "The same words, passing through again..."', 'The push past the column: the same snippets, row on row'),
 'KF10': ('12-13 "...every token of it goes to work."', 'First rain from the ceiling lands on her roof\'s skylights'),
 'KF11': ('14 "A search comes back as a written answer."', 'Her room: the answer forms in the opening; she looks up'),
 'KF12': ('15 "A voice becomes text;"', 'Next door: she speaks into her phone; the rings become words'),
 'KF13': ('16 "a long document, a summary."', 'The lease pages fan up off the laptop; two lines come back'),
 'KF14': ('17 "Words written in one language..."', 'His postcard\'s Spanish lifts and is read in English'),
 'KF15': ('18-19 "...millions of hours of speech become text."', 'Lifting off: speech arcs and rising words along both banks'),
 'KF16': ('20-21 "Billions of searches... One stream..."', 'Over the river mouth: one ceiling feeding every roof'),
 'KF17': ('22 "If the electron stream... token stream..."', 'The station at the canal; its current into the city; the rain behind'),
 'KF18': ('23 "...humanity, with its machines... this scale."', 'Climbing beside the wall: its full height; the city a sliver below'),
 'KF19': ('23-24 "...this scale. Think about it."', 'Above: the deck over our coast; the bay and its towns beyond'),
 'KF20': ('25 "If the industrial revolution multiplied..."', '25 km: electric light across the land to the limb'),
 'KF21': ('25 "...a cognitive revolution..."', 'Honey lights grow inside the same towns; descending'),
 'KF22': ('26 "What set this in motion?"', 'The rewind: the deck breaks and lifts; one thread stays'),
 'KF23': ('27 "The trail leads back to a paper from 2017:"', 'The riverside lane: the ochre 2017 building, its lit window'),
 'KF24': ('28 "Attention Is All You Need."', 'Over his shoulder: the paper\'s title in his hands'),
 'KF25': ('29 "...understand and translate... holy grail."', 'The room opens: dictionaries, the team, the board of translations'),
 'KF26': ('30 "...predict the next word..."', 'She writes "cup" into the blank'),
 'KF27': ('31 "So a team at Google built a new architecture..."', 'The team draws the architecture: stacks and arrows'),
 'KF28': ('32 "...which earlier words mattered..."', 'The attention arcs from "coffee" and "poured" to "cup"'),
 'KF29': ('33 "The Transformer was born..."', 'The board lights; the old town\'s words stream in past the lens'),
 'KF30': ('34 "Today, it is the T in ChatGPT."', 'Outside: motes rise off the building into a newborn cloud'),
 'KF31': ('35 "...how one ability grew into another:"', 'The cloud grows over the city; today\'s towers downstream'),
 'KF32': ('36 "...became agentic systems doing jobs."', 'The deck spreads east; its rain goes to work to the coast'),
 'KF33': ('37 "...from 2017 to today..."', 'Trucking east: plaster gives way to stone and towers'),
 'KF34': ('38 "how to use it, and how to live through it."', 'Her neighbours at dinner: a dish passed, the son\'s reply'),
 'KF35': ('39 "And we\'ll begin with a simple question:"', 'Her window again: her message to meet by the river'),
 'KF36': ('40 "how could a computer turn a word into numbers..."', 'The opening frame, later: "river" rises over the river'),
}
files = sorted(glob.glob(os.path.join(ROOT, 'thumbs', 'KF*.png')))
cols, TW, TH, CH = 6, 480, 270, 66
rows = (len(files) + cols - 1) // cols
im = Image.new('RGB', (cols * TW + (cols + 1) * 8, rows * (TH + CH) + 70), (24, 23, 28))
d = ImageDraw.Draw(im)
fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
fr = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
d.text((10, 14), 'Quadrillion - layout key frames (grey box, Workbench, real cameras), film order. Film clock = v8 take + 1.600 s', fill=(235, 230, 220), font=fb)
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
