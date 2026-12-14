---
id: SHARED-COLD-PRODUCER-TEST
row: 23870
family: REVIEW
beat: ALL
status: done-unreviewed
claimed_by: noema-reviews
sublane: reviews
updated: "2026-12-13 21:28 EST"
---
# Cold-producer test rev2118-1213 (row 23870, dl21:40, r-409 approved pack, head cf63211d)
Method: read only DELIVERABLE_CONTRACT.md 4999B/44L, VISUAL_REQUIREMENTS.md 10742B/115L,
FEEL_AND_PACING.md 4129B/51L at head cf63211d. Each question answered from pack alone,
partial, or filed as pack gap. External producers invitation only, never assigned; 23910 not started.
Private-id grep over 3 docs: no HQ/n-/r-/GAPCLOSE/lane ids; only team names Ravi/Noema
DELIVERABLE_CONTRACT L40 (provenance, Ravi/Hadi decide if names stay).

## Questions
1. What artifact do I hand over? ANSWERED contract A: video-as-code three-way split
   compiler (zero film logic) + declarative JSON + assets/, edit rule, capture rule.
2. Beat IDs/order and narration text? PARTIAL B1/B2 rules clear (point IDs, locked word-for-word)
   but TRANSCRIPT_LOCKED_ALL.md/README weakest-parts links not in fetched set, existence unverified here.
3. Timing model and pause floor? ANSWERED B3/B4 beat compartments, no absolute seconds;
   FEEL pause floor 0.6 target 0.8-1.0, speech pace 4.8-5.4 syl/s, no time-stretch.
4. How many arrows/labels? ANSWERED VISUAL 13 per local space, labels 13 early 5-8 later,
   narration never says thirteen, bending near local origin.
5. Computer-space entry/exit? ANSWERED enter once, Units 5-13 inside, Unit 14 workshop return.
6. Silent-beat lengths/actions? PARTIAL action table complete (B049.1..B095 ranges);
   exact lengths deferred to TIMING_REFERENCE.md, not fetched/verified here.
7. Which props must exist? ANSWERED named boats/houses/materials + continuity + kept
   photographs B033->B049, B040->B056 must be recognisably same.
8. Knobs picture? ANSWERED B101.2 knobs on borrowing links, thickness/brightness/dial,
   never coefficients/weights/layers, bridge from Units 9/11 equations.
9. Phantom origins? PARTIAL mechanism+rules+designer mandate clear; ref/phantom_origins.png
   link not verified in fetched set.
10. Assets/capture/schema? ANSWERED manifest SHA-256 B5, deterministic capture B6,
    variants rejoin B7, provenance B8, schema freedom L0 vs optional L1.
11. Voice identity: who may voice it, clone rule? GAP: 3 docs give pace/no-stretch only,
    no voice-identity or clone prohibition. A cold producer could clone and still pass L0 text.
12. Captions: size/CPS? GAP: legibility floor is contrast 4.5:1 + phone 412px only;
    no caption CPS/cap-height floor in these docs.
13. Emphasis/music/SFX? ANSWERED pulse scale-only peak before stressed syllable,
    no generic SFX except shutter B033/B040, music ducked on bar lines (recommended).

## Score
answered=8 partial=3 gap=2 of 13. Pack is producer-usable for architecture/visual/feel;
gaps 11/12 are the two that could silently produce a wrong-feeling version.
Correction jobs proposed to Ravi (not minted by Reviews): add voice-identity/clone line
and caption floor to FEEL_AND_PACING, verify 4 linked files exist in pack tree.
Check: grep rev2118-1213 plans/context/reports/SHARED-COLD-PRODUCER-TEST.md plans/jobs/ctx/23870.md plans/manifesto/20261213-22.md >=1 each AT POST-COMMIT HEAD.
