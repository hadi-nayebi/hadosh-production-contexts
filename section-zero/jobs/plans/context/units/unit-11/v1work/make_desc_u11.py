"""Unit 11 v1 description: every locked line (TRANSCRIPT_LOCKED.md), estimated unit clock at 5.1 syl/s (no audio yet,
TX-U11-LOCK row 11822), panels -> beats, balloons (exact transcript, <=2 per panel), tags, what moves meanwhile."""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__)); TL = os.path.join(H, '..', 'TRANSCRIPT_LOCKED.md')
rows = []
for i, l in enumerate(open(TL).read().split('\n'), 1):
    p = [x.strip() for x in l.split('|')]
    if len(p) > 3 and re.fullmatch(r'B\d+(\.\d+)?', p[1]): rows.append(dict(beat=p[1], text=p[2], vis=p[3], line=i))
def syl(w):
    w = w.lower().strip(".,:;!?\"'"); 
    if not w: return 0
    if w == 'ai': return 2
    w2 = re.sub(r'e$', '', w) if len(w) > 3 else w
    return max(1, len(re.findall(r'[aeiouy]+', w2)))
t = 0.0; beats = {}
for r in rows:
    s = 0 if r['text'].startswith('(silent') else sum(syl(w) for w in r['text'].split())
    dur = 4.0 if s == 0 else s / 5.1 + 0.35
    beats[r['beat']] = dict(t0=round(t, 2), t1=round(t + dur, 2), syl=s, text=r['text'], vis=r['vis'], line=r['line']); t += dur
B = lambda b: beats[b]
PAN = [
 (1, 'B095', [], 'Silent zoom out from ness to the whole token-space tree (global origin, phantom origins of every family, bending leaves); the map slides left and the right of frame opens, empty and dark.'),
 (2, 'B095.1', ["Boat and ness added up to boatness: two pieces, one new direction.", "Whole words add up the same way."], 'Right: boat arrow (amber) and ness arrow (teal) placed head to tail; the gold boatness arrow closes the triangle from the shared start. Map: inventions family and the boat leaf glow.'),
 (3, 'B095.1', ["Take a phrase. A vessel made to travel on water."], 'Right: the phrase appears word by word, each word with its own short coloured 3D arrow beneath it, laid head to tail.'),
 (4, 'B095.2', ["Each word has its own direction. Added together, they point toward boat."], 'Right: the gold total arrow draws from the first tail to the last head; a dotted gold line carries its direction across to the boat leaf on the map, which lights with the inventions family.'),
 (5, 'B095.3', ["That's how a dictionary works. Every word is explained with other words."], 'Right: three definitions stack (short arrow chains), each summing to its own gold total; map: boat, house, lantern leaves lit in inventions.'),
 (6, 'B095.4', ["And every definition is one more equation: these directions, added up, should land on that word."], 'Right: the phrase chain again; its total brightens and the dotted line lands exactly on the boat leaf (the equation); two more definition chains, above and below, send their dotted lines to the lantern and shore leaves: one equation per definition.'),
 (7, 'B095.5', ["Millions of them, from every dictionary and every page ever written.", "Training solves them all at once."], 'Right: many tiny arrow chains with gold totals flicker at different depths; the map settles, every family a little brighter.'),
 (8, 'B096', ["Now change one word. A vessel made to store water."], 'Right: "travel on" leaves, "store" arrives with a brighter orange arrow; the old total stays as a faint ghost while the new total swings away.'),
 (9, 'B096.1', ["Same vessel, same water. Now we're describing a container."], 'Right: new total; dotted line lands on the container leaf in inventions, which lights; boat leaf back to dim.'),
 (10, 'B097', ["Sentences add up the same way.", "The boat crossed the lake before dawn, to bring the keeper home."], 'Right: a longer word chain for the sentence with its total; map: boat (inventions), lake (places), keeper (people), dawn (time) light up across four families.'),
 (11, 'B097.1', ["A lantern waited on the far shore."], 'Right: the first sentence total dims; the second sentence chain joins below with its own total; map: lantern and shore light.'),
 (12, 'B097.2', ["Sentence by sentence, the direction carries more of the story."], 'Right: sentence totals now laid head to tail as bigger arrows, one long gold total; map: story (ideas), keeper, lantern lit.'),
 (13, 'B097.3', ["Paragraphs, chapters, a whole book: each one a direction, built from its pieces."], 'Camera pulls further back; right: sentence arrows (blue) → paragraph totals (green) → chapter totals (amber) → one thick gold book arrow.'),
 (14, 'B098', ["A prompt is a direction too.", "When you give one to an AI assistant, it lands in the model's context window, everything the model is reading right now."], 'Right: a wireframe box of glowing tubes (the context window) holds many small word chains; a teal prompt chain sits inside it.'),
 (15, 'B098.1', ["Add one more piece, and the whole window points somewhere new.", "That's how a prompt changes what the model does."], 'Right: one teal piece enters the window; the window total tilts away from its faint ghost; map: story leaf lights.'),
 (16, 'B098.2', ["Later in this series, we'll see how far that steering can go."], 'Right: the window total alone, its dotted line reaching far across to the map (ideas/story); map dims to the background.'),
 (17, 'B098.3', ["But adding has a catch. The same word doesn't always point the same way."], 'Right: one word arrow (lilac) with two possible continuations, one bright gold, one faint; hold → Unit 12 (attention).'),
]
P = []
cnt = {}
for n, b, bal, mv in PAN:
    bb = B(b); k = sum(1 for x in PAN if x[1] == b); i = cnt.get(b, 0); cnt[b] = i + 1
    t0 = bb['t0'] + (bb['t1'] - bb['t0']) * i / k; t1 = bb['t0'] + (bb['t1'] - bb['t0']) * (i + 1) / k
    P.append(dict(panel=n, beat=b, img='p%02d.jpg' % n, visual='new', balloons=bal, balloon_text=bal, t0=round(t0, 2), t1=round(t1, 2),
                  frame_t=round((t0 + t1) / 2, 2), moves=mv, src='units/unit-11/TRANSCRIPT_LOCKED.md:%d' % bb['line']))
# exactness: balloons of a beat joined == locked text
for b, bb in beats.items():
    if bb['syl'] == 0: continue
    j = ' '.join(x for p in P if p['beat'] == b for x in p['balloons'])
    assert j == bb['text'], (b, j, bb['text'])
import sys; sys.path.insert(0, os.path.join(H, '..'))
import keepouts_v1 as KO
_pv = json.load(open(os.path.join(H, '..', 'panels_v1.json')))['panels']
KO.apply(P, _pv)
_d = dict(version='v1', beats=beats, panels=P, total_s=round(t, 1),
          keepout_method='content boxes balloons must not cover, measured by keepouts_v1.py; 0 overlaps with balloon_boxes')
json.dump(_d, open(os.path.join(H, '..', 'desc_v1.json'), 'w'), indent=1, ensure_ascii=False)
print('total est', round(t, 1), 's', len(P), 'panels')
