# UNIT-AUDIO-POLISH deep review r4 — Ravi, 2026-12-15
type: UNIT-AUDIO-POLISH v4 (Noema) · method: r-821 convergence — r3 change lines re-checked only, plus regression of every deliverable check run verbatim on planted files (scratch tldr1449-audiopolish; bounds lo=0.1 hi=1.0; before b1 lead_s 0.2 tail_s 0.3, b2 lead_s 0.2 tail_s 0.2)

## r3 change lines vs v4
1. Diff scope narrows to named pause fields, word-change plant refuses — FIXED. Deliverable 1 is now a strip-compare: lead_s/tail_s deleted from every beat, whole documents must then be equal, beat id order equal, every lead_s/tail_s numeric inside [pause_min_s,pause_max_s], at least one pause actually changed. Plants: good lead 0.2->0.5 exit 0; word changed exit 1; clip changed exit 1; visual event changed exit 1; lead 2.0 above hi exit 1; no pause change exit 1; lead as string exit 1.
2. pause_record typed values tied to diff; listen proof machine/reviewer, never Hadi ear gate — PARTLY FIXED, one defect remains (below). Typed/tied part now real: beat must exist exactly once in before and after, before/after must equal the lead+tail sums, gap_s must equal after-before within 0.001, after inside [2*lo,2*hi], picture_event a non-empty string present in that beat. Plants: good record exit 0; r3 null/banana record exit 1; wrong before exit 1; wrong gap exit 1; nonexistent beat exit 1; absent picture_event exit 1; empty array exit 1. Listen proof: output and step 4 name machine gap proof plus reviewer listen sample, Hadi ear never a gate — fixed. Remaining: the record need not cover the changed beats at all. Plant: after_good changes b1 only, record covers only unchanged b2 (before 0.4 after 0.4 gap_s 0.0 picture_event fade) — exit 0. Plant: both b1 and b2 changed, record covers b1 only — exit 0. Plant: picture_event "lead_s" (a field name, not a picture event) — exit 0, because presence is a substring test over the beat JSON. The §2 prose says HELD on a gap-recompute checker (plan job), but ready_when/do_not_pick_when do not carry that gate and no probe command exists, so an instance can mint CLAIMABLE and seal on this check alone; step 4 and §4 claim the record is tied to the diff, and a record omitting every changed beat is not.
3. Step 2 executable with onset source named; info_flow corrected; note words gate — FIXED. Step 2 reads onsets from onset_record (BEAT-CHOREO-ADD/BEAT-VISUAL-ADD outputs at sha) and current pauses from before_file via git show source_sha; info_flow is now ops; deliverable 3 adds a five-plus-word result gate (plants below).

step 1: Claim fresh-head first-commit-wins, claimed_by/at committed before any pause work begins.
step 2: Read picture onsets from onset_record and current lead_s/tail_s per beat from before_file at source_sha.
step 3: Tune only audio.lead_s/audio.tail_s inside the audio-standard bounds; missing bound means HELD, never invent a value.
step 4: Write pause_record entries with before/after lead+tail sums, gap_s, picture_event; machine gap proof, reviewer listen sample.
step 5: Seal final commit, remote readback of target files, one-line inbox submit note.

deliverable 1: pause_only strip-compare jq — good input (b1 lead 0.2->0.5, rest identical) exit 0; planted-fail: word change exit 1, clip change exit 1, visual change exit 1, lead 2.0 out of bounds exit 1, unchanged pauses exit 1, string lead exit 1.
deliverable 2: pause_record typed jq tied to before/after sums — good record (b1 0.5->0.8 gap 0.3 arrow-in) exit 0; planted-fail: null/banana exit 1, wrong before exit 1, wrong gap exit 1, nonexistent beat exit 1, absent picture_event exit 1, empty array exit 1; but record covering only unchanged b2 while b1 changed exit 0, partial coverage of two changed beats exit 0, picture_event "lead_s" exit 0.
deliverable 3: hq_note container_checks note plus result words gate — good note (instance named, nine-word result) exit 0; planted-fail: result: x exit 1; instance mismatch exit 1.

standards: audio A2 pauses are JSON values, A4 ear checks never a gate, A12 pause_after_range_s (lead_s/tail_s bounds pause_min_s/pause_max_s not yet in standards; §2 HELD plus SCHEMA-CHANGE alias alignment named); structure S1 every decision in JSON, S2 audio the only stored time. standards_groups [structure, audio] matches.
deps: UNIT-STAMP80, BEAT-CHOREO-ADD, BEAT-VISUAL-ADD DONE at shas produce the ready inputs (stamped unit, choreo/visual onsets); UNIT-FINAL100 consumes the polished unit.

## Four lenses
category: atomic builder json bucket 10, one unit pause pass; fields, bounds and record shape now named, fits the category.
video-agnostic: beat/pause/onset tokens generic, bounds are instance-fill standards tokens, no video names or numbers in the type.
compartment: unit correct; pauses are beat-level audio fields inside the unit, onsets read from same-unit choreo/visual outputs.
information flow: ops is the right label for timing polish inside JSON; onset_record -> lead_s/tail_s -> pause_record flow is named in steps 2-4.

verdict: change
change: deliverable 2 must prove the record covers exactly the beats whose lead_s/tail_s changed (record beat set equals changed-beat set; unchanged-only and partial-coverage plants above refuse) and picture_event matches a visual/choreo event value on that beat, not any substring ("lead_s" plant refuses) — or move the §2 HELD-on-gap-checker into ready_when/do_not_pick_when with a runnable probe so the type cannot mint CLAIMABLE until that checker lands
