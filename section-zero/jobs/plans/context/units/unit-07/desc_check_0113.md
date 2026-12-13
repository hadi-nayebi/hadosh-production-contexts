# Unit 7 desc check — UPDFCTX-U07-0113 (row 10692, 2026-12-13 01:17 EST)
For the desc/PDF builder to merge. No PDF/desc built here. Ground truth: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md (locked Hadi 2026-12-13 01:00 EST, boundary line 2: B066 → B079 flipped order incl. B067 rewrite, B068.1, B081/B082 moved in).

## 1. Beat-file anchoring — 13/13 exact, 0 fixed
Method: exact substring of each locked narration cell searched in plans/context/<beat>.md, sed-verified at the hit line. Every beat already carries the UNIT7-LOCK anchor (2026-12-13 01:10) quoting the locked line verbatim and citing the locked file; no mismatch, so no anchor row appended (appending a duplicate would be padding).

| beat | locked src | beat file hit | sentences | verdict |
|---|---|---|---|---|
| B066 | TRANSCRIPT_LOCKED.md:14 | plans/context/B066.md:16 | 2 | EXACT |
| B067 | TRANSCRIPT_LOCKED.md:15 | plans/context/B067.md:16 | 3 | EXACT |
| B068 | TRANSCRIPT_LOCKED.md:16 | plans/context/B068.md:16 | 2 | EXACT |
| B068.1 | TRANSCRIPT_LOCKED.md:17 | plans/context/B068.1.md:16 | 2 | EXACT |
| B071 | TRANSCRIPT_LOCKED.md:18 | plans/context/B071.md:16 | 1 | EXACT |
| B076 | TRANSCRIPT_LOCKED.md:19 | plans/context/B076.md:16 | 2 | EXACT |
| B073 | TRANSCRIPT_LOCKED.md:20 | plans/context/B073.md:16 | 3 | EXACT |
| B075.1 | TRANSCRIPT_LOCKED.md:21 | plans/context/B075.1.md:17 | 1 | EXACT |
| B072 | TRANSCRIPT_LOCKED.md:22 | plans/context/B072.md:16 | 1 | EXACT |
| B078 | TRANSCRIPT_LOCKED.md:23 | plans/context/B078.md:16 | 1 | EXACT |
| B081 | TRANSCRIPT_LOCKED.md:24 | plans/context/B081.md:16 | 4 | EXACT |
| B082 | TRANSCRIPT_LOCKED.md:25 | plans/context/B082.md:16 | 2 | EXACT |
| B079 | TRANSCRIPT_LOCKED.md:26 | plans/context/B079.md:16 | 2 | EXACT |

Total: 13 beats, 26 sentences. DEFECT for builder (not fixed here, locked file untouched): TRANSCRIPT_LOCKED.md:28 says "11 beats" — stale count carried from vA2 (TRANSCRIPT_vA2.md:19, same line); the locked table has 13 rows. Desc must cover 13 beats / 26 sentences, never 11. Pre-lock wording below each anchor is history only (anchor header, e.g. plans/context/B066.md:14).

## 2. Merged beats — already folded, 0 stamps added
- B074: plans/context/B074.md:16 FOLDED, content in B073, citing TRANSCRIPT_LOCKED.md:20. No own line.
- B075: plans/context/B075.md:16 FOLDED, content in B073, citing TRANSCRIPT_LOCKED.md:20. No own line. (B075.1 is live, plans/context/B075.1.md:17 — do not confuse.)
- B077: plans/context/B077.md:16 FOLDED, content in B076, citing TRANSCRIPT_LOCKED.md:19. No own line.
Builder warning: front matter of all three still reads plan_ready: yes (B074.md:4, B075.md:4, B077.md:4) and hundreds of pre-lock rows follow the fold stamp — a builder scanning past line 16 will double-count. Desc/PDF must list B074/B075/B077 only as folded-into B073/B073/B076, with no panels of their own.

## 3. The 13 directions — 12 introduced, 1 orphan ('home')
Locked list (TRANSCRIPT_LOCKED.md:28): boat, house, floor area, age, size, speed, wood, brick, stone, patrol, sport, transport, home.
Named as directions in locked narration: house (B071/B073), floor area + age (B066), wood/brick/stone (B068/B076), patrol/sport/transport (B073/B082), size/age/speed (B078/B081), boat+house as categories (B072/B081). That is 12 of 13.
'home' is never introduced as a direction anywhere in Unit 7 narration — 'home/homes' appear only as the objects being sorted (B066/B068/B068.1). Beat-file check: 'home' occurs 0 times in plans/context/B079.md, B081.md, B082.md and once in B078.md:35, where it is the old boat-purpose kind ("sport/transport, home/patrol", LADDER 2026-12-10) — i.e. 'home' = the stay-aboard purpose from Unit 6 (plans/context/B061.md:47, home/"Staying aboard" cue), carried into the 13 list since TRANSCRIPT_vA2.md:19 without a line that earns it. Note B073 now says the houseboat step pointed toward 'house', not 'home', so the purpose quartet patrol/sport/transport/home is broken in narration: three named, home silent.
Builder must decide explicitly (flag to Hadi, do not silently draw 13 labels): either (a) show 12 labelled directions + 1 unlabelled glimpse arrow (13-arrow rule, plans/context/HADI_ARC_20261211-1635.md:32 ARC-9 house tour), or (b) label 'home' and accept an unspoken label competing at B079, or (c) ALT line naming home. Also B081 regroups only nature/make/describe and B082 do — 'home' fits no family as spoken (it would sit with things people do / stay aboard), so the family clustering in the desc must place or omit it deliberately.

## 4. What the desc builder must cover, per beat (sentences)
Order is flipped locked order, not numeric: B066(2) B067(3) B068(2) B068.1(2) B071(1) B076(2) B073(3) B075.1(1) B072(1) B078(1) B081(4) B082(2) B079(2) = 26 sentences.
- B066: arrival at house tip, local map reopens; 2D spread floor area × age (mirror boats).
- B067: cabin vs cottage close pair, glow/dim; question beat — desc needs the held question moment, not just setup.
- B068: third number = material; price/longevity consequence; axis rises perpendicular.
- B068.1: NEW transition — pair pulls apart AND same-material homes align; thinnest beat file (29 lines, gaps take/window/picture open, plans/context/B068.1.md:24-28), desc cannot lean on beat file, must specify re-sort motion from locked visual note TRANSCRIPT_LOCKED.md:17.
- B071: pull back, convergence to shared house direction (single sentence, camera move is the content).
- B076: material steps survive pull-back; wood/brick/stone directions branch (absorbs B077).
- B073: boat steps recalled without re-zoom; houseboat→house, cutter→patrol, others→sport/transport (absorbs B074/B075).
- B075.1: one-line generalisation (kinds inside a category) — desc must show both clusters, not a new scene.
- B072: one origin for boats+houses (single sentence, hinge to regrouping).
- B078: size/age/speed join (single sentence; 'location' dropped vs old line — desc must not resurrect it).
- B081: regroup into nature / things people make / describe (4 sentences, densest beat; bricks move family vs B076 materials — desc must make brick's regroup legible).
- B082: patrol/sport/transport = things people do (home missing here, see §3).
- B079: concept space named, room for many more; 13-direction fan decision (§3) lands here; sphere is next unit, do not open it.

## 5. Curiosity
PROPOSED row appended to plans/context/B068.1.md (weakest landing: 'start to point together' is abstract; make same-material shafts visibly parallel/colour-family before the pull-apart finishes). ARC-9 (plans/context/HADI_ARC_20261211-1635.md:32).
