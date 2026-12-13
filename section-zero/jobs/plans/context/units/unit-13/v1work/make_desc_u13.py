"""Unit 13 v1 description: every locked line (TRANSCRIPT_LOCKED.md), estimated unit clock at 5.1 syl/s (no audio yet,
TX-U13-LOCK row 12560) + the two deliberate holds from STANDARDS.md §2 (blank-think ~2 s after B103, ~1 s after B103.1;
B103.5 zoom floor 2.0 s), panels -> beats, balloons (exact transcript, <=2 per panel, <=30 words), what moves meanwhile."""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__)); TL = os.path.join(H, '..', 'TRANSCRIPT_LOCKED.md')
rows = []
for i, l in enumerate(open(TL).read().split('\n'), 1):
    p = [x.strip() for x in l.split('|')]
    if len(p) > 3 and re.fullmatch(r'B\d+(\.\d+)?', p[1]): rows.append(dict(beat=p[1], text=p[2], vis=p[3], line=i))
def syl(w):
    w = w.lower().strip(".,:;!?\"'…"); w = re.sub(r"'s$", '', w)
    if not w: return 0
    w2 = re.sub(r'e$', '', w) if len(w) > 3 else w
    return max(1, len(re.findall(r'[aeiouy]+', w2)))
HOLD = {'B103': 2.0, 'B103.1': 1.0}; FLOOR = {'B103.5': 2.0}
t = 0.0; beats = {}
for r in rows:
    s = sum(syl(w) for w in r['text'].split())
    dur = max(s / 5.1 + 0.35, FLOOR.get(r['beat'], 0)) + HOLD.get(r['beat'], 0)
    beats[r['beat']] = dict(t0=round(t, 2), t1=round(t + dur, 2), syl=s, text=r['text'], vis=r['vis'], line=r['line']); t += dur
B = lambda b: beats[b]
PAN = [
 (1, 'B103', ["Take the river again.", "The river rose over its bank, and flooded the…"], 'The river sentence from Unit 12 returns, each word with its own short 3D arrow beneath it; a faint teal thread still links bank back to river. The sentence stops on a glowing gold blank. Then ~2 s of silence: nothing new appears, the viewer thinks of a word.'),
 (2, 'B103.1', ["What word came to your mind?"], 'The words dim; only the blank pulses, once, on the question. About 1 s of think gap follows. No candidate words are shown (showing them would answer for the viewer).'),
 (3, 'B103.2', ["The model faces the same blank.", "After all that borrowing, the last word's direction points ahead, toward what should come next."], 'Gold threads run from the last word back to every earlier word, thick from river, flooded and bank, thin from the and its. The last word\'s direction then extends as one long gold arrow, past the blank and on out of the row.'),
 (4, 'B103.3', ["To see where it lands, let's go back to the surface."], 'One continuous camera rise: the sentence shrinks to a small dim row in front, its gold arrow pointing away toward the concept sphere from Unit 8, a ball shown only by thousands of small glowing points on its surface. No labels during the move.'),
 (5, 'B103.4', ["Like every arrow, the guess shows up as a single point, where it reaches the surface."], 'The frame settles on the sphere; as the narration reaches "single point", one gold point brightens on the surface where the guess lands. It is the only bright element.'),
 (6, 'B103.5', ["Look closer."], 'Slow zoom starts on "Look": the camera glides down to the surface, the curved horizon of points sweeping across the frame, the gold point near the middle. A settled zoomed frame holds before the next line. No words yet.'),
 (7, 'B103.6', ["The area around the point keeps shrinking, but it never narrows to just one word.", "Fields, town, village: a few always sit nearby."], 'A gold ring around the point tightens (its earlier, wider position fading as a faint ghost ring); everything else clears out of it, but several words stay inside. Fields, town and village light as they are named, about 0.5 s apart; two unnamed words stay dimmer.'),
 (8, 'B103.7', ["The closer a word is, the more likely it is to be picked.", "Usually it's the nearest. Sometimes, the one just beside it. This time, town."], 'Each candidate glows by closeness: fields (nearest) brightest, then town, village and the unnamed two dimmer, each linked to the point by a thread as thick as its chance. No numbers. After the glow settles, the pick: a gold arc lands on town, a ring closes around it. Village stays readable.'),
 (9, 'B103.8', ["Why town, and not village?", "Bank still carries everything the model has read about it."], 'Fields and the unnamed words clear; town and village remain. In front, the word bank with its lilac arrow, surrounded by faint ghost pages (wireframe outlines, unreadable lines of text): what the model read about bank.'),
 (10, 'B103.8', ["If bank shows up more often in pages about towns than about villages,", "that leaning comes along."], 'The pages sort: a taller stack leans toward town, only two toward village (the imbalance is the point; no counts or labels). Then, as its own event, a thin gold pull leans from bank toward town.'),
 (11, 'B103.9', ["It's a bias, baked in from the text it learned from."], 'Hold on the pull, now brighter; the pages fade to texture and village dims. Nothing new appears; the word bias stays in the narration, never lettered on screen.'),
 (12, 'B104', ["Pick one, and the sentence grows by a word.", "Then every word looks back again, borrows again, and the next guess points somewhere new."], 'Town joins the sentence (gold arrow). Labels from the bias beat clear; new threads redraw from town back to every earlier word; a new gold point lights on the sphere behind, linked to the sentence by a faint gold line.'),
 (13, 'B104.1', ["Word by word, that's how a model writes.", "Every answer you've read from a chatbot was built this way."], 'The loop runs three times, each cycle readable (word joins, threads redraw, new point): the sentence writes itself on, "town before dawn", and a trail of points on the sphere grows, the newest brightest. A short hold on the writing sentence before the chatbot line.'),
 (14, 'B104.2', ["During training, the real next word is known.", "When a guess lands off, every knob gets nudged toward the right answer, and so do the directions."], 'Back at the surface: the gold guess point, and a little way off the real next word (fields), ringed in white. One amber flick pulls the guess toward the real word (the knobs); then, separately, the small sentence\'s threads re-thicken (the directions).'),
 (15, 'B104.3', ["Do that across more text than anyone could read in many lifetimes, and the guesses land closer and closer."], 'Streams of unreadable text chains pour across the top; on the sphere below, many gold guesses sit beside their white real words, the gaps shrinking from pair to pair.'),
 (16, 'B104.4', ["Guessing the next word sounds like a small job.", "But to do it well, a model has to learn how we use every word, and what we write about."], 'One continuous pull-back: the sentence as built so far ("…flooded the town before dawn", each word with its own small arrow) shrinks to a small bright row in the middle of a sea of text chains in every depth. No labels.'),
 (17, 'B104.5', ["Five thousand years of writing.", "Twelve thousand dimensions leave room for all of it."], 'The whole sphere, dense with points: room for all of it. Twelve thousand is spoken only (Unit 8 lettered it; this is a recall).'),
 (18, 'B104.6', ["So guessing, again and again, set every knob.", "Everything the model knows, it learned from what people wrote."], 'The two bank sentences from Unit 12, one above the other; each bank arrow turns cleanly into its own family, the river bank into the water family, then (0.5 s later) the cash bank into the money family. Boundary out to Unit 14, no end card.'),
]
P = []; cnt = {}
for n, b, bal, mv in PAN:
    bb = B(b); k = sum(1 for x in PAN if x[1] == b); i = cnt.get(b, 0); cnt[b] = i + 1
    t0 = bb['t0'] + (bb['t1'] - bb['t0']) * i / k; t1 = bb['t0'] + (bb['t1'] - bb['t0']) * (i + 1) / k
    assert len(bal) <= 2 and sum(len(x.split()) for x in bal) <= 30, (n, bal)
    P.append(dict(panel=n, beat=b, img='p%02d.jpg' % n, visual='new', balloons=bal, balloon_text=bal, t0=round(t0, 2), t1=round(t1, 2),
                  frame_t=round((t0 + t1) / 2, 2), moves=mv, src='units/unit-13/TRANSCRIPT_LOCKED.md:%d' % bb['line']))
for b, bb in beats.items():
    j = ' '.join(x for p in P if p['beat'] == b for x in p['balloons'])
    assert j == bb['text'], (b, j, bb['text'])
json.dump(dict(version='v1', beats=beats, panels=P, total_s=round(t, 1)), open(os.path.join(H, '..', 'desc_v1.json'), 'w'), indent=1, ensure_ascii=False)
print('total est', round(t, 1), 's', len(P), 'panels', len(beats), 'beats')
