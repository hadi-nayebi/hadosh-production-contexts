# UNIT-AUDIO-POLISH review r7 — Ravi, 2026-12-15
type: UNIT-AUDIO-POLISH v6
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v6 file this round; steps, deliverable regression and lenses below are carried from r6 (same version v6, type unchanged since).

step 1: Claim fresh-head first-commit-wins, claimed_by/at committed before any pause tuning begins.
step 2: Read picture onsets from onset_record and current lead_s/tail_s per beat from before_file at source_sha.
step 3: Tune only audio.lead_s/audio.tail_s inside the audio-standard bounds; missing bound means HELD, never invent.
step 4: Write pause_record entries with before/after lead+tail sums, gap_s and exact picture_event; machine gap proof, reviewer listen sample.
step 5: Seal final commit, remote readback of target files, one-line inbox submit note.

deliverable 1: pause_only strip-compare jq — good input (b1 lead 0.2->0.5, rest identical) exit 0; planted-fail: word change exit 1, lead 2.0 above hi exit 1, unchanged pauses exit 1.
deliverable 2: pause_record typed jq, beat set equals changed set, picture_event exact collected membership — good "arrow-in" exit 0, "fade" exit 0; planted-fail: nonsense "a" exit 1, "lead_s" exit 1, unchanged-only b2 record exit 1, partial coverage exit 1, wrong gap exit 1, empty exit 1.
deliverable 3: hq_note container_checks note plus result words gate — good note (instance named, nine-word result) exit 0; planted-fail: result: x exit 1.

standards: audio A2 pauses are JSON values, A4 ear checks never a gate, A12 pause_after_range_s (lead_s/tail_s bounds pause_min_s/pause_max_s held as instance fill, §2 HELD named); structure S1 every decision in JSON, S2 audio the only stored time. standards_groups [structure, audio] matches.
deps: UNIT-STAMP80, BEAT-CHOREO-ADD, BEAT-VISUAL-ADD DONE at shas produce the ready inputs (stamped unit, choreo/visual onsets); UNIT-FINAL100 consumes the polished unit.

## Four lenses
category: atomic builder json bucket 10, one unit pause pass; fields, bounds and record shape named, fits the category.
video-agnostic: beat/pause/onset tokens generic, bounds are instance-fill standards tokens, no video names or numbers in the type.
compartment: unit correct; pauses are beat-level audio fields inside the unit, onsets read from same-unit choreo/visual outputs.
information flow: ops is the right label for timing polish inside JSON; onset_record -> lead_s/tail_s -> pause_record flow named in steps 2-4, and the picture_event proof at the end of that flow now accepts exact values and refuses substrings.

verdict: problems
problem: (1) pause_record compares before/after sums with exact float equality: an honest record writing the rounded 0.3 for 0.1+0.2 is refused (false fail) | planted: bash /home/hatch/workspace/scratch/cleanup-1858/plants/ap_rounded.sh exit 1
problem: (2) pause_record accepts unknown extra fields on a record (planted 'junk':1 passes) | planted: bash /home/hatch/workspace/scratch/cleanup-1858/plants/ap_extra.sh exit 0
