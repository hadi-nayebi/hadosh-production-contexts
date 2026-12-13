# Unit 4 desc check — UPDFCTX-U04-2143 (row 9758), 2026-12-12 21:45 EST
Checker: ravi-ctxrev (did not build desc/PDF). Sources read: TRANSCRIPT_LOCKED.md (Hadi lock 21:03),
desc_noema_v1.json, panels_v1.json, groundtruth/v1/INDEX.csv + groundtruth/words.json,
context/CLOCK.md:51-88, unit-04.json, unit-05/{TRANSCRIPT_v3.md,desc_noema_v1.json,unit-05.json}.
No scene JSON/assets/live touched; no PDF rebuilt; no desc edited (defects below are merge-spec, not mechanical-safe).

## Gate scripts as run (both units)
- `transcript_check.py unit-04` → exit 1 `missing desc`; same unit-05. Cause: gate globs `desc_v*.json`;
  both units only have `desc_noema_v1.json` (U4 also `panels_v1.json`, schema without `text`). The gate
  therefore checks NOTHING on either unit — a green-looking absence, not coverage.
- `consolidation_check.py unit-04|unit-05` → exit 1, uncaught FileNotFoundError `consolidation.json`
  (neither unit has one). No score exists to quote for U4/U5; do not invent one.

## Unit 4 measured counts
- Locked transcript: 13 beats (B036s2–B048), 22 sentences, 180 words.
- desc_noema_v1: 13 panels (1/beat), keepout empty 0/13 (2 entries each), moves empty 0/13
  (104–187 chars), balloons 1/panel (max-2 rule ok), but text = CLOCK first/last-word fragments
  on 12/13 panels (`text_source: clock-fragment`); only P1/B036 carries a full locked sentence.
  Sentence coverage: 1/22. Its own transcript_status admits this (transcript file was 0 bytes at her path).
- panels_v1.json (newer, builder): 18 panels, exact locked text in balloons, ≤2 balloons/panel,
  hinge-in P1 "You guessed it again." + B036s2 P2, audio_owed=true on P2/P6/P13 (B036/B038/B044
  locked edits not yet in staging take). Sentence coverage 22/22 + hinge. BUT no keepout, no moves,
  no `text` field → invisible to transcript_check and incomplete as a desc.
- groundtruth/v1: 18 frames p01–p18 matching panels_v1 panel/beat/frame_t exactly (INDEX.csv).

## Exact dropped/mismatched lines (desc_noema_v1 vs locked; 21 of 22 sentences absent)
P2 B037 "Let … below." — missing all 3: reference-speed / speedboat above / houseboat below.
P3 B038 "Watch … tray." — missing all 3: rise / mark stays put / speed without touching size or history.
P4 B039 "What … speed?" — missing the 1 question (every vessel a number for speed).
P5 B040 "Let's … too." — missing "Let's keep a picture of this pattern, too."
P6 B041 "Which … way." — missing "Which two arrows still point almost the same way?"
P7 B042 "Look … cutter," — missing "Look at the houseboat and the cutter." (also comma vs locked period)
P8 B043 "this … speed," — missing both (patrols coast; close in size/history/speed).
P9 B044 "but … up?" — missing both (designed to be a home; where does that PURPOSE show up — the locked EDIT word is in the fragment's blind spot).
P10 B045 "Move … changes." — missing all 3 (size / history / lift=speed).
P11 B046 "To … number." — missing "To give purpose a direction of its own, we'd need a fourth number."
P12 B047 "Where … three." — missing both (where could arrow go; no direction left perpendicular to all three).
P13 B048 "Let's … way." — missing "Let's step inside the computer and look at our map another way."
P1 B036 exact match. No orphan invented lines in desc (fragments only) — honest, but unusable as balloons.

## Moves semantics that contradict the locked lines (builder must rewrite, not copy)
P4/B039 moves: "speed posed as candidate the current three numbers may not capture" — wrong: speed IS
the third number since B036; B039 asks the map with every vessel numbered. P8/B043 moves: "cutter moved
by its speed" — locked beat is closeness in 3 numbers, no move. P9/B044 moves: "boats regroup by
purpose" — locked beat only asks where purpose shows up; regrouping pre-empts B046. P12/B047 moves:
"fourth direction shown perpendicular" — locked point is it CANNOT be drawn in the room. P2/P3/P10 moves
are generic ("boats move") vs locked specifics (below-tray houseboat; mark stays put; lift=speed).

## Clock evidence status — TWO clocks, no ONE_CLOCK for Unit 4
- desc_noema t0/t1/frame_t = CUT clock (CLOCK.md:56-68): B036 238.58 → B048 ends 303.98; frame_t=t1-0.25.
  B036 window is whole beat incl. hinge s1; s2 sub-window absent (desc note admits).
- panels_v1 + groundtruth = FILM/staging clock: P1 250.30 → P18 ends 314.52, frame_t = end-0.25
  (P8/B040 exception: 278.60 animation peak, flash 278.62). words.json ASR (268 words, 248.0–335.98)
  backs film times and still speaks PRE-lock wording at B036/B038/B044 (audio_owed).
- Offset film-cut is NOT constant (CLOCK.md:77: voice 12.25→14.33→13.82→13.33 B036–B039); merging
  desc times into panels by a global shift would misplace events by up to ~2 s. No
  units/unit-04/groundtruth/ONE_CLOCK.md exists (Unit 1 has one). Status: clock evidence EXISTS
  (CLOCK cut + ASR film) but is split across two files/clocks with no per-line reconciliation.

## Merge spec for builder (exact; this row deliberately did not edit Noema's desc)
1. Create `desc_v2.json` (gate-visible name) from panels_v1.json 18 panels: keep panel/beat/balloons/
   balloon_text/t0/t1/frame_t/frame/audio_owed; add `text` = balloons joined; note hinge on P1.
2. Port keepout from desc_noema_v1 by beat, splitting for split beats: B036→P1/P2, B037→P3/P4,
   B038→P5/P6, B043→P11/P12, B044→P13 (both balloons), B045→P14/P15, B047→P17; singles map 1:1.
3. Rewrite moves for P7(B039)/P11-12(B043)/P13(B044)/P17(B047) per contradictions above; sharpen
   P3-P6/P14-15 to locked specifics. Other moves may port.
4. Add `clock: "film/staging"` + cut window per beat from CLOCK.md:56-68 as separate fields; write
   groundtruth/ONE_CLOCK.md reconciling per line (screen vs cut, non-constant offset).
5. Then transcript_check.py must exit 0 (22 sentences/18 panels) before any PDF score is quoted;
   consolidation.json still owed before consolidation_check can run at all.

## Unit 5 (check only — TRANSCRIPT_v3 awaiting Hadi, NOT locked; unit-05.json still says v1/8 beats)
- v3: 12 beats (B049,B049a,B050,B051,B052,B052a,B053,B053a,B054,B055,B055a,B056), 32 sentences, 280 words.
  Note v3 is a markdown table — transcript_check's `B0NN  text` regex parses 0 sentences from it.
- desc_noema_v1: 8 panels B049–B056 (pre-v3), keepout empty 0/8, visual_move empty 0/8, no times/frames.
- No panel for new beats B049a (lift arrows), B052a (far origin reveal), B053a (bend/straight),
  B055a (boatness setup) = 4/12 beats, 13/32 sentences uncovered by construction.
- Mismatches on shared beats: P1/B049 splits/merges sentences + "the word" vs v3 "each word", B049a absent;
  P2/B050 exact; P3/B051 both desc sentences orphan vs v3 (tip-of-arrow / differs / what makes them boats);
  P4/B052 both orphan ("this time there's room…/move shared starting point back" = v1 reveal, superseded
  by v3 glimpse-then-far-origin order); P5/B053 reworded; P6/B054 "arrowheads" vs v3 "tips";
  P7/B055 adds orphan "a word you rarely hear" (exactly the setup Hadi rejected 21:31–21:35; v3 moves it
  to B055a richer); P8/B056 "second workshop photograph" vs v3 "second photograph".
- Verdict: desc is a v1 artifact; rebuild after Hadi rules on v3 — do not patch toward an unlocked text.
  unit-05.json transcript_status/file/beats are stale vs v3 (mechanical, but builder/Hadi-gated: left alone).

## Curiosity
PROPOSED row added to context/B040.md (snapshot payoff): B040 is Unit 4's weakest landing — one
1.9 s beat whose whole job is to be remembered at B049/B056, yet desc P5/panels P8 treat it as a
flash, not a keepsake the viewer can recognise later. Question for Noema/main: should the B040 print
visibly carry the same border/crop as the B049 photograph so the callback reads as the same object?
