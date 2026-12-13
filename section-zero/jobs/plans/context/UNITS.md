# UNITS.md — Section Zero units (collections of beats)

Defined 2026-12-12 by UNITS-DEF (Ravi) on Hadi's 03:54 EST order: a unit is a variable-size collection of beats that completes one movement, usually bounded by a camera move and a talking-point change. Unit 1 = Noema's compartment (`units/unit-01/unit-01.json`, unchanged). Every beat file B001–B109 (incl. suffix and ALT beats) is in exactly one unit; no B069/B070; B110 excluded (ChatGPT beat number, no narration — B110.md seed). Boundaries are raw until Noema's REVIEW-UNITS-DEF row agrees/disagrees per unit with file cites.

Cut range = review-cut-2e35928 windows from assets-intake/review/final_clock.json (key = beat number, valid to B068; after that ChatGPT numbering diverges, so map by narration in CLK). ⏸ = hold beat (no exact Hadi words yet). ⚠ = post-B087 stretch, few Hadi words.

> TWO UNIT TRUTHS (CTXREV-1143, dash-flag-20261212-1141-2): this file's live units (1-8 locked/agreed + 11-17 pending, 9/10 absorbed or boundary-pending; CTXREV-0213 row 10920) = CONTEXT compartments (Hadi 03:54, one movement each); the live root JSON's 10 units (U01–U10, U09/U10 empty placeholders) = FILM structure. They are different layers, not a conflict: dashboard must label 'context units' vs 'film units 10' apart, never merge counts.

> ✅ UNIT-01 APPROVED — GOLD STANDARD (Hadi 2026-12-12 18:26 EST, "approved 100% so this becomes our standard"): `units/unit-01/unit-01-APPROVED-v9.pdf` (sha256 3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98). Every other unit PDF matches it (UPDF-MATCH, playbooks/UNIT.md) to 99%, then Hadi's last 1%. Unit-02 boundary B009–B020 = PROPOSED, Hadi discussing (2026-12-12 18:26); units 03+ boundaries wait for Hadi one by one. Unit concept: units/UNIT_CONCEPT.md.

> UNIT-ANCHOR-2303 (Ravi 2026-12-12 23:20 EST, Hadi 23:02 + 23:08): 17 units now (Unit 6 confirmed by Hadi 23:29 as B057–B065 + B059.1, absorbing old unit-10; later old units renumbered −4). Units 1–5 are agreed with Hadi (1 approved, 2–5 transcripts locked); they absorbed the old unit-06/07/08 rows (B041–B055; old files kept as units/unit-04/unit-06.prev-21unit-map.json and units/unit-05/unit-0{7,8}.prev-21unit-map.json). Old unit-11…21 renumbered to unit-07…17 (unit-18…21 files left as retired tombstones). Beat ids follow plans/context/BEAT_IDS.md: inserted beats are point numbers (B035.1, B094.10), letters are versions. Every beat file B001–B056 (+B035.1, B049.1, B052.1, B053.1) opens with ## UNIT (anchor) carrying its locked line. Units 6+ boundaries are NOT agreed yet.

| Unit | Title | Beats (n) | Cut range s | Opens (camera) | Closes / hand-off | Talking point | ARC | Sources |
|---|---|---|---|---|---|---|---|---|
| unit-01 | Opening and the task | B001–B008 (8) | 0.0–36.4 | still wide workshop table, book + CRT (B001 frames static) | table clears, book closes, tray appears centre (B008 ~35.5s) | the question + the task + the contract (find the next move) | ARC-1 | unit-01.json (Noema); VISION §10 Unit 1; B001-B008.md EVENTS |
| unit-02 | 1D: one number for every word | B009 s2–B020 + B021 s1 "You guessed it right." (13, AGREED Hadi 18:59) ⏸ B017,B019,B020 | 36.4–121.4 | camera push from wide to overhead tray (B009 camera row) | held overhead tray; chip [8] widens to [8,-5] | one number = name tag, but carries false arithmetic; size works, era has nowhere to go | ARC-2 | VISION §10 Unit 2; B009.md camera; B020.md chip rows |
| unit-03 | 2D plane → direction → speed needs a third number | LOCKED Hadi 20:28 2026-12-12: B021 s2–B035 + B035.1 + B036 s1 (17) | 121.4–193.7 | camera tilt/lift off the overhead view (B021 camera track b21-pose) | canoe+kayak ellipse, arrows from centre on the plane | two numbers = point on a plane; position becomes direction; alike in more than one way | ARC-3 | B021.md camera track; VISION §10 Unit 3; B027/B030.md |
| unit-04 | Third number (speed), purpose problem, step inside the computer | B036 s2–B048 (13 incl. hinge) — boundary CONFIRMED Hadi 2026-12-12 ~20:45; transcript LOCKED 21:03 (units/unit-04/TRANSCRIPT_LOCKED.md); visuals STAMPED Hadi 2026-12-13 02:46 on PDF v4, v5 consolidation to 99%; locked audio on staging f290aca | ~256–330 | after Unit 3 hinge "You guessed it again." | B048 camera steps inside the computer | third number/speed axis; picture kept; houseboat≈cutter, purpose missing; no fourth direction in the room | ARC-4→5 | final_script B036–B048; staging narration |
| unit-05 | Inside the computer: shared starting point, boatness, concept space | B049–B056 + B049.1/B052.1/B053.1 (11) — boundary CONFIRMED Hadi 21:15; transcript LOCKED Hadi 22:25 (units/unit-05/TRANSCRIPT_LOCKED.md = v12), ALT only | ~330–394 | after Unit 4 hinge "step inside the computer" | B056 second photo pattern returns | recap; room for one more direction; tips stay, origin moves back; boatness = average, concept space | ARC-5→7 | final_script B049–B056; staging narration |
| unit-06 | Three at a time: the purpose view | B057–B065 + B059.1 (10) — boundary CONFIRMED Hadi 23:29; transcript LOCKED by Hadi 23:53 (units/unit-06/TRANSCRIPT_LOCKED.md, v3); Unit 7 opens B066; slot machine lands on three composite axes (price, carrying, time on board), never a 'purpose' axis ⏸ B060-ALT-a,B060-ALT-b | 362.9–414.2 | NEW look-back orbit 366.2-369.4 from side view (B056 handoff-camera) | houseboat step from the boatness tip isolated (B062) | workshop limit of three; many properties, choose three (slot machine) → land on PURPOSE; FORK-1 purpose/motion view | ARC-8 | HADI_WALKTHROUGH §12-13; B056.md; B060-ALT-a/b.md |
| unit-07 | House local map → concept space (flipped, mirrors the boats) | B066, B067, B068, B068.1, B071, B076, B073, B075.1, B072, B078, B081, B082, B079 (13, flipped order; B074/B075/B077 folded into rewritten lines; B081/B082 moved in from the old sphere unit) — boundary CONFIRMED + transcript LOCKED by Hadi 2026-12-13 01:00 EST (units/unit-07/TRANSCRIPT_LOCKED.md, Version A5; Version B dropped) | CLK by narration (~75 s narration) | local map at the tip of the house arrow (B066) | "Together, these directions make our concept space. And there's room for many more." (B079) | house map 2D → cabin/cottage alike → third number = material splits them → pull back: material steps + boat purpose steps (no re-zoom) → families regroup → 13-direction concept space | ARC-9 | units/unit-07/TRANSCRIPT_LOCKED.md; HADI_ARC ARC-9; walkthrough steps 13–14 |
| ~~unit-08 (old unit-12)~~ ABSORBED into unit-07 by Hadi's lock 2026-12-13 01:00 EST | — | B071–B075.1 now in unit-07 | | | | | | units/unit-07/TRANSCRIPT_LOCKED.md |
| ~~unit-09 (old unit-13)~~ ABSORBED into unit-07 by Hadi's lock 2026-12-13 01:00 EST | — | B076–B079 now in unit-07 | | | | | | units/unit-07/TRANSCRIPT_LOCKED.md |
| unit-08 | Concept sphere | B079.1, B079.2, B079.3, B079.4, B079.5, B079.6, B080, B080.1, B082.1, B082.2, B082.4 (silent), B082.5, B082.6, B082.7 (silent ~3 s), B082.8 (15) — transcript LOCKED by Hadi 2026-12-13 02:18 EST (units/unit-08/TRANSCRIPT_LOCKED.md = v10, 'idea of gender') | CLK by narration (~75 s est.) | "Now add every concept we know, each with a direction of its own." (B079.1) | "What they share is English. And English is only one language." (B082.8) | every concept → hypersphere; ~12,000 numbers per word, almost all perpendicular; surface points only, inside hidden (built later); neighborhoods: gender step, plurality step; up close every way, from far one way = English | ARC-10/ARC-11 | units/unit-08/TRANSCRIPT_LOCKED.md; units/unit-08/unit-08.json |
| unit-09 | Language space | B083, B083.1, B084, B085, B085.1 (silent ~3 s), B086, B086.1, B086.2, B086.3, B086.4, B086.5, B086.6 (12) — transcript LOCKED by Hadi 2026-12-13 03:03 EST (units/unit-09/TRANSCRIPT_LOCKED.md = v3) | CLK by narration (~70 s est.) | "Let's carry one idea out of English: the one we started with, boat." (B083) | "Back in English, let's see what else it can calculate." (B086.6) | carry boat English→Spanish = translation; languages cluster by family; language space named; learned from translations; pairs = equations (training); chatbots vs text calculators; 2017 paper tested on translation; translation just one thing → back to English | ARC-11/ARC-12 | units/unit-09/TRANSCRIPT_LOCKED.md; units/unit-09/unit-09.json |
| ~~unit-11 (old unit-15)~~ ABSORBED into unit-09 by Hadi's lock 2026-12-13 03:03 EST | — | B083–B086.4 now in unit-09 (B086.5 rewritten there; token-space line moves to the next unit) | | | | | | units/unit-09/TRANSCRIPT_LOCKED.md |
| unit-12 (old unit-16, boundary not discussed) | Back in concept space: phrases, definitions, the calculator again | B086.5–B094 (11) ⏸ B087-ALT-a,B087-ALT-b ⚠ | CLK by narration (ChatGPT numbering diverges after B068) | "back in concept space", token space line (B086.5) | "that's the calculator again" (B094) | phrase points to boatness; definitions/circular dictionaries land on the same direction; store-water job changes output; FORK-2 phrase walk / ness ride | ARC-12 | HADI_ARC ARC-12; mem 12-10#L806; B086.5-B094.md; B087-ALT-a/b.md |
| unit-13 (old unit-17, boundary not discussed) | The ball bursts: semi-origins | B094.1–B094.4 (4) ⚠ | CLK by narration (ChatGPT numbering diverges after B068) | back to the ball; arrows get their lengths back and burst (B094.1) | "a real model uses one" origin honesty line (B094.4) | categories hold finer directions; deeper = more directions; camera through lit local spaces, not busy | ARC-13 | HADI_ARC ARC-13; mem 12-11#L156; B094.1-B094.4.md |
| unit-14 (old unit-18, boundary not discussed) | Reverse ness highway | B094.5–B094.10 (6) ⚠ | CLK by narration (ChatGPT numbering diverges after B068) | camera leaves the category ball for the boat/boatness tip (B094.4→B094.5 handoff) | every ness arrow points one far way: the quality of being (B094.10) | boat+ness → houseness → things people make → inventions → newness → -ness; camera eases, never stops | ARC-14 | HADI_ARC ARC-14; MEMORY ness highway; B094.5-B094.10.md |
| unit-15 (old unit-19, boundary not discussed) | Sentences, paragraphs, the book; a prompt is a direction | B095–B102 (6) ⚠ | CLK by narration (ChatGPT numbering diverges after B068) | journey_map backdrop, camera not specified in code (B095.md) | wooden boat shares with boats and with wood (B102, kept) | sentence/paragraph/book directions; plant "a prompt is a direction too"; B100/B101/B103/B104 cut | ARC-15 | arc lock 00:33 (MEMORY); B095-B102.md; B097.1 ARC-15 order clash |
| unit-16 (old unit-20, boundary not discussed) | Same word, different direction: bank | B105–B107-ALT-b (5) ⏸ B106,B107,B107-ALT-a,B107-ALT-b ⚠ | CLK by narration (ChatGPT numbering diverges after B068) | stay inside the computer default (B105, TLDR 03:33); cut leaves for the river = defect | bank question; FORK-3 river bank / money bank | context changes a word's direction; "Imagine" opening rejected | ARC-16 | HADI_ARC ARC-16; ENDING 17:29; B105-B107.md; B107-ALT-a/b.md |
| unit-17 (old unit-21, boundary not discussed) | Attention, prediction, birth of transformers, teaser | B108–B109 (2) ⚠ | not in cut (cut ends B107) | continues inside the computer (no cut picture: cut ends at B107) | Section One teaser | attention space adjusts each word's direction; deeper passes; prediction; "birth of transformers"; teaser — split into callback/attention/prediction/close units when B107a-b, B108a-d, B109a-f are built | ARC-17..22 | END 17:29; ENDING_MAP_PROPOSAL.md; B108/B109.md |

## Open boundary questions
- RESOLVED by Hadi: Unit 3 = B021 s2–B036 s1 (incl. B035.1), Unit 4 = B036 s2–B048, Unit 5 = B049–B056 (incl. B049.1, B052.1, B053.1).
- RESOLVED: B048 is Unit 4's closing hinge (Hadi ~20:45).
- unit-01 note: ARC-1 says the opening has its own camera move, B001 frames are static (OPEN in VISION §10) — not changed here.
- unit-17 (old unit-21) holds two beats only until the ending beats (B107a–b, B108a–d, B109a–f) are built; then split into callback / attention / prediction / close.
- Cut ranges for unit-08 (old unit-12) onward need a narration-mapped CLK row.

plan_ready=no json_writes=0

## REVIEW-UNITS-DEF fwd0233 (2026-12-13 03:00 EST, row 6046, 4 workers)

Scope as written (unit-02..unit-21, 20 verdicts) is stale: UNITS.md:11
says 17 units now, old unit-11..21 renumbered to unit-07..17, and
UNITS.md:22-23 absorbed old unit-08/09 into unit-07. Verdicts below are
the 15 live labelled units (unit-02..09, unit-11..17), each cited to
its UNITS.md table line; cite authority is the Hadi lock/agreement
status and Sources column on that line, not ChatGPT assets-intake /
timeline.json / cut frames (not in hand this cycle — named, not
invented). 12 AGREE / 3 DISAGREE. Disagreements are table defects
(overlap / unstated boundary), proposed fixes inline; no boundary
above was edited by this review.

- unit-02 AGREE: B009 s2..B021 s1 "You guessed it right.", opens camera push from wide to overhead tray, closes held overhead tray; chip [8] widens to [8,-5] — cite UNITS.md:16 (AGREED Hadi 18:59; hold beats B017,B019,B020)
- unit-03 AGREE: B021 s2..B036 s1 (incl. B035.1), opens camera tilt/lift off the overhead view, closes canoe+kayak ellipse, arrows from centre on the plane — cite UNITS.md:17 (LOCKED Hadi 20:28 2026-12-12); cut-range gap 193.7s to ~256s vs unit-04 unexplained despite contiguous beats — cite UNITS.md:17, UNITS.md:18
- unit-04 AGREE: B036 s2..B048, opens after Unit 3 hinge "You guessed it again.", closes B048 camera steps inside the computer — cite UNITS.md:18 (boundary CONFIRMED Hadi 2026-12-12 ~20:45; transcript LOCKED 21:03)
- unit-05 AGREE: B049..B056 (incl. B049.1/B052.1/B053.1), opens after Unit 4 hinge "step inside the computer", closes B056 second photo pattern returns — cite UNITS.md:19 (boundary CONFIRMED Hadi 21:15; transcript LOCKED Hadi 22:25, v12, ALT only)
- unit-06 AGREE: B057..B065 (+B059.1), opens NEW look-back orbit 366.2-369.4 from side view, closes houseboat step from boatness tip isolated (B062, not last beat B065 — close text should name B065) — cite UNITS.md:20 (boundary CONFIRMED Hadi 23:29; transcript LOCKED 23:53 v3)
- unit-07 AGREE: B066..B079 (flipped order, incl. B081/B082), opens local map at tip of house arrow (B066), closes "Together, these directions make our concept space" (B079; no overlap with unit-08 B079.1) — cite UNITS.md:21 (boundary CONFIRMED + transcript LOCKED Hadi 2026-12-13 01:00 EST, Version A5)
- unit-08 DISAGREE (table as written, boundary itself locked): B079.1..B082.8, opens "Now add every concept we know" (B079.1), closes "What they share is English" (B082.8) — cite UNITS.md:24 (transcript LOCKED Hadi 2026-12-13 02:18 EST v10); B082.4 also claimed by stale unit-11 at UNITS.md:26, violating exactly-one-unit UNITS.md:3; proposed: keep B079.1..B082.8, strike B082.4 from unit-11
- unit-09 DISAGREE (boundary unstated): B083..(no last beat), opens/closes not stated — cite UNITS.md:25 (boundary IN DISCUSSION with Hadi 2026-12-13 02:18, proposal pending); proposed provisional B083..B086.4 only, pending Hadi lock, since unit-12 opens B086.5 at UNITS.md:27
- unit-11 DISAGREE: B082.4..B086.4, opens thin hundreds of thousands of arrows to a handful (B082.4), closes "keep the meaning, change the language: a text calculator" (B086.4) — cite UNITS.md:26 (boundary not discussed); overlaps unit-08 B082.4-B082.8 UNITS.md:24 and unit-09 opens B083 inside this range UNITS.md:25; proposed B083..B086.4 as unit-09, retiring unit-11
- unit-12 AGREE: B086.5..B094, opens "back in concept space", token space line (B086.5), closes "that's the calculator again" (B094) — cite UNITS.md:27 (boundary not discussed; no overlap)
- unit-13 AGREE: B094.1..B094.4, opens back to the ball, arrows get lengths back and burst (B094.1), closes "a real model uses one" origin honesty line (B094.4) — cite UNITS.md:28 (boundary not discussed; no overlap)
- unit-14 AGREE: B094.5..B094.10, opens camera leaves category ball for boat/boatness tip (B094.4 to B094.5 handoff), closes every ness arrow points one far way: quality of being (B094.10) — cite UNITS.md:29 (boundary not discussed; no overlap)
- unit-15 AGREE: B095..B102, opens journey_map backdrop, camera not specified in code (B095.md), closes wooden boat shares with boats and with wood (B102, kept) — cite UNITS.md:30 (old unit-19, boundary not discussed; B100/B101/B103/B104 cut per same line)
- unit-16 AGREE: B105..B107-ALT-b, opens stay inside the computer default (B105; cut leaving for river = defect), closes bank question, FORK-3 river bank / money bank — cite UNITS.md:31 (old unit-20, boundary not discussed)
- unit-17 AGREE: B108..B109, opens continues inside the computer (no cut picture: cut ends B107), closes Section One teaser — cite UNITS.md:32 (old unit-21, boundary not discussed; split when ending beats built, UNITS.md:38)
- absorbed note: old unit-08 (B071-B075.1) and old unit-09 (B076-B079) ABSORBED into unit-07 by Hadi lock 2026-12-13 01:00 EST — cite UNITS.md:22-23; no separate verdict owed

gaps_opened=3 (unit-08/11 B082.4 double-claim, unit-09 unstated
boundary, unit-03/04 cut-range gap) gaps_closed=0 json_writes=0
plan_ready=no. Exact question for Ravi/Hadi: retire unit-11 into
unit-09 (B083..B086.4 provisional) or keep both with B082.4 struck
from unit-11?

## REVIEW-UNITS-DEF rev0308 refresh (2026-12-13 03:30 EST, row 6046 FAIL fix)

Supersedes fwd0233 verdicts for unit-08/09/11/12 only (Hadi unit-09 lock
03:03 EST landed after fwd0233 03:00 verdicts); other fwd0233 verdicts stand.
Live scope now 14 units (unit-02..09, unit-12..17). Cite authority still
Hadi lock/Sources column, not ChatGPT assets-intake/timeline.json/cut frames
— rescope owed from Ravi, named not invented.

- unit-08 AGREE (refreshed): B079.1..B082.8, B082.4 claimed only here now — cite UNITS.md:24 (transcript LOCKED Hadi 02:18 v10); fwd0233 DISAGREE retired, double-claim resolved by unit-11 absorption UNITS.md:26
- unit-09 AGREE (refreshed): B083..B086.6, opens "Let's carry one idea out of English: boat" (B083), closes "Back in English..." (B086.6) — cite UNITS.md:25 (transcript LOCKED Hadi 03:03 v3); fwd0233 unstated-boundary DISAGREE retired
- unit-11 RETIRED: absorbed into unit-09 — cite UNITS.md:26; no verdict owed, fwd0233 DISAGREE retired
- unit-12 DISAGREE (refreshed, was AGREE no-overlap): B086.5 claimed by unit-09 UNITS.md:25 and opens unit-12 UNITS.md:27, violating exactly-one-unit UNITS.md:3; UNITS.md:26 says B086.5 rewritten in unit-09, token-space line moves to next unit — proposed: unit-12 owns B086.5 token-space line, unit-09 list drops B086.5 (keeps B086.6 close), ruling owed Hadi/Ravi
- unit-03/04 cut-range gap STANDS: 121.4-193.7 UNITS.md:17 vs ~256-330 UNITS.md:18, contiguous beats, unexplained — OPEN

gaps_opened=1 (B086.5 double-claim) gaps_closed=2 (B082.4 double-claim,
unit-09 unstated boundary, both by Hadi lock not by this review)
json_writes=0 plan_ready=no.
