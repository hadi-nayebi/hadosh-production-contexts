# AUD-EDIT v1 — Ravi deep review r1 (2026-12-15, prep sprint)

Whole file read; deliverable checks run for real with planted inputs (below).

step 1: claim-first-commit-wins is right, but the input audio is not pinned by sha or kind (voice/music/sfx), so the same instance shape edits three different compartments interchangeably
step 2: "trim loop loudness-match; retake duration-delta flag" packs four operations with no targets: trim to what, loop how (bar-edit points), loudness-match to which value, delta threshold in seconds or percent — and looping a beat voice take is never wanted, so voice and music edits are conflated
step 3: seal plus remote readback is right, but readback never re-measures loudness/duration of the sealed file against the claim

deliverable 1: jobs.py check only proves changed files equal target_files and JSON pointers stay inside target_paths; audio never opened. planted-fail: ran it on {"loudness_lufs":0,"duration_delta_s":30,"delta_flag":false} — CHECK PASS exit 0; clipping loudness and an unflagged 30 s retake delta both pass
deliverable 2: hq_note check is bare test -f, proves existence only. planted-fail: empty submit note passes exit 0 (ran it); use test -s plus instance_id grep

standards: A2 (one continuous music track bar-edited, ducking under speech; pauses are JSON values — trim must not bake pause or ducking into a beat take) A4 (about -23 LUFS, peak -1 dBTP machine gate) A5 (found music at least 120 s so bar-editing covers without obvious loops) A6 (sfx at most 5 s) A10/A11 (found-source loudness range, no clipping) — step 2 cites none of these numbers
deps: ready_when "audio file" is prose, not a producing type; producers are AUD-VOICE-TAKE, AUD-MUSIC-FIND, AUD-SFX-FIND with different compartments and targets — ready_when must name which, per instance kind

Lenses:
- category: one type doing voice-trim + music-loop + sfx-loudness is three atomic jobs wearing one id; split by kind or make kind an instance field with per-kind steps/checks.
- video-agnostic: clean, but loudness/delta numbers must come from standards, not worker taste.
- compartment: declared beat, but music lives at video level and sfx at beat/unit (A2); compartment must follow the kind, or the type is beat-voice only and music edit is another type.
- information flow: declared PDF->assets; audio edit flows from a produced audio asset + standards, not the PDF.

verdict: change
change: split or parameterise by kind (voice|music|sfx) with per-kind compartment, steps and numeric targets from A2/A4/A5/A6/A10/A11
change: deliverable 1 check measures the sealed file: integrated loudness and true peak in standards range, duration vs claim, retake delta computed and flag required past a stated threshold; planted clipping/unflagged-delta input must exit nonzero
change: ready_when/inputs name the producing type per kind; source pins input sha; deliverable 2 test -s plus instance_id grep
