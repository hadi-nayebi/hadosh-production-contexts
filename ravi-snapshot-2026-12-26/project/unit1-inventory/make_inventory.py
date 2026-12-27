"""Build the Unit 1 visual inventory (CSV + Markdown) from curated events.
Frame data comes from anim.json (Blender fcurves, per-frame evaluated) and the
video difference scan (diff_cnt.npy / diff_mean.npy) of the Cut 13 film.
Unit 1 = film frames 1..1290, so unit-local frame == film frame.
"""
import csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
W = HERE.parent / 'work/cut13/Guide/Words.csv'
sys.path.insert(0, str(HERE.parent / 'work/cut13/opening/workshop'))
from cues import TAKES

words = [(int(r['Master frame']), r['Word'], r['Cue']) for r in csv.DictReader(open(W, encoding='utf-8-sig')) if r['Unit'] == '1']
takes = {b: (lo, hi) for b, lo, hi, _, _ in TAKES}

# (category, what happens, where on screen, start, end, blender source)
E = [
 # --- Screen / CRT
 ('CRT screen', 'Screen powers up: green glow brightens, then settles a little', 'Terminal, right', 57, 75, 'Material "CRT | Phosphor" Glow strength 0.58→2.6→1.22'),
 ('CRT screen', 'Green light spills onto the terminal case (power-up)', 'Terminal case, right', 57, 77, 'CRT case materials, Map Range (glow on bezel)'),
 ('Text on screen', '"LLM" types onto the screen, left to right', 'Terminal screen', 61, 76, 'Material "B001 | LLM | phosphor" reveal wipe'),
 ('CRT screen', 'Screen glow pulses brighter, then settles', 'Terminal screen', 420, 439, 'CRT | Phosphor Glow 1.22→2.8→1.22'),
 ('CRT screen', 'Green spill on the case pulses with the screen', 'Terminal case', 420, 439, 'CRT case materials, Map Range (glow on bezel)'),
 ('Text on screen', '"LLM" fades off the screen', 'Terminal screen', 710, 719, 'B001 | LLM | phosphor hide'),
 ('Screen drawing', 'Screen copies the pencil line: a curve draws across', 'Terminal screen', 717, 730, 'B006 | Two possibilities (appears F717–718) + "Echo | opening" draw'),
 ('Screen drawing', 'Orange ring pops in where the line splits', 'Terminal screen', 728, 733, 'Echo | junction scale 0→1'),
 ('Screen drawing', 'Two branches draw out from the split (up and down)', 'Terminal screen', 730, 742, 'Echo | fork + fork.001 draw'),
 ('Screen drawing', 'Yellow "next step" dot pops in at the end of the top branch', 'Terminal screen', 745, 752, 'B006 | next step scale 0→1'),
 ('Screen drawing', 'Fork diagram shrinks away', 'Terminal screen', 987, 998, 'B006 | Two possibilities scale 1→0'),
 ('Text on screen', '"Google" wipes onto the screen, top to bottom', 'Terminal screen', 999, 1012, 'B007 | Google | phosphor reveal'),
 ('Text on screen', '"Google" fades off the screen', 'Terminal screen', 1070, 1081, 'B007 | Google | phosphor hide'),
 ('CRT screen', 'Screen dims back to standby', 'Terminal screen', 1070, 1083, 'CRT | Phosphor Glow 1.22→0.58'),
 # --- Lamp
 ('Lamp / light', 'Light bulb grows into view above the terminal', 'Above terminal', 892, 905, 'B007 | Lamp scale 0→1'),
 ('Lamp / light', 'Bulb warms up and glows brighter', 'Above terminal', 893, 905, 'Bulb | opaline amber Glow 0.64→1.43'),
 ('Lamp / light', 'Warm amber light spills onto the terminal case', 'Terminal case', 895, 909, 'CRT case materials, Map Range (amber spill)'),
 ('Lamp / light', 'Bulb cools; its hot glint dims', 'Above terminal', 985, 999, 'Bulb Glow 1.43→0.49; Ember 2.1→0.73'),
 ('Lamp / light', 'Six light rays retract into the bulb', 'Around bulb', 986, 998, 'Ray..Ray.005 bevel start 0→1'),
 ('Lamp / light', 'Amber spill on the case fades out', 'Terminal case', 985, 998, 'CRT case materials, Map Range (amber spill)'),
 ('Lamp / light', 'Bulb shrinks away', 'Above terminal', 1034, 1051, 'B007 | Lamp scale 1→0'),
 # --- Room light
 ('Room light', 'Window daylight brightens, then settles back', 'Window, top left', 923, 962, 'Daybreak · sky/edge/foliage/leaves/haze emission 1→1.42→1'),
 # --- WORDS
 ('Word block', 'WORDS grows and flies in from the dictionary', 'Desk, front left', 76, 95, 'B001 | Words location + scale'),
 ('Bounce', 'WORDS bounce 1 (biggest)', 'Desk, front left', 95, 104, 'B001 | Words contact frames'),
 ('Bounce', 'WORDS bounce 2', 'Desk, front left', 104, 110, 'B001 | Words contact frames'),
 ('Bounce', 'WORDS bounce 3 (smallest), lands', 'Desk, front left', 110, 114, 'B001 | Words contact frames'),
 ('Color', 'WORDS dims to a darker green', 'Desk, front left', 710, 724, 'Glaze | seafoam color'),
 ('Color', 'WORDS brightens back to seafoam', 'Desk, front left', 829, 846, 'Glaze | seafoam color'),
 ('Emphasis', 'WORDS pulses (grows 10%, then back)', 'Desk, front left', 845, 858, 'B001 | Words scale 1→1.1→1'),
 ('Exit', 'WORDS shrinks away', 'Desk, front left', 1058, 1072, 'B001 | Words scale 1→0'),
 # --- NUMBERS
 ('Word block', 'NUMBERS grows and flies in from the screen', 'Terminal → desk, centre right', 97, 114, 'B001 | Numbers location + scale'),
 ('Bounce', 'NUMBERS bounce 1', 'Desk, centre right', 114, 123, 'B001 | Numbers contact frames'),
 ('Bounce', 'NUMBERS bounce 2', 'Desk, centre right', 123, 129, 'B001 | Numbers contact frames'),
 ('Bounce', 'NUMBERS bounce 3, lands', 'Desk, centre right', 129, 133, 'B001 | Numbers contact frames'),
 ('Exit', 'NUMBERS shrinks away', 'Desk, centre right', 221, 239, 'B001 | Numbers scale 1→0'),
 # --- Book
 ('Book', 'Dictionary page 1 turns', 'Dictionary, top left', 211, 232, 'B002 | turning leaf 1 (9 curl shape keys)'),
 ('Book', 'Dictionary page 2 turns', 'Dictionary, top left', 219, 241, 'B002 | turning leaf 2'),
 ('Book', 'Dictionary page 3 turns', 'Dictionary, top left', 228, 249, 'B002 | turning leaf 3'),
 # --- ENGLISH
 ('Word block', 'ENGLISH grows and flies off the dictionary', 'Book → desk, centre', 242, 264, 'B002 | English location + scale'),
 ('Bounce', 'ENGLISH bounce 1', 'Desk, centre', 264, 273, 'B002 | English contact frames'),
 ('Bounce', 'ENGLISH bounce 2', 'Desk, centre', 273, 279, 'B002 | English contact frames'),
 ('Bounce', 'ENGLISH bounce 3, lands', 'Desk, centre', 279, 283, 'B002 | English contact frames'),
 ('Exit', 'ENGLISH shrinks away', 'Desk, centre', 345, 358, 'B002 | English scale 1→0'),
 # --- Curl arrow + 1,2,3
 ('Arrow', 'Green curly arrow draws from WORDS', 'Desk, centre', 355, 375, '"From words to numbers" bevel end 0→1'),
 ('Arrow', 'Arrowhead pops on', 'Desk, centre', 371, 375, 'Direction | head scale'),
 ('Word block', '"1, 2, 3…" grows and flies in from the screen', 'Terminal → desk, centre right', 358, 375, 'B003 | First numbers location + scale'),
 ('Bounce', '"1, 2, 3…" bounce 1', 'Desk, centre right', 375, 384, 'B003 | First numbers contact frames'),
 ('Bounce', '"1, 2, 3…" bounce 2', 'Desk, centre right', 384, 390, 'B003 | First numbers contact frames'),
 ('Bounce', '"1, 2, 3…" bounce 3, lands', 'Desk, centre right', 390, 394, 'B003 | First numbers contact frames'),
 ('Arrow', 'Arrow erases from its tail', 'Desk, centre', 394, 403, '"From words to numbers" bevel start 0→1'),
 ('Arrow', 'Arrowhead shrinks away', 'Desk, centre', 401, 405, 'Direction | head scale'),
 ('Emphasis', 'A gold shine sweeps across "1, 2, 3…"', 'Desk, centre right', 866, 886, 'B007 | Numeral glint sweep'),
 ('Exit', '"1, 2, 3…" shrinks away', 'Desk, centre right', 1058, 1072, 'B003 | First numbers scale 1→0'),
 # --- Card + pencil
 ('Card / pencil', 'Paper card grows and drops onto the desk', 'Desk, front right', 497, 511, 'B004 | Prompt card location/rotation/scale'),
 ('Card / pencil', 'Pencil appears above the card', 'Card', 508, 513, 'B004 | Pencil scale 0→1'),
 ('Card / pencil', 'Pencil lowers onto the paper', 'Card', 510, 518, 'B004 | Pencil location/rotation'),
 ('Card / pencil', 'Pencil draws one wavy line', 'Card', 518, 597, 'B004 | A single idea bevel end + pencil path'),
 ('Card / pencil', 'Pencil lifts and moves aside', 'Card → lower right', 597, 620, 'B004 | Pencil location/rotation'),
 ('Card / pencil', 'Orange ring pops in at the end of the line', 'Card', 611, 620, 'B005 | Junction scale 0→1'),
 ('Card / pencil', 'Top dashed line draws (6 dashes)', 'Card', 637, 648, 'B005 | Alternative 1.1–1.6'),
 ('Card / pencil', 'Bottom dashed line draws (6 dashes)', 'Card', 641, 652, 'B005 | Alternative 2.1–2.6'),
 ('Emphasis', 'Orange ring pulses (grows 9%, then back)', 'Card', 637, 656, 'B005 | Junction scale 1→1.09→1'),
 ('Color', 'Orange ring glows brighter, then fades back', 'Card', 637, 716, 'Junction | amber glow 0.38→1.11→0.68→0.38'),
 ('Exit', 'Card (with line and pencil) shrinks away', 'Desk, front right', 1046, 1060, 'B004 | Prompt card scale 1→0'),
 # --- Sign
 ('Word block', 'LANGUAGE MODELS sign grows and drops onto the back bench', 'Back bench, top centre', 932, 953, 'B007 | On the back bench location + scale'),
 ('Bounce', 'Sign bounce 1', 'Back bench', 953, 959, 'contact frames'),
 ('Bounce', 'Sign bounce 2, lands', 'Back bench', 959, 963, 'contact frames'),
 ('Exit', 'Sign shrinks away', 'Back bench', 1070, 1083, 'B007 | On the back bench scale 1→0'),
 # --- Book close, tray, camera
 ('Book', 'Dictionary cover swings up and closes', 'Dictionary, left', 1084, 1115, 'B008 | closing hinge rotation'),
 ('Book', 'Spine unfolds to full height as it closes', 'Dictionary, left', 1083, 1115, 'Binding | spine scale'),
 ('Book', 'Pages press flat inside the closing book', 'Dictionary, left', 1097, 1115, '"Pressed together" shape keys (4)'),
 ('Tray', 'Empty tray drops in from above and lands (shadow first)', 'Desk, centre', 1133, 1191, 'B008 | Tray • drop location + tilt (visible from ~F1142)'),
 ('Camera', 'Camera pushes in and tilts down toward the tray (continues into Unit 2)', 'Whole frame', 1234, 1290, 'Camera | Wide → Tray location + rotation'),
]

def ts(f):
    s = (f - 1) / 30
    return '%d:%05.2f' % (int(s // 60), s % 60)

def spoken(a, b):
    """Words whose start falls in [a,b], plus the word already being spoken at a."""
    out = [(f, w) for f, w, c in words if a <= f <= b]
    prev = [(f, w, c) for f, w, c in words if f < a]
    if prev:
        f, w, c = prev[-1]
        lo, hi = takes[c]
        if a <= hi and (not out or out[0][0] != f):
            out = [(f, w + ' (already speaking)')] + out
    return out

rows = []
E.sort(key=lambda e: (e[3], e[4]))
for i, (cat, what, where, a, b, src) in enumerate(E, 1):
    sp = spoken(a, b)
    rows.append({
        'ID': 'U1-%02d' % i, 'Category': cat, 'What happens': what, 'Where': where,
        'Start frame': a, 'End frame': b, 'Start time': ts(a), 'End time': ts(b),
        'Duration (s)': '%.2f' % ((b - a) / 30),
        'Words spoken': ' '.join(w for _, w in sp) if sp else '(no speech; music only)',
        'Word timings': '; '.join('%s F%d %s' % (w.replace(' (already speaking)', ''), f, ts(f)) for f, w in sp),
        'Source': src,
    })
json.dump(rows, open(HERE / 'inventory.json', 'w'), indent=1, ensure_ascii=False)
with open(HERE / 'inventory.csv', 'w', newline='', encoding='utf-8') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
    wr.writeheader(); wr.writerows(rows)
print(len(rows))
from collections import Counter
print(Counter(r['Category'] for r in rows))
