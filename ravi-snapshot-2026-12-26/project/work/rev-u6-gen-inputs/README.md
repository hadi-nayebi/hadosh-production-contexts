# REV-U6-GEN-INPUTS — verdict: shortcut (one must-fix)

Reviewed 2026-12-26 ~14:37–14:45 EST. Evidence `work/u6-gen-inputs/`
(README MF1–MF16, inventory/findings/retime/chunks/still JSON, table.csv,
scripts+logs). Reran inventory, findings, map, chunks, still, census, probe
under `render-slot/cpulock --job REV-U6-GEN-INPUTS -- nice -n 15`
(audioenv python): all rc 0, and inventory.json, findings.json, retime.json,
chunks.json, still.json, table.csv byte-identical to before (sha256 checked).

## MUST-FIX (redo scope is exactly this)

MF-REV1. Pause floor never measured; retime only cuts. `findings.py`
classifies every non-question gap `sentence/idea`, ceiling 1.5 s, minimum
gap 12 f, and never checks the researched floor (sentence 0.7–0.95 s).
Measured on its own voice track / `words-u6.json`:

- "limit." → "The" silence f48–59, 0.40 s (sentence pause, floor 0.70 s)
- "patrol." → "Where" silence f291–302, 0.40 s (sentence pause)
- "apart." (ends f1534) → "Where" (starts f1534): no pause at all
- "cluster." (ends f2193) → "The" (starts f2193): no pause at all

The last two are under the 12 f minimum, so they never even list. Unit 5's
reviewed retime raised every under-floor sentence gap to 0.70 s (17 inserts);
Unit 4's retime likewise added frames. Leaving these breaks Hadi's pause
rule (b) and feeds the build a wrong GEN length, chunk plan, table and
music end (c). Redo: measure every silence against floor and ceiling by
type (sentence / idea / question / mid-sentence n/a, as Unit 5), add
voice-only room-tone inserts for under-floor sentence gaps, then recompute
retime.json, table.csv, chunks.json, GEN length and MF15 music end, and
update the README numbers. Everything else below stands.

## Covered, no must-fix

- Inventory: 11267 = 10766 grid pieces + 1 camera + 500 items, all 500
  drawn, 173 families; collections sum to 500. Reference v5g named with its
  limit (v5g frames = v5b frames not proven; evaluated dump still owed to
  spec-fill, cost estimate labelled unchecked).
- 21 superseded jobs: all read `superseded` in jobs.json; census rerun
  "superseded 21 carried 20 dropped 1 unjudged 0". Each carried job's task
  text matches its MF (spot-checked all 21 task lines); RD-A07B10 dropped
  with reason (MF4 removes the leader rods; 9 leaders over ≤7 labels, under
  Hadi's many-label stage).
- Music: start sample 8257864; at 48 kHz that is 172.039 s, +2346 f =
  250.239 s, +2253 f GEN = 247.139 s, headroom 14.893 s in the 262.032 s
  recording — arithmetic verified. Clean bed, no chimes, one continuous
  run, in-point dependency on Unit 5 GEN length named. (End moves with
  MF-REV1 inserts; recompute in redo.)
- Story order: house fan 5.0–5.5 s early is MF3; home drawings 1.2 s early
  move with it. "Boatness" (introduced Unit 5) and axes (Z introduced
  Unit 4, word "axis" Unit 5) correctly not flagged for Unit 6. Grid local
  at O per Hadi Dec 24 (MF1/MF2), house grid at f2220 removed (first house
  grid is Unit 7's start), no LANGUAGE MODELS sign in computer space (MF16).
- Chunks: 22.47 / 20.57 / 16.50 / 15.57 s, contiguous 1–2253, each start
  in voice silence (chunks.py rerun). Boundaries recompute after MF-REV1.
- Retime cuts: 4 over-ceiling silences cut to 1.50 s from the middle,
  total 93 f; still.py shows picture moves in 3 of 4 windows, rule stated
  (voice moves, picture keeps speed under next line). Drum-pause conflict
  (Dec 23 keep vs Dec 24 ceiling) recorded, later rule applied, flagged
  for Hadi in the C2 draft.
- MF5–MF14 each change the build (label growth, pops, drums world-space
  with ≥8 px clearance, camera ≥25° off axis, facing constraints, 3D
  arrows, 1.5 px line floor, GN dashes, alpha-0 hiding). Probe 10/10
  hostile shapes refused by name.
- Hadi calls carry unit, frames and recommendation (light-sweep pops
  f1883–1927; drum pause).

## Archive (dropped, reasons in review-archive.jsonl)

- census.py prints the music line as constants instead of computing it;
  arithmetic verified here and nothing reads the print. Redo recomputes
  the end anyway.
- Question ceiling written 1.65 s vs researched ~1.6 s; both actual
  question gaps are ≤1.60 s, so nothing in the build changes.
