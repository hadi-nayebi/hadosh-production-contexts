"""Unit 12 v1 description: every locked line (TRANSCRIPT_LOCKED.md), estimated unit clock = STANDARDS.md min beat
(speech syl / 5.1 / 0.75 density cap) + 1.5 s boundary hold after B102.3 (no audio yet, TX-U12-LOCK row 12810);
panels -> beats, balloons (exact transcript, <=2 per panel, <=30 words), what moves meanwhile (all NEW VISUAL)."""
import json, re, os, sys
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(H, '..'); TL = os.path.join(U, 'TRANSCRIPT_LOCKED.md'); UNIT = 'unit-12'
def rows():
    out = []
    for i, l in enumerate(open(TL).read().split('\n'), 1):
        p = [x.strip() for x in l.split('|')]
        if len(p) > 3 and re.fullmatch(r'B\d+(\.\d+)?', p[1]): out.append(dict(beat=p[1], text=p[2], vis=p[3], line=i))
    return out
def syl(w):
    w = w.lower().strip(".,:;!?\"'…“”"); w = re.sub(r"'s$", '', w)
    if not w: return 0
    w2 = re.sub(r'e$', '', w) if len(w) > 3 else w
    return max(1, len(re.findall(r'[aeiouy]+', w2)))
def clock(rs, hold):
    t = 0.0; beats = {}
    for r in rs:
        s = sum(syl(w) for w in r['text'].split()); dur = s / 5.1 / 0.75 + hold.get(r['beat'], 0)
        beats[r['beat']] = dict(t0=round(t, 2), t1=round(t + dur, 2), syl=s, text=r['text'], vis=r['vis'], line=r['line']); t += dur
    return beats, t
def build(PAN, hold, unit, out):
    beats, t = clock(rows(), hold); P = []; cnt = {}
    for n, b, bal, mv in PAN:
        bb = beats[b]; k = sum(1 for x in PAN if x[1] == b); i = cnt.get(b, 0); cnt[b] = i + 1
        t0 = bb['t0'] + (bb['t1'] - bb['t0']) * i / k; t1 = bb['t0'] + (bb['t1'] - bb['t0']) * (i + 1) / k
        assert len(bal) <= 2 and sum(len(x.split()) for x in bal) <= 30, (n, bal)
        P.append(dict(panel=n, beat=b, img='p%02d.jpg' % n, visual='new', balloons=bal, balloon_text=bal, t0=round(t0, 2), t1=round(t1, 2),
                      frame_t=round((t0 + t1) / 2, 2), moves='NEW VISUAL (not yet in film): ' + mv, src='units/%s/TRANSCRIPT_LOCKED.md:%d' % (unit, bb['line'])))
    for b, bb in beats.items():
        j = ' '.join(x for p in P if p['beat'] == b for x in p['balloons'])
        assert j == bb['text'], (b, j, bb['text'])
    json.dump(dict(version='v1', beats=beats, panels=P, total_s=round(t, 1)), open(out, 'w'), indent=1, ensure_ascii=False)
    print('total est', round(t, 1), 's', len(P), 'panels', len(beats), 'beats')
if __name__ == '__main__':
    PAN = [
 (1, 'B099', ["Language is tricky.", "Some words are spelled the same, but mean different things. Take bank."], 'Token space sits dim on the left as a 3D star of arrows. On the right the word bank appears with its lilac arrow, sitting between two faint families: the river family above (teal), the money family below (amber).'),
 (2, 'B099.1', ["The river rose over its bank.", "She paid the cash into the bank."], 'The two sentences build one above the other, word by word, each word with its own short 3D arrow beneath it.'),
 (3, 'B099.2', ["On its own, bank brings the same direction to both.", "Add it the way we have so far, and the two sentences can't tell their banks apart."], 'Each sentence adds its arrows tip to tail on the right, as in Unit 4, ending in a gold total. The two lilac bank pieces are identical. The river total wobbles between two faint ghost positions: nothing in plain adding can tell the banks apart.'),
 (4, 'B099.3', ["We never mix these up, because we read every word in its context."], 'Hold: the river sentence glows as a whole; the cash sentence dims. Key-idea hold inside the beat.'),
 (5, 'B100', ["So the words before bank have to change what it means.", "And the only thing they have is their direction."], 'The arrows of the words before bank brighten in both sentences; both banks stay dim. Nothing connects yet.'),
 (6, 'B100.1', ["Bank borrows some of theirs.", "River pulls it toward water. Cash pulls it toward money."], 'Threads run back from each bank to every earlier word. As "river" is named, the river bank turns teal toward a small water family; as "cash" is named, the cash bank turns amber toward a money family.'),
 (7, 'B100.2', ["It's still adding, but not one simple sum anymore.", "Every word takes a little from every word before it, and its direction keeps turning."], 'The river sentence, large: threads from every word to every earlier word appear together; the whole sentence re-points at once (each arrow turned from its first direction).'),
 (8, 'B100.3', ["Not every word lends the same amount.", "River lends a lot. \"The\" lends almost nothing."], 'Threads from bank only: the one from river is thick, the one from "The" hair-thin, the others in between. Thickness is never labelled, no numbers.'),
 (9, 'B100.4', ["And they don't look back just once.", "Again and again, each word looks back, and its meaning gets deeper."], 'Three copies of the sentence stack back in depth, threads redrawn on each pass; bank turns a little further toward the water family each time and settles there in the front copy.'),
 (10, 'B101', ["This looking back is called attention.", "Google's 2017 paper put it right in the title: Attention Is All You Need."], 'ATTENTION is lettered once. A wireframe paper card shows the title Attention Is All You Need; a small link card, 3.2 Quadrillion Tokens, sits beside it, joined by a thin line (callback on screen, not spoken).'),
 (11, 'B101.1', ["Remember the context window, everything the model is reading right now?", "That's how far a word can look back."], 'Pull back: the river sentence now sits inside the context window from Unit 11 (a wireframe box of tubes) among many lines of word chains.'),
 (12, 'B101.1', ["Every word in your prompt borrows from every word before it."], 'Threads reach back from the newest word across every line in the window.'),
 (13, 'B101.2', ["But how much should each word lend, and to which?", "That's a whole new set of knobs to set."], 'Back on the river sentence: every thread is drawn twice, at uncertain thicknesses and brightness, flickering between them: nothing is set yet.'),
 (14, 'B102', ["Translations helped set the first ones.", "But there are only so many translations, and there are a lot of knobs. We need far more equations."], 'A glimpse of the language space from Unit 9: language directions in coloured families from one origin, in depth. The river sentence waits small in the corner; then back to it.'),
 (15, 'B102.1', ["Luckily, there's one kind we have plenty of, and it's simple.", "Hide the next word, and guess it."], 'The sentence The river rose over its bank, and flooded the… ends in a glowing gold blank.'),
 (16, 'B102.2', ["Every page ever written already holds the answers.", "Each word is the answer for the words before it."], 'Lines of text chains stream past; in each line the next word lights gold as its own answer.'),
 (17, 'B102.3', ["And to guess the next word well, a model has to know how every word before it shapes the meaning."], 'The blank pulses and waits; threads from every word lean in toward it as arrows, thickest from river, flooded and bank. ~1.5 s boundary hold → Unit 13 B103 ("Take the river again").'),
    ]
    build(PAN, {'B102.3': 1.5}, UNIT, os.path.join(U, 'desc_v1.json'))
