"""UNIT12-LOCK row 12800 + UNIT14-LOCK row 12830 (Ravi subagent, 2026-12-13 ~07:05 EST).
Hadi 2026-12-13 06:58 EST locked Unit 12 (v6) and Unit 14 (v4); all 14 unit transcripts now locked.
Reconciles Unit 12 B101.0a (letter = version per BEAT_IDS.md) to a point id: B101.0a->B101.1, B101.1->B101.2.
Unit 14 ids already point ids (B106, B106.1-.5, B107, B107.1-.4). Narration never touched (asserted).
Idempotent: re-running changes nothing once done."""
import json, re, os, datetime
from zoneinfo import ZoneInfo
H12 = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H12); C = os.path.dirname(U)
H14 = os.path.join(U, 'unit-14'); H13 = os.path.join(U, 'unit-13')
NOW = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
QUOTE = ("twelve and fourteens are good so let's lock all of our transcripts now at this stage we may have other "
         "adjustments later … for the ones that we don't have visuals their transcripts are prone to be adjusted to fit with the visual")
ROWS12 = {"lock": 12800, "tx": 12810, "pdf": 12820}
ROWS14 = {"lock": 12830, "tx": 12840, "pdf": 12850}
RX = r'^\| (B\d\d\d[^ |]*) \| (.*?) \| (.*?) \|$'

# ---------- Unit 12 transcript renumber ----------
MAP12 = [('B099', 'B099'), ('B099.1', 'B099.1'), ('B099.2', 'B099.2'), ('B099.3', 'B099.3'), ('B100', 'B100'),
         ('B100.1', 'B100.1'), ('B100.2', 'B100.2'), ('B100.3', 'B100.3'), ('B100.4', 'B100.4'), ('B101', 'B101'),
         ('B101.0a', 'B101.1'), ('B101.1', 'B101.2'), ('B102', 'B102'), ('B102.1', 'B102.1'), ('B102.2', 'B102.2'),
         ('B102.3', 'B102.3')]
M12 = dict(MAP12)
LP = os.path.join(H12, 'TRANSCRIPT_LOCKED.md'); txt = open(LP).read()
rows = re.findall(RX, txt, re.M)
ids = [r[0] for r in rows]
assert ids in ([a for a, _ in MAP12], [b for _, b in MAP12]), ids
narr12 = [r[1] for r in rows]
if ids == [a for a, _ in MAP12]:
    out = []
    for line in txt.split('\n'):
        m = re.match(r'^\| (B\d\d\d[^ |]*) \| ', line)
        out.append('| %s | ' % M12[m.group(1)] + line[m.end():] if m else line)
    t2 = '\n'.join(out)
    note = ('\n## BEAT IDS RECONCILED at lock (UNIT12-LOCK row 12800, %s EST)\nNarration unchanged (asserted by units/unit-12/lock_u12_u14.py). '
            'v6 draft letter B101.0a broke BEAT_IDS.md (letters = versions), so the insert after original B101 is a point number: '
            'B101.0a→B101.1, B101.1→B101.2 (same class as the Unit 13 lock, row 12550). Draft files v1–v6 keep their old ids (history only). '
            'Closes row 12780 CTX-B101-RENUMBER.\n' % NOW)
    k = t2.index('\n', t2.index('Units without visuals may be adjusted')) + 1
    t2 = t2[:k] + note + t2[k:]
    r2 = re.findall(RX, t2, re.M)
    assert [r[1] for r in r2] == narr12 and [r[0] for r in r2] == [b for _, b in MAP12]
    open(LP, 'w').write(t2); txt = t2

def lines(path):
    d = {}
    for i, l in enumerate(open(path).read().split('\n'), 1):
        m = re.match(RX, l)
        if m: d[m.group(1)] = (i, m.group(2), m.group(3))
    return d
L12 = lines(LP); B12 = [b for _, b in MAP12]
L14P = os.path.join(H14, 'TRANSCRIPT_LOCKED.md'); L14 = lines(L14P)
B14 = ['B106', 'B106.1', 'B106.2', 'B106.3', 'B106.4', 'B106.5', 'B107', 'B107.1', 'B107.2', 'B107.3', 'B107.4']
assert list(L14) == B14, list(L14)

# ---------- Unit 12 beat-file renames (B101.1 -> B101.2 first, then B101.0a -> B101.1) ----------
def rename(old, new):
    po, pn = os.path.join(C, old + '.md'), os.path.join(C, new + '.md')
    s = open(po).read()
    s = re.sub(r'^beat: %s$' % re.escape(old), 'beat: ' + new, s, count=1, flags=re.M)
    s = s.replace('# %s — working memory' % old, '# %s — working memory' % new, 1)
    s = s.rstrip('\n') + '\n\n## ID RENUMBERED\n\n- was %s in units/unit-12/TRANSCRIPT_v6.md; renumbered %s at lock per plans/context/BEAT_IDS.md (letters = versions) — UNIT12-LOCK row 12800 %s\n' % (old, new, NOW)
    open(pn, 'w').write(s); os.remove(po)
if os.path.exists(os.path.join(C, 'B101.0a.md')):
    b11 = open(os.path.join(C, 'B101.1.md')).read()
    assert 'how much should each word lend' in b11  # B101.1 still holds the v6 B101.1 line
    rename('B101.1', 'B101.2'); rename('B101.0a', 'B101.1')

# ---------- anchors ----------
def anchor(unit, b, L, path_rel, row, tx, fresh_coll):
    p = os.path.join(C, b + '.md'); ln, nar, vis = L[b]
    tag = 'UNIT%s-LOCK' % unit[-2:]
    a = ('- **%s** · LOCKED by Hadi 2026-12-13 06:58 EST · "%s" — picture: %s — src: %s:%d' % (unit, nar, vis, path_rel, ln))
    gaps = ('## GAPS\n\n'
            '- **gap-voice**: OPEN — NEEDS-SOURCE: Ravi TTS take of the locked wording on staging (row %d %s; clone only once Hadi approves final audio) — src: %s:%d\n'
            '- **gap-staging-window**: OPEN — NEEDS-SOURCE: staging window/timing on muse/sz-next once take and neighbours land; no clock yet — src: %s:%d\n'
            '- **gap-picture**: OPEN — NEEDS-SOURCE: built picture matching the transcript visual cell (Hadi 2026-12-13 03:47 real-3D rules), checked frame by frame; no frames yet — src: %s:%d\n'
            % (tx, 'TX-U%s-LOCK' % unit[-2:], path_rel, ln, path_rel, ln, path_rel, ln))
    if os.path.exists(p):
        s = open(p).read()
        if 'LOCKED by Hadi 2026-12-13 06:58' in s: return 'skip'
        add = ('\n\n## UNIT (anchor) — LOCKED\n\nUnits are the anchor (Hadi 2026-12-12 23:02/23:08; plans/context/UNITS.md). The locked line below is the default wording; any older narration in this file is superseded (history only; changes go in as A/B versions or in the visual pass, Hadi 06:58). — %s row %d %s\n\n%s\n' % (tag, row, NOW, a))
        if '- **gap-voice**' not in s:
            add += '\n' + gaps.replace('## GAPS', '## GAPS (locked wording)')
        if re.search(r'^plan_ready: yes$', s, re.M):
            s = re.sub(r'^plan_ready: yes$', 'plan_ready: no', s, count=1, flags=re.M)
        open(p, 'w').write(s.rstrip('\n') + add); return 'anchored'
    s = ('---\nbeat: %s\ncollection: %s\nplan_ready: no\npasses_done: 0\ngaps_open: 3\nsources_read: 1\nupdated: "%s"\n---\n'
         '# %s — working memory (OBSERVE only; never the scene JSON)\n\n'
         'New beat from %s (point id per plans/context/BEAT_IDS.md). Not in the live video or staging yet. Created by %s row %d.\n\n'
         '## UNIT (anchor)\n\nUnits are the anchor (Hadi 2026-12-12 23:02/23:08; plans/context/UNITS.md, plans/context/BEAT_IDS.md). The locked line below is the default wording; changes go in as A/B versions or in the visual pass (Hadi 06:58). — %s row %d %s\n\n%s\n\n%s'
         % (b, fresh_coll, NOW, b, path_rel, tag, row, tag, row, NOW, a, gaps))
    open(p, 'w').write(s); return 'created'
res = {}
for b in B12: res[b] = anchor('unit-12', b, L12, 'units/unit-12/TRANSCRIPT_LOCKED.md', 12800, 12810, 'b101-105')
for b in B14: res[b] = anchor('unit-14', b, L14, 'units/unit-14/TRANSCRIPT_LOCKED.md', 12830, 12840, 'b106-110')

# ---------- STANDARDS.md id updates (Unit 12) ----------
SP = os.path.join(H12, 'STANDARDS.md'); st = open(SP).read()
if 'B101.0a' in st and 'UNIT12-LOCK' not in st:
    st = re.sub(r'B101\.1(?!\d)', 'B101.2', st)
    st = st.replace('B101.0a', 'B101.1')
    st = '> UNIT12-LOCK row 12800 (%s EST): ids renumbered at lock — v6 B101.0a → B101.1, v6 B101.1 → B101.2 (BEAT_IDS.md). Numbers unchanged.\n\n' % NOW + st
    open(SP, 'w').write(st)

# ---------- unit JSONs ----------
def wjson(path, new):
    old = json.load(open(path))
    if str(old.get('transcript_status', '')).startswith('LOCKED'): return False
    new['prev_retired_tombstone'] = old
    json.dump(new, open(path, 'w'), indent=1, ensure_ascii=False); return True
VIS = ("80% GATE = ACTUAL VISUALS: nothing in this unit is in the film yet → every panel NEW VISUAL (not yet in film); any panel without a confirmed visual caps at 79. "
       "Hadi 2026-12-13 03:47 rules: real lit 3D tubes/cones, no 2D fans, no flat planes/shaded areas, film style of Unit 5 P10–P12; ≤79 until Hadi reviews clear visuals.")
ADJ = "Hadi 06:58: units without visuals may still have their transcript adjusted to fit the visual in the visual pass."
wjson(os.path.join(H12, 'unit-12.json'), {
 "unit_id": "unit-12", "title": "Attention: same word, different meaning (bank); context, borrowing, knobs, next-word equations",
 "beats": B12, "beat_count": len(B12),
 "boundary": "Opens after Unit 11 hinge B098.3 'But adding has a catch. The same word doesn't always point the same way.' with B099 'Language is tricky…'; ends B102.3 'And to guess the next word well, a model has to know how every word before it shapes the meaning.' → Unit 13 (prediction, locked).",
 "compartment": "JSON object compartment: one unit = variable beat count",
 "cut_range_s": "CLK by narration (no cut picture: ChatGPT's cut has no matching stretch; est. per STANDARDS.md)",
 "talking_point": "language is tricky: bank = same spelling, two meanings; on its own bank can't decide and plain adding can't tell the two banks apart; we read words in context; earlier words only have their direction, so bank borrows from them; still adding, not one simple sum; unequal amounts, looking back again and again; attention + 2017 paper; context window = how far a word looks back; knobs; translations helped but are limited; hide the next word and guess it — every page holds the answers",
 "arc": "ARC-16..19", "sources": "units/unit-12/TRANSCRIPT_LOCKED.md (v6); TRANSCRIPT_v4–v6; STANDARDS.md; hadi-chat 2026-12-13 05:55 lens, 06:03 score 90, 06:44 context window, 06:58 lock",
 "hold_beats": [], "low_hadi_words": False,
 "defined_by": "Hadi 2026-12-13 05:55 lens (attention + knobs + next-word equation; prediction itself in Unit 13); boundary = locked transcript",
 "maturity": "Transcript LOCKED 2026-12-13 06:58 EST. Visual PDF v1 next (all NEW VISUAL; Hadi 03:47 real-3D rules). " + ADJ,
 "plan_ready": False, "json_writes": 0,
 "transcript_status": "LOCKED by Hadi 2026-12-13 06:58 EST ('%s'); default frozen, changes ALT only or in PDF/visual build cycles" % QUOTE,
 "transcript_file": "units/unit-12/TRANSCRIPT_LOCKED.md",
 "beat_id_map": {"B101.0a": "B101.1", "B101.1": "B101.2"},
 "visual_gate": VIS + " Previous-video link card '3.2 Quadrillion Tokens' + 2017 paper title card at B101 (on screen, not spoken).",
 "recalls": {"unit-11 B098": "context window, everything the model is reading right now", "unit-11 B098.3": "The same word doesn't always point the same way.", "unit-09 B086.5": "2017 paper tested on translation"},
 "rows": ROWS12, "closes_rows": [12780]})
wjson(os.path.join(H14, 'unit-14.json'), {
 "unit_id": "unit-14", "title": "The answer + invitation: directions carry meaning; birth of transformers; Chapter One",
 "beats": B14, "beat_count": len(B14),
 "boundary": "Opens after Unit 13 B104.6 'So guessing, again and again, set every knob. Everything the model knows, it learned from what people wrote.' with B106 back at the workshop: 'We started with one question…'; ends B107.4 'And the picture you developed here comes with us.' (end card).",
 "compartment": "JSON object compartment: one unit = variable beat count",
 "cut_range_s": "CLK by narration (ChatGPT's B106/B107 were the old bank lines, superseded; est. per STANDARDS.md)",
 "talking_point": "answer the opening question (B001): one number names a word but can't hold meaning; a direction can, alike in more than one way; more numbers = more ways to differ; a model gives each word a direction and lets the words before it adjust it; birth of transformers, the language models behind today's chatbots; next episodes: paper → ChatGPT in less than ten years; Chapter One; subscribe/follow; the picture comes with us",
 "arc": "ARC-21/ARC-22", "sources": "units/unit-14/TRANSCRIPT_LOCKED.md (v4); TRANSCRIPT_v1–v4; STANDARDS.md; hadi-chat 2026-12-13 05:38, 06:40, 06:44, 06:58",
 "hold_beats": [], "low_hadi_words": False,
 "defined_by": "Hadi 2026-12-13 05:38 (ending answers the opening question + invitation, own unit); boundary = locked transcript",
 "maturity": "Transcript LOCKED 2026-12-13 06:58 EST. Visual PDF v1 next (all NEW VISUAL; returns to the Unit 1 workshop look). " + ADJ,
 "plan_ready": False, "json_writes": 0,
 "transcript_status": "LOCKED by Hadi 2026-12-13 06:58 EST ('%s'); default frozen, changes ALT only or in PDF/visual build cycles" % QUOTE,
 "transcript_file": "units/unit-14/TRANSCRIPT_LOCKED.md",
 "beat_id_map": {},
 "id_note": "B106/B107 are original ChatGPT ids (old bank lines 'Take the word bank…' / 'Meet me at the bank…', superseded by Units 12–14) reused as anchors; their beat files keep the old rows as history. B107-ALT-a/B107-ALT-b are pre-lock versions of the OLD B107 wording — stale, not versions of the locked line.",
 "visual_gate": VIS + " Unit 14 returns to the workshop: Unit 1 look (wide workshop table, book + CRT, WORDS/NUMBERS props), tray small and glowing; Chapter One title card + subscribe/follow card + end card.",
 "recalls": {"unit-01 B001": "how a language model turns words into numbers without losing their meaning", "unit-02": "one number for every word", "unit-03 B027/B030": "alike in more than one way", "unit-13 B104.5": "twelve thousand dimensions leave room"},
 "rows": ROWS14})
# Unit 13 json boundary note (Unit 12 now locked)
J13 = os.path.join(H13, 'unit-13.json'); j13 = json.load(open(J13))
if 'Unit 12 NOT locked' in j13.get('boundary', ''):
    j13['boundary'] = j13['boundary'].replace("hinge B102.3 draft 'to guess the next word well…', Unit 12 NOT locked", "hinge B102.3 'And to guess the next word well…', Unit 12 LOCKED 06:58").replace('Unit 14 (answer + invitation, draft v1, not locked)', 'Unit 14 (answer + invitation, LOCKED 06:58)')
    json.dump(j13, open(J13, 'w'), indent=1, ensure_ascii=False)

# ---------- UNITS.md ----------
UP = os.path.join(C, 'UNITS.md'); u = open(UP).read()
if '| unit-12 | Attention' not in u:
    r12 = ('| unit-12 | Attention: bank, context, borrowing, knobs, next-word equations | %s (%d) — transcript LOCKED by Hadi 2026-12-13 06:58 EST (units/unit-12/TRANSCRIPT_LOCKED.md = v6); draft id B101.0a→B101.1, B101.1→B101.2 at lock | CLK by narration (~110 s est.) | token space left, \"bank\" right; \"Language is tricky. Some words are spelled the same, but mean different things. Take bank.\" (B099) | \"And to guess the next word well, a model has to know how every word before it shapes the meaning.\" (B102.3) → unit-13 | bank two meanings; plain adding cannot tell them apart; context; borrowing from earlier words, unequal amounts, again and again; attention + 2017 paper; context window; knobs; translations limited; next-word guessing = abundant equations | ARC-16..19 | units/unit-12/TRANSCRIPT_LOCKED.md; units/unit-12/unit-12.json |\n' % (', '.join(B12), len(B12)))
    old = '| unit-12 (planned, Hadi 2026-12-13 03:59/04:37) |'
    i = u.index(old); j = u.index('\n', i) + 1
    u = u[:i] + r12 + '| ~~unit-12 (planned)~~ SUPERSEDED by UNIT12-LOCK row 12800 (Hadi lock 2026-12-13 06:58 EST) — old row: ' + u[i + 2:j] + u[j:]
if '| unit-14 | The answer' not in u:
    r14 = ('| unit-14 | The answer + invitation | %s (%d) — transcript LOCKED by Hadi 2026-12-13 06:58 EST (units/unit-14/TRANSCRIPT_LOCKED.md = v4) | CLK by narration (~65 s est.) | back at the workshop (Unit 1 look); \"We started with one question.\" (B106) | \"And the picture you developed here comes with us.\" (B107.4) — end card | answer: directions, not single numbers, carry meaning; more numbers = more ways to differ; words before adjust each direction; birth of transformers (language models behind today\'s chatbots); paper → ChatGPT in less than ten years; Chapter One; subscribe/follow | ARC-21/ARC-22 | units/unit-14/TRANSCRIPT_LOCKED.md; units/unit-14/unit-14.json |\n' % (', '.join(B14), len(B14)))
    u = u.rstrip('\n') + '\n' + r14
if 'UNIT12-LOCK row 12800' not in u.split('| Unit | Title |')[0]:
    total = sum(len(json.load(open(os.path.join(U, 'unit-%02d' % n, 'unit-%02d.json' % n)))['beats']) for n in range(1, 15))
    note = ('> UNIT12-LOCK row 12800 + UNIT14-LOCK row 12830 (%s EST): ALL 14 unit transcripts LOCKED (Hadi 2026-12-13 06:58: Unit 12 v6, Unit 14 v4; Unit 1 approved 100%%). '
            'Total 14 context units, %d beats (U1 8, U2 13, U3 17, U4 13, U5 11, U6 10, U7 13, U8 15, U9 12, U10 25, U11 16, U12 16, U13 17, U14 11 — counted from unit-NN.json beats). '
            'Hadi 06:58: transcripts of units without visuals may still be adjusted to fit the visual in the visual pass (PDF/build cycles); new beats may be created then. '
            'Every older note above about 13/15/17 units or Unit 12/14 drafts is stale.\n\n' % (NOW, total))
    k = u.index('| Unit | Title |'); u = u[:k] + note + u[k:]
open(UP, 'w').write(u)

# ---------- BEAT_IDS.md ----------
BP = os.path.join(C, 'BEAT_IDS.md'); bt = open(BP).read()
if '| B101.0a |' not in bt:
    i = bt.index('| B103.0a | B103.1 |')
    bt = bt[:i] + '| B101.0a | B101.1 |\n' + bt[i:]
    bt = bt.rstrip('\n') + ('\n\n> Unit 12 lock (UNIT12-LOCK row 12800, %s EST): v6 draft B101.1 (\"But how much should each word lend…\") became B101.2 when B101.0a became B101.1; v6 B101.1 is NOT an alias (collides with the new id). Locked map: units/unit-12/TRANSCRIPT_LOCKED.md + unit-12.json beat_id_map. Unit 14 (UNIT14-LOCK row 12830) uses B106–B107.4; original B106/B107 ids reused as anchors (old bank lines superseded).\n' % NOW)
    open(BP, 'w').write(bt)
print('ok', NOW, {k: v for k, v in res.items()})
