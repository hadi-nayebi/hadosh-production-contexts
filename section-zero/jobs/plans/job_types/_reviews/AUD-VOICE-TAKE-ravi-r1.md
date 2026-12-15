# AUD-VOICE-TAKE v1 — Ravi deep review r1 (2026-12-15, prep sprint)

Whole file read; deliverable checks run for real with planted inputs (below).

step 1: claim-first-commit-wins is right, but scope beat is never tied to a beat id in instance_fill, so two takes for different beats are indistinguishable at pickup
step 2: "generate/record take; duration; voice identity check Ravi-only zero" — "zero" is undefined, no TTS tool/voice_id named, no text source cited (which transcript sha, which beat text), no loudness/peak/silence machine check, no file format or path convention
step 3: seal plus remote readback is right, but readback never recomputes the take sha or re-measures duration against the sealed claim

deliverable 1: jobs.py check only proves changed files equal target_files and JSON pointers stay inside target_paths; the audio file itself is never opened. planted-fail: ran it on {"duration":0,"voice_id":"clone-hadi","sha":"deadbeef","loudness_lufs":-60} — CHECK PASS exit 0; zero-duration clone-voice silent take submits as success, and a non-JSON audio target is skipped entirely by the checker
deliverable 2: hq_note check is bare test -f, proves existence only. planted-fail: empty submit note passes exit 0 (ran it); use test -s plus instance_id grep

standards: A1 (Ravi TTS only until final run, clone swaps 1-for-1 — voice_id must be checked against the Ravi voice, clone refused now) A2 (one take per beat, pauses are JSON values — take must not bake in leading/trailing pause) A4 (machine checks gate: provenance, about -23 LUFS, peak -1 dBTP; ear never a gate) A8 (real signal, silence refused) — none of these is in step 2 or the check; standards_groups [audio] also misses transcript T1 (locked text: take speaks exactly the beat's locked words)
deps: ready_when "transcript locked" is prose, not a producing type; the beat text producer is BEAT-TEXT-FILL and the consumer BEAT-AUDIO-LINK expects "voice take + word onsets registered" via ASSET-REGISTER — ready_when/inputs must name BEAT-TEXT-FILL (and transcript lock state) machine-readably so producer_check covers it

Lenses:
- category: atomic builder, beat compartment — right shape; but output claims "voice_id verified" that no check performs.
- video-agnostic: "Ravi-only" is a person name in a type that must stay video-agnostic; the voice identity belongs in standards (A1) injected at pickup, not hardcoded in step 2.
- compartment: beat is right; duration/sha belong with the take in the beat compartment, pauses stay JSON values (A2), never baked into audio.
- information flow: declared PDF->assets, but a voice take flows from transcript text, not the PDF; declare transcript flow so pickup injects locked beat text + audio standards.

verdict: change
change: deliverable 1 check opens the take: duration > 0 and matches claim, sha256 recomputed equals claim, voice_id equals standards voice (clone refused pre-final-run), loudness/peak/silence per A4/A8; planted zero-duration clone take must exit nonzero
change: step 2 names text source (beat id + transcript sha), TTS tool, format/path convention, and forbids baked pauses (A2); remove hardcoded name, cite A1
change: ready_when/inputs name BEAT-TEXT-FILL; standards_groups add transcript; info_flow transcript-based; deliverable 2 test -s plus instance_id grep
