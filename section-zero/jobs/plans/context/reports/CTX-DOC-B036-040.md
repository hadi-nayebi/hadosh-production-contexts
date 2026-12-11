# Report — CTX-DOC-B036-040 (row 2047)

- Job: CTX-DOC-B036-040 · collection B036–B040 · pass DOC · row 2047
- Start: 2026-12-11 14:03:55 EST · End: 2026-12-11 14:07:00 EST (real clock, TZ=America/New_York)
- Sources run: `python3 context/doc_comments.py` (33 comments total, Doc 1R4kEHMTSWb3mlEJ3_0LIwbmCt_YrkMTJOGH6EqW2yL0, cached doc_comments.json) filtered by beat words (galleon, mark, grid, speed, picture, pattern, vessel, map, line, perpendicular, camera); `plans/context/HADI_WALKTHROUGH_20261211-1352.md` (mandatory, B036–B070).

## What was added (8 new items, all under ## HADI, deduped)

1. **B036 — Doc quote NEW:** Hadi Nayebi, 2026-12-07T03:46:03Z, on "galleon name and its marker move": "The word sticker kinda covers the arrows so arrows growing and shrinking is not very visible." — src: doc_comments.py (Doc 1R4kEHMT…, comment 2026-12-07T03:46:03Z) — pass: CTX-DOC-B036-040.
2. **B036 — walkthrough step 1 NEW:** "the 2d grid that we had on the tray as a written thing it lifts up and it becomes like a neon form floating grid space above the table top" + "the window gets blurrier so that it shows the focus is on the top of the table" — src: hadi-chat 2026-12-11 13:52 — pass: CTX-DOC-B036-040.
3. **B037 — walkthrough steps 1+2 NEW:** step 1 grid lift (as B036) + "these two arrows that they were pointing the similar directions they start to differentiate one goes above one goes down based on the transcript" + "their marks in the on the tray stays the same as they move up and down in the speed" — src: hadi-chat 2026-12-11 13:52 — pass: CTX-DOC-B036-040.
4. **B038 — Doc quote NEW:** Hadi Nayebi, 2026-12-07T04:04:38Z, on "mark": "Mark does not have an clear visual entry and barely noticeable only if one looks, make it clear" — src: doc_comments.py (Doc 1R4kEHMT…, comment 2026-12-07T04:04:38Z) — pass: CTX-DOC-B036-040. This is the B038 narration word ("Its mark stays put").
5. **B038 — walkthrough step 2 NEW:** two arrows split / tray marks stay (as B037) — src: hadi-chat 2026-12-11 13:52 — pass: CTX-DOC-B036-040.
6. **B039 — walkthrough step 3 NEW:** "we add the new arrows we have 13 new arrows 13 new directions for all the different types of boats" — src: hadi-chat 2026-12-11 13:52 — pass: CTX-DOC-B036-040. Replaces the "none found" HADI line.
7. **B040 — walkthrough step 4 NEW:** "we take another picture of it" — src: hadi-chat 2026-12-11 13:52 — pass: CTX-DOC-B036-040. Replaces the "none found" HADI line.

## Duplicates (re-found, NOT re-added)
- Camera 2026-12-07T04:01:46Z ("very sloopy") + 2026-12-07T03:48:34Z ("camera move is perfect") — already in B036/B037/B038 HADI (CTX-H-B036-040).
- Grid 2026-12-07T04:03:26Z ("grid appears without any effect like a wave or ripple") — already in B037 HADI (CTX-C-B037-CTX).

## Out of range / unassigned (NOT added to B036–B040)
- 2026-12-07T03:54:42Z "On this map, similar directions give us a clue about size and history" (+ reply 03:55:56Z) — belongs to the B041+ similarity/map beats; for DOC-B041-045.
- 2026-12-07T04:36:47Z "With size, history, and speed…" recall question — B044/045 area; for DOC-B041-045.
- 2026-12-07T04:07:11Z Beat 043 cutter — out of collection.
- Single-word quotes with no assignable beat in this collection: 04:34:59Z "arrow" ("Word is better…"), 03:44:48Z "line" ("Line or numbers?"), 04:57:02Z "Here's" ("Look at the houseboat"), 04:39:33Z "Imagine" — left unassigned, do not guess; H2/DOC-B041-045 may place them via the Doc body.

## Gaps
- CLOSED (2): B039 HADI "none found" → walkthrough step 3 quoted; B040 HADI "none found" → walkthrough step 4 quoted.
- OPEN (new, B036 + B037 GAPS): walkthrough step 1 says the window gets blurrier as the grid rises — verify against cut frames (B036 242–245 s) whether the cut actually blurs the window; if not, it is a Hadi direction vs cut conflict for PLAN, not resolved here.
- No walkthrough-vs-cut/transcript conflict was found in this collection beyond that open verification. H2 (verbatim chat re-read of 10:14–10:21 / 02:27 / 11:04) remains pending — this DOC pass does not close it.

## Files actually changed
- `plans/context/reports/CTX-DOC-B036-040.md` (this report)
- `plans/context/B036.md` (2 HADI lines + 1 GAPS line)
- `plans/context/B037.md` (1 HADI line + 1 GAPS line)
- `plans/context/B038.md` (2 HADI lines)
- `plans/context/B039.md` (1 HADI line)
- `plans/context/B040.md` (1 HADI line)
- `plans/CTX_JOBLIST.md` (row 2047 RUNNING → done)
- No scene JSON, fragment, asset or branch touched. json_writes=0.

## Playbook defects
- None found in the DOC family text. Note: doc_comments.py keyword filter is the only way to place single-word Doc quotes; a beat-anchored comment export (quote → beat via final_script.json) would remove the unassignable-quote guesswork.

STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=2 duplicates=3 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Doc comment 2026-12-07T03:46:03Z ("galleon name and its marker move" / word sticker covers arrows) belongs to B036 — src: doc_comments.py full list, B036 narration "third number… perpendicular" + Doc visual note "Expand the galleon's bracket" (03:48:34Z, same beat).
2. Doc comment 2026-12-07T04:04:38Z ("mark" / "barely noticeable… make it clear") belongs to B038 — src: doc_comments.py full list, B038 narration "Watch the speedboat rise. Its mark stays put."
3. Walkthrough step 1 (grid lift + window blur) covers B036–B037 — src: hadi-chat 2026-12-11 13:52, HADI_WALKTHROUGH_20261211-1352.md step 1.
4. Walkthrough step 2 (two arrows split, tray marks stay) covers B037–B038 — src: hadi-chat 2026-12-11 13:52, step 2.
5. Walkthrough steps 3 (13 arrows) and 4 (second picture) cover B039 and B040 respectively — src: hadi-chat 2026-12-11 13:52, steps 3–4; B039 narration "What would our map look like if we gave every vessel a number for speed?", B040 narration "Let's keep a picture of this pattern, too."
