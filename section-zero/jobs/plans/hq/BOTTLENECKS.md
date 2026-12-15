# BOTTLENECKS — the living list (BOTTLENECK-LIST-1309)

## CORE PRINCIPLE — dependencies define bottlenecks, never order (Hadi 2026-12-14 13:16)

A row may be held **only if it CONSUMES a named input that does not exist yet, or that the pending answer would invalidate.** Never because of the order jobs were defined in, and never because of the build order ("audio first, then backgrounds"). Every held row names that input in front-matter **`depends_on:`** (a file, field, schema, row output or PDF stamp). If the pending item can only change something the row does not consume, or the later change is one atomic polish job, the hold is **coincidental = FAULT** and the row is released.
Example: LAYER-BG rows consume beat windows (they exist; placeholder length is fine) and approved PDF panels. They do NOT consume the final ear-approved take, so holding them on AUDIO-BASE-100 was coincidental.
`bottleneck_audit.py` flags **ORDER-ONLY** (a hold with no `depends_on`) and **ATOMIC-DEP** (`depends_on` names only an ATOMIC item) and `--release` releases them.


**Hadi 2026-12-14 13:04 / 13:09 / 13:13 (gist):** the test is not *who can check it* — it is **how many jobs depend on its answer**. A real hold is a source, anchor, reference or structure many jobs build on: unit PDF approvals at 80% and 99% (they feed every beat, row, asset and JSON value of the unit — Hadi being the bottleneck there is reasonable), the story/transcript lock, a compartment schema many layers build on, a beat window/length that doesn't exist yet. Anything fixed by ONE atomic job touching only itself is NOT a hold — whoever checks it, Hadi's ear or a machine: the final audio take of a beat (intonation, delivery → asset swap + minor timing polish), a take remake, pace, voice mode, a music/voice/SFX level (one JSON field), a clone-voice swap, an A/B pick. It gets its own parallel fix row (or waits at FINAL-RUN, even the last job before the YouTube upload, or returns as an A/B test) and never holds other rows. Placeholder audio of the right length — even silence — is enough to build on.

**The diagnostic question, asked of every hold before anything waits on it:**
> How many jobs depend on this answer, and if it changed at the very end, what is the fix?
> One job touching only this item → **ATOMIC**: its own parallel fix row, never holds anything; any row held on it is a FAULT and is released.
> Hadi's answer feeds many jobs → **SOURCE**: push it to him fast, at 80% and at 99%.
> Structure many jobs build on, that we own → **STRUCTURAL**: we fix it fast ourselves; older than 2 h → ESC row.
> Every hold justifies itself in the table below with its fan-out.

Tool: `python3 plans/context/bottleneck_audit.py` (exit 1 = FAULT: an ATOMIC blocker holds a row, a blocker is unclassified, a gate row is done while rows still hold, or a held row has no/an ATOMIC `depends_on`). `--write` refreshes the CURRENT table below, `--backfill` names `depends_on` from a row's real (SOURCE/STRUCTURAL) hold, `--release` releases atomic-held and order-only rows (other holds kept; the atomic item itself parks at FINAL-RUN), `--selftest` runs the planted cases. strategy.py runs it every TLDR and prints FAKE-GATE / UNCLASSIFIED-GATE / STALE-HOLD / ORDER-ONLY / SOURCE-GATE action lines; it also writes a `bottlenecks` block into STRATEGY.json and NUMBERS.json.

Classes: SOURCE · STRUCTURAL · ATOMIC · END (FINAL-RUN = home of atomic end jobs; holds nothing) · RETIRED (superseded work, waits on nothing).

<!-- REGISTRY -->
## Registry (one line per blocker key; a key the tool prints as UNCLASSIFIED is added here the same run, with its why)

| key | class | why (what depends on it) |
|---|---|---|
| `HADI-PDF-STAMP` | SOURCE | unit PDF visual stamp (80%) / approval (99%) feeds every beat, row, asset and JSON value of the unit; stamps go in STORY ORDER U6→U7→…→U14 (Hadi 2026-12-14 14:15) and unit N+1's PDF rows depend_on unit N's stamp because it consumes N's carry_out |
| `HADI-UNIT-BOUNDARY` | SOURCE | unit boundary decides which beats and jobs belong to which unit PDF |
| `JSON-COMPARTMENTS` | STRUCTURAL | compartment schema every layer builds on; live since 2026-12-13 18:25 v99 — a hold left on it is stale |
| `PLAN-READY` | STRUCTURAL | the beat's context plan that all of that beat's layer rows build from; we close the gap lines ourselves |
| `row:*` | STRUCTURAL | the predecessor layer this row builds on (background → assets → camera); stale once that row is done |
| `PICTURE-NODES` | STRUCTURAL | picture nodes the next layer builds on |
| `CAMERA-DECISION` | STRUCTURAL | where camera keys live (structure); Ravi decides it, never Hadi |
| `LIVE-PROMOTION` | STRUCTURAL | main's curated staging→live promotion (live_promote check + load_tree + frame check); only main pushes live, decided same hour, never a Hadi gate (20555, TLDR-1642) |
| `FROZEN-B041-B048` | STRUCTURAL | main's freeze/release decision on approved-unit rows; decided the same hour |
| `AUDIO-BASE-100` | ATOMIC | every audio defect (overlap, take, pace, ASR words, loudness, anchor, ear) is one fix row on one beat; all 195 beat windows already exist, so it holds nothing (Hadi 13:13) |
| `AUDIO-ATOMIC` | ATOMIC | take remake / pace / voice mode / level / density / caption CPS = one job on one beat |
| `HADI-EAR` | ATOMIC | ear / intonation / delivery verdict → one asset swap + timing polish, FINAL-RUN |
| `HADI-AB-PICK` | ATOMIC | A/B pick → default plays; the pick is one job any time, even last |
| `STAGING-BLOB` | ATOMIC | fetching a pristine staging copy is a tooling step inside the job, not a hold |
| `PLAN-FIRST` | SOURCE | Hadi 2026-12-14 23:35: nothing continues until the multi-day plan of nested atomic jobs is agreed; asset polish parked, PDFs fast with generated images, asset lines after PDF approval |
| `RECEIVER-PROOF` | STRUCTURAL | exact bytes must land in the receiver tree (sha-verified) before a verdict counts; sender-side claim is not delivery (59567) |
| `FINAL-RUN` | END | clone swap and deferred ear/pick jobs live here; holds nothing |
| `RETIRED-BEAT` | RETIRED | beat not in the locked transcript; row waits on nothing |
| `PIPELINE_V2` | RETIRED | parked when PIPELINE V2 replaced the old queue (Hadi 2026-12-13 07:09); waits on nothing |
<!-- /REGISTRY -->

<!-- CURRENT -->
## Current blockers — 2026-12-14 13:28 EST (bottleneck_audit.py --write; held rows 287, faults 0)

| blocker | class | fan-out | transitive | owner | age h | gate row | fault | action |
|---|---|---|---|---|---|---|---|---|
| `HADI-PDF-STAMP` | SOURCE | 29 | 29 | ravi | 23.7 | pending | - | push to Hadi at 80%/99% |
| `PIPELINE_V2` | RETIRED | 125 | 125 | ? | 30.2 | - | - | none |
| `RETIRED-BEAT` | RETIRED | 92 | 92 | ravi | 18.0 | parked | - | none |
| `PLAN-FIRST` | SOURCE | Hadi 2026-12-14 23:35: nothing continues until the multi-day plan of nested atomic jobs is agreed; asset polish parked, PDFs fast with generated images, asset lines after PDF approval |
| `RECEIVER-PROOF` | STRUCTURAL | exact bytes must land in the receiver tree (sha-verified) before a verdict counts; sender-side claim is not delivery (59567) |
| `FINAL-RUN` | END | 25 | 25 | hadi | 19.9 | parked | - | final run, holds nothing |
| `PLAN-READY` | STRUCTURAL | 20 | 20 | ? | 43.3 | - | - | we fix fast -> ESC row (>2 h) |
| `row:20955` | STRUCTURAL | 3 | 8 | ravi | 0.1 | parked | - | we fix fast |
| `row:3601` | STRUCTURAL | 5 | 7 | ravi | 0.2 | parked | - | we fix fast |
| `row:3373` | STRUCTURAL | 3 | 3 | ravi | 0.1 | pending | - | we fix fast |
| `row:3379` | STRUCTURAL | 3 | 3 | ravi | 0.2 | pending | - | we fix fast |
| `row:3607` | STRUCTURAL | 3 | 3 | ravi | 0.2 | parked | - | we fix fast |
| `row:3391` | STRUCTURAL | 2 | 2 | ravi | 0.2 | pending | - | we fix fast |
| `row:21595` | STRUCTURAL | 2 | 2 | ravi | 0.1 | parked | - | we fix fast |
| `row:3608` | STRUCTURAL | 2 | 2 | ravi | 0.2 | parked | - | we fix fast |
| `PICTURE-NODES` | STRUCTURAL | 2 | 2 | ? | 0.4 | - | - | we fix fast |
| `row:3421` | STRUCTURAL | 1 | 1 | ravi | 0.2 | pending | - | we fix fast |
| `row:3609` | STRUCTURAL | 1 | 1 | ravi | 0.2 | parked | - | we fix fast |
| `CAMERA-DECISION` | STRUCTURAL | 1 | 1 | ? | 45.4 | - | - | we fix fast -> ESC row (>2 h) |
| `row:3164` | STRUCTURAL | 1 | 1 | ravi | 45.4 | pending | - | we fix fast -> ESC row (>2 h) |
<!-- /CURRENT -->

## Release log
- 2026-12-14 13:18–13:23 BOTTLENECK-LIST-1309: before = 390 held · 34 blockers · faults incl. AUDIO-BASE-100 (128 rows), HADI-EAR 21, HADI-AB-PICK 16 (63 h), 5 stale row holds, 6 unnamed. TLDR-1312 released 31 (ALT-SELECT → FINAL-RUN etc.); this job released 33 more (AUDIO-BASE-100 dropped from 27 LAYER/BG/PIC rows still held by their real PDF/row input, 18812 STAGING-BLOB, 3285/6473/6900/6057/32924/39691 stale predecessor holds), settled 6 dead holds (7004 U1 approved, 8494 U5 approved, 8644/8654 no unit 20/21, 6037 B005 take live → retired; 27897 → pending), backfilled `depends_on` on 42 rows from their real holds. After = 285 held · 18 blockers · 0 faults (exit 0). ESC rows (STRUCTURAL > 2 h, lane dispatcher, dl 13:55): 51725 PLAN-READY (20 rows), 51765 B048 CAMERA-DECISION + row 3164.
