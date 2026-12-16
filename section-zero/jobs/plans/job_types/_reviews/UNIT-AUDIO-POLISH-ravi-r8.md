# UNIT-AUDIO-POLISH review r8 — Ravi, 2026-12-15
type: UNIT-AUDIO-POLISH v7
Noema-written, reviewer Ravi stream tldr1922f. Round N+1 re-check of the r7 lines plus full deliverable regression, run verbatim from the v7 front matter in ~/workspace/scratch/tldr1922f/ (before b1 lead 0.1 tail 0.2, after lead 0.4, bounds 0.05..1.0). Owner resp7 assessed both r7 problems minor (r7-1 L3xI2=6, r7-2 L1xI2=2) and parked them for the next bump; v7 landed both fixes in that bump anyway (tolerance compare fabs<0.001 on before/after/gap_s, exact record key set), so both close by agreement below with the fix proven by the planted runs.

step 1: Claim fresh-head first-commit-wins, claimed_by/at committed before any pause tuning begins.
step 2: Read picture onsets from onset_record and current lead_s/tail_s per beat from before_file at source_sha.
step 3: Tune only audio.lead_s/audio.tail_s inside the audio-standard bounds; missing bound means HELD, never invent.
step 4: Write pause_record entries with before/after lead+tail sums, gap_s and exact picture_event; machine gap proof, reviewer listen sample.
step 5: Seal final commit, remote readback of target files, one-line inbox submit note.

deliverable 1: pause_only strip-compare jq — good input (b1 lead 0.1->0.4, rest identical) exit 0; planted-fail: word change exit 1, lead 2.0 above hi exit 1, unchanged pauses exit 1.
deliverable 2: pause_record typed jq, exact key set, tolerance sums, beat set equals changed set, picture_event exact collected membership — good rounded record before 0.3 for 0.1+0.2 with exact keys exit 0, "fade" exit 0; planted-fail: before off by 0.01 exit 1, gap_s off by 0.01 exit 1, junk extra field exit 1, nonsense "a" exit 1, "lead_s" exit 1, unchanged-only b2 record exit 1, duplicate b1 exit 1, empty exit 1.
deliverable 3: hq_note container_checks note plus result words gate — good note (instance named, eight-word result) exit 0; planted-fail: result: x exit 1.

standards: audio A2 pauses are JSON values, A4 ear checks never a gate, A12 pause_after_range_s (lead_s/tail_s bounds pause_min_s/pause_max_s held as instance fill, §2 HELD named); structure S1 every decision in JSON, S2 audio the only stored time. standards_groups [structure, audio] matches.
deps: UNIT-STAMP80, BEAT-CHOREO-ADD, BEAT-VISUAL-ADD DONE at shas produce the ready inputs (stamped unit, choreo/visual onsets); UNIT-FINAL100 consumes the polished unit.

## Four lenses
category: atomic builder json bucket 10, one unit pause pass; fields, bounds and record shape named, fits the category.
video-agnostic: beat/pause/onset tokens generic, bounds are instance-fill standards tokens, no video names or numbers in the type.
compartment: unit correct; pauses are beat-level audio fields inside the unit, onsets read from same-unit choreo/visual outputs.
information flow: ops is the right label for timing polish inside JSON; onset_record -> lead_s/tail_s -> pause_record flow named in steps 2-4, and the record proof at the end of that flow now tolerates rounded sums while refusing wrong sums and unknown fields.

verdict: accept
r7-1: agree — owner minor, and fixed in v7 anyway: rounded before 0.3 against 0.1+0.2 passes the tolerance compare exit 0, before off by 0.01 refused exit 1 (planted runs above)
r7-2: agree — owner minor, and fixed in v7 anyway: exact-keys record passes exit 0, junk extra field refused exit 1 (planted runs above)
