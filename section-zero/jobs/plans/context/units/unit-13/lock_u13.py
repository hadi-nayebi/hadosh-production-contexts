"""UNIT13-LOCK row 12550 (Ravi subagent, 2026-12-13 ~06:35 EST).
Reconciles Unit 13 provisional ids (v5 draft: B103.0a/B103.0b letters = versions per BEAT_IDS.md, so wrong for new beats)
to point numbers; narration column is never touched (asserted). Writes beat files, unit-13.json, UNITS.md row, BEAT_IDS note."""
import json, re, os, datetime
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.normpath(os.path.join(H, '../..'))
NOW = datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M')
MAP = [('B103', 'B103'), ('B103.0a', 'B103.1'), ('B103.0b', 'B103.2'), ('B103.1', 'B103.3'), ('B103.2', 'B103.4'),
       ('B103.3', 'B103.5'), ('B103.4', 'B103.6'), ('B103.5', 'B103.7'), ('B103.6', 'B103.8'), ('B103.7', 'B103.9'),
       ('B104', 'B104'), ('B104.1', 'B104.1'), ('B104.2', 'B104.2'), ('B104.3', 'B104.3'), ('B104.4', 'B104.4'),
       ('B104.5', 'B104.5'), ('B104.6', 'B104.6')]
M = dict(MAP)
LP = os.path.join(H, 'TRANSCRIPT_LOCKED.md'); txt = open(LP).read()
rows = re.findall(r'^\| (B10[34][^ |]*) \| (.*?) \| (.*?) \|$', txt, re.M)
assert [r[0] for r in rows] == [a for a, _ in MAP] or [r[0] for r in rows] == [b for _, b in MAP], [r[0] for r in rows]
already = [r[0] for r in rows] == [b for _, b in MAP]
narr = [r[1] for r in rows]
if not already:
    out = []
    for line in txt.split('\n'):
        m = re.match(r'^\| (B10[34][^ |]*) \| ', line)
        out.append('| %s | ' % M[m.group(1)] + line[m.end():] if m else line)
    txt2 = '\n'.join(out)
    txt2 = txt2.replace('(v5 header follows)', '## BEAT IDS RECONCILED at lock (UNIT13-LOCK row 12550, %s EST)\nNarration unchanged (asserted by units/unit-13/lock_u13.py). v5 draft letters B103.0a/B103.0b broke BEAT_IDS.md (letters = versions), so the inserts after original B103 are renumbered as point numbers in order: ' % NOW
        + ', '.join('%s→%s' % (a, b) for a, b in MAP if a != b) + '. Draft files v2–v5 keep their old ids (history only). B103/B104 are original ids (cut in the 2026-12-11 arc lock, no beat files) reused as anchors, like Unit 11 reused B095–B098. No collision with Unit 14 drafts (B106–B107.2) or B105.\n\n(v5 header follows)', 1)
    rows2 = re.findall(r'^\| (B10[34][^ |]*) \| (.*?) \| (.*?) \|$', txt2, re.M)
    assert [r[1] for r in rows2] == narr and [r[0] for r in rows2] == [b for _, b in MAP]
    open(LP, 'w').write(txt2); txt = txt2
LINE = {}
for i, l in enumerate(txt.split('\n'), 1):
    m = re.match(r'^\| (B10[34][^ |]*) \| (.*?) \| (.*?) \|$', l)
    if m: LINE[m.group(1)] = (i, m.group(2), m.group(3))
BEATS = [b for _, b in MAP]
QUOTE = "Okay, this is a very good version for unit 13 and one decision make and you can lock it"
# beat files
for b in BEATS:
    p = os.path.join(C, b + '.md'); ln, nar, vis = LINE[b]
    anchor = ('- **unit-13** · LOCKED by Hadi 2026-12-13 06:27 EST · "%s" — picture: %s — src: units/unit-13/TRANSCRIPT_LOCKED.md:%d' % (nar, vis, ln))
    if os.path.exists(p):
        s = open(p).read()
        if 'UNIT13-LOCK' in s: continue
        s = s.rstrip('\n') + '\n\n## UNIT (anchor)\n\n' + anchor + ' — UNIT13-LOCK row 12550 %s\n' % NOW
        open(p, 'w').write(s); continue
    coll = 'b101-105'
    s = ('---\nbeat: %s\ncollection: %s\nplan_ready: no\npasses_done: 0\ngaps_open: 3\nsources_read: 1\nupdated: "%s"\n---\n'
         '# %s — working memory (OBSERVE only; never the scene JSON)\n\n'
         'New beat from units/unit-13/TRANSCRIPT_LOCKED.md (point id per plans/context/BEAT_IDS.md). Not in the live video or staging yet. Created by UNIT13-LOCK row 12550.\n\n'
         '## UNIT (anchor)\n\nUnits are the anchor (Hadi 2026-12-12 23:02/23:08; plans/context/UNITS.md, plans/context/BEAT_IDS.md). The locked line below is the default wording; changes go in as A/B versions only. — UNIT13-LOCK row 12550 %s\n\n%s\n\n'
         '## GAPS\n\n'
         '- **gap-voice**: OPEN — NEEDS-SOURCE: Ravi TTS take of the locked wording on staging (row 12560 TX-U13-LOCK; clone only once Hadi approves final audio) — src: units/unit-13/TRANSCRIPT_LOCKED.md:%d\n'
         '- **gap-staging-window**: OPEN — NEEDS-SOURCE: staging window/timing on muse/sz-next once take and neighbours land; no clock yet — src: units/unit-13/TRANSCRIPT_LOCKED.md:%d\n'
         '- **gap-picture**: OPEN — NEEDS-SOURCE: built picture matching the transcript visual cell (Hadi 2026-12-13 03:47 real-3D rules), checked frame by frame; no frames yet — src: units/unit-13/TRANSCRIPT_LOCKED.md:%d\n'
         ) % (b, coll, NOW, b, NOW, anchor, ln, ln, ln)
    open(p, 'w').write(s)
# unit-13.json
JP = os.path.join(H, 'unit-13.json'); old = json.load(open(JP))
if old.get('transcript_status', '').startswith('LOCKED'):
    pass
else:
    new = {
     "unit_id": "unit-13", "title": "Prediction: guess the next word, pick by closeness, training sets the knobs",
     "beats": BEATS, "beat_count": len(BEATS),
     "boundary": "Opens after Unit 12 (attention; hinge B102.3 draft 'to guess the next word well…', Unit 12 NOT locked) with B103 'Take the river again. The river rose over its bank, and flooded the…' (~2 s silent blank hold); ends B104.6 'So guessing, again and again, set every knob. Everything the model knows, it learned from what people wrote.' → Unit 14 (answer + invitation, draft v1, not locked).",
     "compartment": "JSON object compartment: one unit = variable beat count",
     "cut_range_s": "CLK by narration (no cut picture: ChatGPT's cut ends at B107; ~108 s est. per STANDARDS.md)",
     "talking_point": "viewer guesses the blank; the last word's direction points ahead; back to the sphere surface, the guess is a point; zoom — the area shrinks but never to one word (fields, town, village); pick by closeness, this time town; bias: bank carries what the model read (town pages) — baked in from the text; loop writes word by word (every chatbot answer); training nudges knobs toward the right answer; small job needs all of language; five thousand years of writing, twelve thousand dimensions; everything learned from what people wrote",
     "arc": "ARC-17/ARC-20", "sources": "units/unit-13/TRANSCRIPT_LOCKED.md (v5 + B104.5 edit); TRANSCRIPT_v2–v5; STANDARDS.md (row 12459); hadi-chat 2026-12-13 05:55/06:03/06:16/06:27",
     "hold_beats": [], "low_hadi_words": False,
     "defined_by": "Hadi 2026-12-13 05:55 lens (prediction mainly in Unit 13) + 06:16 notes; boundary = locked transcript",
     "maturity": "Transcript LOCKED 2026-12-13 06:27 EST. Visual PDF v1 next (all NEW VISUAL; Hadi 03:47 real-3D rules).",
     "plan_ready": False, "json_writes": 0,
     "transcript_status": "LOCKED by Hadi 2026-12-13 06:27 EST ('%s'); his 12,000-years idea declined as false (writing ~5,000 years) → B104.5 'Five thousand years of writing. Twelve thousand dimensions leave room for all of it.'; default frozen, changes ALT only or in PDF/visual build cycles" % QUOTE,
     "transcript_file": "units/unit-13/TRANSCRIPT_LOCKED.md",
     "beat_id_map": {a: b for a, b in MAP if a != b},
     "visual_gate": "80% GATE = ACTUAL VISUALS: nothing in Unit 13 is in the film yet → every panel NEW VISUAL (not yet in film); any panel without a confirmed visual caps at 79. Hadi 2026-12-13 03:47 rules: real lit 3D tubes/cones, no 2D fans, no flat planes/shaded areas, film style of Unit 5 P10–P12; Unit 8 sphere-surface look for the point/zoom; ≤79 until Hadi reviews clear visuals.",
     "recalls": {"unit-08 B079.3": "about twelve thousand", "unit-08 B079.4": "each arrow shows up as a single point, where it reaches the surface", "unit-12 B099.1 (draft)": "The river rose over its bank.", "unit-09": "chatbots"},
     "rows": {"lock": 12550, "tx": 12560, "pdf": 12570},
     "prev_retired_tombstone": old,
    }
    json.dump(new, open(JP, 'w'), indent=1, ensure_ascii=False)
# UNITS.md
UP = os.path.join(C, 'UNITS.md'); u = open(UP).read()
if '| unit-13 | Prediction' not in u:
    row = ('| unit-13 | Prediction: guess the next word, pick by closeness, training sets the knobs | %s (%d) — transcript LOCKED by Hadi 2026-12-13 06:27 EST (units/unit-13/TRANSCRIPT_LOCKED.md = v5 + B104.5 edit); draft ids B103.0a/B103.0b/B103.1–B103.7 renumbered B103.1–B103.9 at lock | CLK by narration (~108 s est.) | river sentence with a blank, silent hold; "Take the river again. The river rose over its bank, and flooded the…" (B103) | "So guessing, again and again, set every knob. Everything the model knows, it learned from what people wrote." (B104.6) → unit-14 | viewer guesses; guess = point on the sphere surface; zoom, candidates fields/town/village; pick by closeness (town); bias baked in from text; loop = how a model writes; training nudges knobs; five thousand years of writing / twelve thousand dimensions | ARC-17/ARC-20 | units/unit-13/TRANSCRIPT_LOCKED.md; units/unit-13/unit-13.json |\n'
           % (', '.join(BEATS), len(BEATS)))
    old_plan = '| unit-13 (planned, probably last) |'
    i = u.index(old_plan); j = u.index('\n', i) + 1
    u = u[:i] + row + '| ~~unit-13 (planned)~~ SUPERSEDED by UNIT13-LOCK row 12550 (Hadi lock 2026-12-13 06:27 EST) — old row: ' + u[i + 2:j]
    note = ('\n> UNIT13-LOCK row 12550 (%s EST): Unit 13 (prediction) LOCKED by Hadi 2026-12-13 06:27 (17 beats B103–B104.6). Units 1–11 and 13 transcripts locked (1 approved); Unit 12 (attention, v5 draft) and Unit 14 (answer + invitation, v1 draft) NOT locked. Planned total 14 context units.\n' % NOW)
    k = u.index('| Unit | Title |'); u = u[:k] + note.lstrip('\n') + '\n' + u[k:]
    open(UP, 'w').write(u)
# BEAT_IDS.md note
BP = os.path.join(C, 'BEAT_IDS.md'); bt = open(BP).read()
if 'B103.0a' not in bt:
    bt = bt.rstrip('\n') + '\n| B103.0a | B103.1 |\n| B103.0b | B103.2 |\n\n> Unit 13 lock (UNIT13-LOCK row 12550, %s EST): draft ids B103.1–B103.7 in units/unit-13/TRANSCRIPT_v2–v5.md were shifted +2 (B103.3–B103.9) when the letter ids above became point numbers; they are NOT aliases (they collide with the new ids). The locked map lives in units/unit-13/TRANSCRIPT_LOCKED.md and unit-13.json beat_id_map. Draft files are history only.\n' % NOW
    open(BP, 'w').write(bt)
print('ok', len(BEATS), 'beats; already=', already)
