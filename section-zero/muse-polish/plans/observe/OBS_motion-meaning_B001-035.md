# OBS-motion-meaning B001–035: what each motion tells the viewer (with the B018 "stamp" answer)

- **Job:** J0003 · family OBSERVE · agent 4a84922b · 2026-12-10, work began 22:00:58 EST
- **Instruction:** Hadi, 21:59 EST, from his screenshot of live **v17 (edff31f)** at 1:46.8, B019. In his words: "There is this stamp action when it goes to the left and to the right and leaves this mark on the wooden part. One looks like negative and the other was supposed to be positive, or what is that? Why do we have that action? ... what are they telling us, just from the movement perspective, or are they just random?" He asked for an observation first. Nothing in this job was planned, executed or changed.
- **Downstream:** a PLAN job (motion-meaning cleanup) takes the ranked list in §4.
- **Scope checked:** scene `section-zero-b001-035.final.json` at branch head edff31f (local mirror blob 7f87a6a matches the branch). I read every animated node: 312 nodes with varying tracks, excluding shadows, grouped below into 74 motions. Evidence frames are from the existing v16 B016–020 6 fps frames (B016–019 is pixel-identical to v17, which only touched B030 labels) and from ChatGPT's cut. The machine was overloaded, so I did no new renders.
- **Standard used:** Mayer's *coherence* principle (people learn better when extraneous material is excluded) and *signaling* principle (cues help only when they point to what the narration is talking about). Schneider et al. 2018 (meta-analysis, *Educational Research Review*) found the same: cues help when they mark the referred element, and decorative cues do not help. Motion-graphics practice says every move should answer "what is this telling us". The project's own EMPHASIS RULE in `story.rules` applies too.

---

## 1. The stamp, in plain words

**What it is.** In B018 ("Move it left and the size number gets smaller. Move it right and it gets larger. Both moves change what we're saying about size."), a brass pickup lifts the galleon label onto a carriage on the wooden size guide. The label slides **left**, and a small spring-loaded **punch (die)** drops and presses an oblong dent into the wood under that spot. Then the label slides **right**, and the punch presses a second identical dent. On "Both moves change…" each dent glints once. Both dents then **stay on the guide through B019 and B020**, until the B021 hand-off (closing-cut, film ≈128.4 s). That is the frame Hadi photographed at 1:46.8.

![sequence](motion-meaning/evidence_B018-019_stamp_sequence_v16.jpg)

**What it was meant to say.** ChatGPT's shot notes (`src/1d-approved/direction/size-trials/shot.json`, "What the size line says") describe it as *"A spring-loaded punch presses a short witness mark into the maple below this reading"*, with retained state *"Leave both witness marks … for Beat 19"*. So the dents were meant as **witness marks**: a record of the two places we tried putting the galleon, so the last sentence can compare the two readings. It is copied faithfully from ChatGPT's cut (cut frames 100.0 s and 104.7 s show the same two dents):

![chatgpt](motion-meaning/evidence_chatgpt_cut_B018.jpg)

**Why it doesn't work (verdict: CONFUSING, objective).**
1. **It reads as maths symbols.** Each dent is a short horizontal bar (asset `size-trials/impression.png`, 128×92 px, drawn 32×23 in the scene). On a number line, a short horizontal bar reads as a **minus sign**. Two identical bars read as "− … −", or, as Hadi read it, "negative … positive". The video is about numbers, so a mark that looks like a sign suggests something false.
2. **Both marks are identical**, but the narration contrasts them (smaller vs larger). Nothing in the mark says which is which.
3. **The narration never mentions a mark, a record or a dent.** The sentence is about the *meaning* of position ("what we're saying about size"), not about leaving traces. By coherence, an un-narrated mechanism (pickup, shoe, spring die, punch, dent, glint) is extraneous load. That is six props for one idea.
4. **The marks outlive their beat.** They stay through B019 ("one number can identify a word") and B020 ("map of meaning"), where they mean nothing. That is exactly where Hadi noticed them.
5. **The "right" reading is not actually to the right of where the galleon started.** Measured from JSON and frames: at 98.3 s the galleon pivot is at screen x ≈ 957, and after "move it right" at 103.3 s it is at ≈ 930. In guide-local x, the galleon stop is at 660, the left trial at 288 and the right trial at **632**. The "larger" mark is therefore 28 px *left* of the galleon's own stop (ChatGPT's readings were 586 / 930 around a fixed yacht at 694). "Move it right and it gets larger" ends on a reading slightly *smaller* than the starting one, so the motion contradicts the words. It is also an objective defect that was copied.

**What the motion itself does say well:** the carriage sliding left and right with the index arrows (era wings) pointing the way. Sliding the same word changes its number; that *is* the lesson of B018. The keepable motion is the slide. The stamp and dents are the problem.

---

## 2. Counts by verdict (74 motions in B001–035)

| verdict | count | meaning |
|---|---:|---|
| MEANINGFUL | 50 | supports a spoken word or concept |
| DECORATIVE | 12 | no meaning; candidate to remove (coherence) |
| CONFUSING | 7 | implies something false or unexplained |
| BROKEN | 5 | motion or timing defect (2 already fixed on the branch, marked) |

---

## 3. All motions, by beat

Times are film seconds (approximate where taken from cues through the teaching clock). "Rule" = the EMPHASIS RULE in story.rules.

| # | beat | motion (layer) | what it does | what it tells the viewer / words supported | verdict |
|---|---|---|---|---|---|
| 1 | B001 | WORDS label (words-label) | rises from book, bounces 2 hops | "words" come from the dictionary | MEANINGFUL (bounce approved by Hadi) |
| 2 | B001 | NUMBERS label | out of computer, bounces | "numbers" come from the machine | MEANINGFUL |
| 3 | B001 | CRT flash 1 (crt-light) | screen glow + glare | ties "language model" to the computer | MEANINGFUL |
| 4 | B001 | LLM on screen (crt-llm revealRight) | types in | names the subject | MEANINGFUL |
| 5 | B002 | page turns ×3 | book pages flip | "every word in English" | MEANINGFUL |
| 6 | B002 | ENGLISH label bounce | rises from book | "English" | MEANINGFUL |
| 7 | B003 | "1, 2, 3…" count bounce | out of computer | "numbers" a computer understands | MEANINGFUL |
| 8 | B003 | curl arrow | carries WORDS → numbers | "turn each word into numbers" | MEANINGFUL |
| 9 | B003 | CRT flash 2 | second glow | "a computer could understand" (repeats #3, same cue twice) | DECORATIVE |
| 10 | B004 | card + pencil arrive | land on table | "where would you begin?" → invitation to try | MEANINGFUL |
| 11 | B005 | pencil route + fork (option-upper/lower) | line splits | "where that idea runs into trouble" | MEANINGFUL |
| 12 | B005 | junction ring | ring at the fork | marks the decision point | MEANINGFUL |
| 13 | B006 | CRT fork diagram + step dot | screen draws fork, dot steps | "find the next move" | MEANINGFUL |
| 14 | B007 | LANGUAGE MODELS sign rises | lands on bench on the words | names the topic | MEANINGFUL |
| 15 | B007 | warm bulb lights (lamp) | bulb on | "idea switches on": a metaphor not in the narration | DECORATIVE |
| 16 | B007 | Google on screen | reveals | "researchers at Google" | MEANINGFUL |
| 17 | B007 | WORDS pulse / count pulse (pulse-numbers-b007) | scale pulse | "words and numbers" named | MEANINGFUL |
| 18 | B007 | numeral-reflection glaze sweep on count (25.5–26.1 s) | light sweep across "1, 2, 3" | second cue on a moment that already has a pulse; decorative glint (rule) | DECORATIVE |
| 19 | B008 | card/pencil/words/numbers withdraw, book closes | clear the table | "picture you develop here" → contract done, new surface | MEANINGFUL |
| 20 | B008 | tray lands | new work surface | the tool for the series | MEANINGFUL |
| 21 | B009 | camera push room → tray | shared zoom | focus: "let's try the simplest thing" | MEANINGFUL |
| 22 | B009 | computer slides out | leaves frame | transition (driven by camera) | MEANINGFUL |
| 23 | B009 | rule draws, stickers land, 2/4/8 appear | build the list | "canoe is two, yacht is four, galleon is eight" | MEANINGFUL (4 one-frame jumps pre-v16 = BROKEN item, see #70) |
| 24 | B010 | 4 counter arrives, stroke runs up list, yacht lights | lookup | "give the computer a four… look up yacht" | MEANINGFUL |
| 25 | B011 | 4 tied to yacht with linen loop | name tag | "a name tag" | MEANINGFUL |
| 26 | B012 | plaques/vessels lift away (list-leaves) | leave bare 2,4,8 | "suppose you only had the numbers" | MEANINGFUL |
| 27 | B012 | pulses on 2/4/8 | scale pulse on "numbers" | rule-compliant | MEANINGFUL |
| 28 | B013 | brass rule measures 0–4, unfolds 0–8 + ticks | measure | "eight is twice four" (Hadi: keep) | MEANINGFUL |
| 29 | B013 | galleon then yacht cards drop back | return | "galleon… twice a yacht" | MEANINGFUL |
| 30 | B014 | canoe ↔ galleon lifted-arc swap | trade places, numbers fixed | "trade two labels" | MEANINGFUL |
| 31 | B014 | "fired edge" stretch during swap (canoe/galleon-fired-edge) | edge thickens while lifted | material depth only | DECORATIVE (harmless; v16 sticker side already shows thickness) |
| 32 | B014 | two-registration-tongue scale/fade near the 2 | pointer stub fades | un-narrated leftover of ChatGPT's slip | DECORATIVE |
| 33 | B014 | canoe pulse "caNOES" | pulse | rule-compliant | MEANINGFUL |
| 34 | B015 | setting tool swaps canoe label for "anything" | tool path | "putting its name over eight" (Hadi: keep) | MEANINGFUL |
| 35 | B015 | matching brass spans sweep 0–4 / 4–8 | light runs along the two spans | "the arithmetic relationship" | MEANINGFUL |
| 36 | B015 | cards clear | leave rule + numbers | "before we put a single word on the line" | MEANINGFUL |
| 37 | B016 | brass rule folds away, size guide slides in | new instrument | "choose the numbers more carefully" | MEANINGFUL |
| 38 | B016 | cards enter in size order onto stops | order | "in order by size" | MEANINGFUL |
| 39 | B016 | index arrow travels right **and grows** (scale 1.00→2.06) | arrow | "farther right means larger" | MEANINGFUL |
| 40 | B017 | c. 1600 date tag drops and unfurls | era tag | "an earlier era" | MEANINGFUL |
| 41 | B017 | glint along the guide groove (era-groove-reflection, ~92.1 s) | light sweep | "this size line" named; sweep shape, not the rule's pulse | DECORATIVE (convert or remove) |
| 42 | B017 | era wings (left/right arrows) open on the index | two arrows | "where could you move it" → two possible moves | MEANINGFUL |
| 43 | B018 | pickup/shoe lifts label onto carriage | brass mechanism | not narrated; extra props | CONFUSING (extraneous mechanism) |
| 44 | B018 | label slides left, then right with arrows | slide | "move it left… move it right" | MEANINGFUL |
| 45 | B018 | **spring die punches dent ×2** | stamp | not narrated; dents read as minus signs | **CONFUSING** |
| 46 | B018 | **right trial lands at 632 < galleon stop 660** | position | "right… larger" lands smaller than the start | **BROKEN** (contradicts narration) |
| 47 | B018 | dents glint in turn (impression-glint) | light | "both moves change" → points at the confusing marks | CONFUSING |
| 48 | B018 | left arrow head shrinks to 0.55, right arrow drops to 13 px stub (era-travel-*) | arrow lengths copied from cut | arrows half-closed, irregular: no meaning in the shrink | CONFUSING (cut-copied irregularity) |
| 49 | B019 | **dents stay on guide** (to 128.4 s) | persist | nothing in B019/B020 refers to them | **CONFUSING** (Hadi's frame) |
| 50 | B019 | 4 counter tags yacht again (recap-yacht-tag) | name tag returns | "one number can identify a word" | MEANINGFUL |
| 51 | B019 | galleon label snaps back to its stop (632→660 at ~107 s) | jump | un-narrated correction of #46 during "identify a word" | BROKEN (unexplained move) |
| 52 | B019 | order register replaces guide; reader passes, keys turn green | new instrument | "their order can express one aspect of meaning" | MEANINGFUL concept, CONFUSING form: a second new instrument for the same order the guide already shows |
| 53 | B019 | rim-read sweeps on each card as reader passes | light sweep ×3 | double cue with the green keys | DECORATIVE |
| 54 | B020 | atlas leaf + key card fold open at left (closing-atlas) | cards turn | "map of meaning" → atlas/key metaphor, never named | DECORATIVE (metaphor unspoken; possible taste keep) |
| 55 | B020 | keeper latches over galleon's size key | latch | "galleon's size" fixed | CONFUSING (implies size gets locked; narration asks for an independent number) |
| 56 | B020 | ribbon drops from date tag | ribbon | "era" | DECORATIVE |
| 57 | B021 | tag [8] widens to [8, −5] | second number inks in | "one more number to every word" | MEANINGFUL |
| 58 | B021 | camera lowers, tray tilts, grid lands | line → plane | "a point on a plane" | MEANINGFUL |
| 59 | B021 | stickers → ceramic boats straight swap | material change | stage change 1D→2D, but no transition | BROKEN-ish (known; taste design pending Hadi) |
| 60 | B022 | canoe/yacht step aside; size traced; dashed column | isolate galleon, same-size set | "think about the galleon… on our line" | MEANINGFUL |
| 61 | B022 | galleon nudges when its size is traced | small jog | no word; reads as a glitch | DECORATIVE |
| 62 | B023 | history axis draws up/down, halves tinted, galleon rises, tag rides | second direction | "above… long way, below… recent" | MEANINGFUL |
| 63 | B024–B025 | yacht slides to galleon size and drops; runabout lands; dashed row | placement | "where would it go" | MEANINGFUL |
| 64 | B026 | size line redrawn + ring; solid column/row | line vs plane comparison | "on the line… on the plane" | MEANINGFUL |
| 65 | B027–B029 | arrows draw from centre; canoe/kayak rise; old arrows dim; yacht arrow redrawn | directions | "draw an arrow… point almost the same way… different way" | MEANINGFUL |
| 66 | B029 | light stripe fades in on kayak/canoe shafts late | styling change | no word | DECORATIVE |
| 67 | B028–B030 | ring pulses on centre, yacht, kayak, canoe; yacht swells on "larger"; pair ellipse | cues | each named when spoken | MEANINGFUL |
| 68 | B030 | half-plane names dimmed at splice | one-frame dim | copied splice defect | BROKEN, **fixed in v17 edff31f** |
| 69 | B031–B032 | word chips + rays arrive one by one; capsules light canoe/kayak then canoe/hovercraft | word map | "a few more vessel words… same way… opposite ways" | MEANINGFUL |
| 70 | B009 | 4 one-frame jumps at sticker entrances (pre-v16) | pops | none | BROKEN (known) |
| 71 | B033 | shutter flash, print shrinks to corner, slides away in B034 | photo | "keep that picture for later" | MEANINGFUL (shutter sound being added) |
| 72 | B034 | teal/amber glaze, coloured rays, rings, running arrowheads, halos | pair highlight | "houseboat and speedboat… same way": glaze + ray = meaningful; halos + running heads = extra | MEANINGFUL core, halos/running heads DECORATIVE |
| 73 | B035 | speedboat ring pulses **twice** during the question (225.8–228.8 s) | double pulse | rule: one pulse per mention, only on a named object; the second pulse has no mention | CONFUSING (rule violation) |
| 74 | B035 | dashed size guides; speedboat chip slides right/back, up/back with ray | test moves | "slide the speedboat… its size or its history changes" | MEANINGFUL |

(The DECORATIVE count of 12 is rows 9, 15, 18, 31, 32, 41, 53, 54, 56, 61, 66 and the halos/running heads in 72. The CONFUSING count of 7 is 43, 45, 47, 48, 49, 55 and 73. Row 52 is counted as MEANINGFUL with a form note. The BROKEN count of 5 is 46, 51, 59, 68 (fixed) and 70.)

---

## 4. Ranked list for the PLAN job

**Objective (contradicts narration, false reading, or rule violation): fix without asking Hadi.**
1. **B018 stamp/dents (#45, #47, #49):** remove the punch, both dents and their glints, so nothing is left on the guide in B019–B020. JSON only: hide `trial-spring-die`, `trial-*-impression`, `trial-*-impression-glint`. The assets can stay unused or be removed via ASSET-REMOVE.
2. **B018 "right" reading lands left of the start (#46, #51):** make the right trial land clearly **right of the galleon stop**. The rail line ends at about guide-local x ≈ 747 (screen ≈ 1045), so there is only about 85 px of room right of the stop: aim at ≈ 725–735, with the label kept inside the guide and clear of the tray rim. The guide also cannot hold a right trial as far from the stop as the left one (372 px), so the asymmetry has to be accepted, or the guide/stops re-spaced. That choice is taste. Then return it to 660 with one eased move *in B018*, during "Both moves change…", instead of the unexplained snap at ~107 s in B019. JSON only (`ordinal-index.x` and the carriage x).
3. **B035 double speedboat pulse (#73):** keep one pulse, on "speedboat" if spoken in range, else none (rule).
4. **B018 arrow irregularities (#48):** arrows should simply point the direction of travel at full shape, not half-shrink to a 0.55 head or a 13 px stub copied from the cut.
5. **B007 numeral glaze sweep (#18):** a second cue on a pulse moment. Remove it (rule: no decorative glints).
6. **B009 one-frame jumps (#70):** already known, in the B009 plan.

**Taste (propose to Hadi, do not apply without his yes):**
7. **B018 pickup mechanism (#43):** simplify to "the galleon label itself slides along the rail", with no brass pickup or shoe. Fewer props, same lesson.
8. **B019 order register (#52, #53):** keep the order idea on the existing size guide (light the three stops in order as narration says "order") instead of swapping in a second instrument with sweeps.
9. **B020 atlas/key/keeper/ribbon (#54–56):** the keeper latch suggests "size is locked", the opposite of "independently". Options: drop the keeper and ribbon and keep only the atlas page as "map", or replace all four with a simple question beat that leads into the B021 [8] → [8, −5] tag.
10. **Small decorative leftovers:** #9 second CRT flash, #15 bulb, #31 fired-edge stretch, #32 registration tongue, #41 groove glint (convert to a rule pulse on the guide or drop), #61 galleon nudge, #66 shaft stripe, #72 halos/running arrowheads.
11. **B021 sticker → 3D transition (#59):** already open with Hadi (rise-and-turn design).

**Suggested playbooks:** JSON-1 / JSON-M for items 1–5 (all JSON-only, one fragment each: b016-020 for 1, 2, 4, 8, 9; b031-035 for 3; b001-008 for 5). ASSET-REMOVE optional for the size-trials punch and impression assets. REVIEW checks: frame-by-frame 99–110 s at 30 fps; the guide is clean at 106.8 s (Hadi's frame); the right reading is visibly right of the galleon stop; no rim crossing.

## 5. Evidence files
- `plans/observe/motion-meaning/evidence_B018-019_stamp_sequence_v16.jpg`: 8 crops, 98.3–108.7 s, current build
- `plans/observe/motion-meaning/evidence_chatgpt_cut_B018.jpg`: ChatGPT cut at 96.9, 97.6, 100.0, 104.7 s (same dents)
- `plans/observe/motion-meaning/hadi_crop_marks.png`: crop of Hadi's screenshot showing the two dents
- `plans/observe/motion-meaning/assets_size-trials.png`: the assets (impression, bevel-light, punch, shoe, stem)
