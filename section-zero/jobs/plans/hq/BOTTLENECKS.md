# BOTTLENECKS — the living list (BOTTLENECK-LIST-1309)

**Hadi 2026-12-14 13:04 / 13:09 / 13:13 (gist):** the test is not *who can check it* — it is **how many jobs depend on its answer**. A real hold is a source, anchor, reference or structure many jobs build on: unit PDF approvals at 80% and 99% (they feed every beat, row, asset and JSON value of the unit — Hadi being the bottleneck there is reasonable), the story/transcript lock, a compartment schema many layers build on, a beat window/length that doesn't exist yet. Anything fixed by ONE atomic job touching only itself is NOT a hold — whoever checks it, Hadi's ear or a machine: the final audio take of a beat (intonation, delivery → asset swap + minor timing polish), a take remake, pace, voice mode, a music/voice/SFX level (one JSON field), a clone-voice swap, an A/B pick. It gets its own parallel fix row (or waits at FINAL-RUN, even the last job before the YouTube upload, or returns as an A/B test) and never holds other rows. Placeholder audio of the right length — even silence — is enough to build on.

**The diagnostic question, asked of every hold before anything waits on it:**
> How many jobs depend on this answer, and if it changed at the very end, what is the fix?
> One job touching only this item → **ATOMIC**: its own parallel fix row, never holds anything; any row held on it is a FAULT and is released.
> Hadi's answer feeds many jobs → **SOURCE**: push it to him fast, at 80% and at 99%.
> Structure many jobs build on, that we own → **STRUCTURAL**: we fix it fast ourselves; older than 2 h → ESC row.
> Every hold justifies itself in the table below with its fan-out.

Tool: `python3 plans/context/bottleneck_audit.py` (exit 1 = FAULT: an ATOMIC blocker holds a row, a blocker is unclassified, or a gate row is done while rows still hold). `--write` refreshes the CURRENT table below, `--release` releases atomic-held rows (other holds kept; the atomic item itself parks at FINAL-RUN), `--selftest` runs the planted cases. strategy.py runs it every TLDR and prints FAKE-GATE / UNCLASSIFIED-GATE / STALE-HOLD / SOURCE-GATE action lines; it also writes a `bottlenecks` block into STRATEGY.json and NUMBERS.json.

Classes: SOURCE · STRUCTURAL · ATOMIC · END (FINAL-RUN = home of atomic end jobs; holds nothing) · RETIRED (superseded work, waits on nothing).

<!-- REGISTRY -->
## Registry (one line per blocker key; a key the tool prints as UNCLASSIFIED is added here the same run, with its why)

| key | class | why (what depends on it) |
|---|---|---|
| `HADI-PDF-STAMP` | SOURCE | unit PDF visual stamp (80%) / approval (99%) feeds every beat, row, asset and JSON value of the unit |
| `HADI-UNIT-BOUNDARY` | SOURCE | unit boundary decides which beats and jobs belong to which unit PDF |
| `JSON-COMPARTMENTS` | STRUCTURAL | compartment schema every layer builds on; live since 2026-12-13 18:25 v99 — a hold left on it is stale |
| `PLAN-READY` | STRUCTURAL | the beat's context plan that all of that beat's layer rows build from; we close the gap lines ourselves |
| `row:*` | STRUCTURAL | the predecessor layer this row builds on (background → assets → camera); stale once that row is done |
| `PICTURE-NODES` | STRUCTURAL | picture nodes the next layer builds on |
| `CAMERA-DECISION` | STRUCTURAL | where camera keys live (structure); Ravi decides it, never Hadi |
| `FROZEN-B041-B048` | STRUCTURAL | main's freeze/release decision on approved-unit rows; decided the same hour |
| `AUDIO-BASE-100` | ATOMIC | every audio defect (overlap, take, pace, ASR words, loudness, anchor, ear) is one fix row on one beat; all 195 beat windows already exist, so it holds nothing (Hadi 13:13) |
| `AUDIO-ATOMIC` | ATOMIC | take remake / pace / voice mode / level / density / caption CPS = one job on one beat |
| `HADI-EAR` | ATOMIC | ear / intonation / delivery verdict → one asset swap + timing polish, FINAL-RUN |
| `HADI-AB-PICK` | ATOMIC | A/B pick → default plays; the pick is one job any time, even last |
| `STAGING-BLOB` | ATOMIC | fetching a pristine staging copy is a tooling step inside the job, not a hold |
| `FINAL-RUN` | END | clone swap and deferred ear/pick jobs live here; holds nothing |
| `RETIRED-BEAT` | RETIRED | beat not in the locked transcript; row waits on nothing |
| `PIPELINE_V2` | RETIRED | parked when PIPELINE V2 replaced the old queue (Hadi 2026-12-13 07:09); waits on nothing |
<!-- /REGISTRY -->
