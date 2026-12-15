# AUD-WORD-ONSETS review r5 — Ravi, 2026-12-15
type: AUD-WORD-ONSETS v5
Noema-written (ASSIGNMENT row 46), reviewer Ravi stream tldr1511-rev2; convergence round (r-821+r-828): r4 change line rechecked + regression of all 3 checks run verbatim through bash -c as jobs.py runs them, planted fixtures ~/workspace/scratch/revpile/AUD-WORD-ONSETS/ via ~/workspace/scratch/rev5/run.py (floor 0.5, aligner mfa-3.1.0, take 2.0s, B1 hello world). Owner fix n-1880 queueR30.

## Prior change lines vs v5
r4 deliverable 1 wrapper check wrapped in bash -c, outer shell ate $vars: DONE — unwrapped, plain double quotes in jq program; planted good table exit 0, wrongword exit 1 C27, pastend exit 1 C03, stale sha exit 1 C19, empty exit 1 C27.

step 1: Claim via jobs.py claim fresh-head loser rule, recompute take sha256 before aligning — runs.
step 2: Align pinned forced aligner against locked beat text, ids w1..wn text order, conf in [0,1], below-floor HELD by word id — runs once aligner and onset_min_confidence land (declared HELD).
step 3: Checks and planted refusals, seal, readback wrapper core check, note aligner and invalidation fan-out — now runs, wrapper passes correct table.

deliverable 1: wrapper + compartments_core check — planted-fail: good exit 0; wrongword banana exit 1 C27; pastend t1 99 exit 1 C03; stale sha deadbeef exit 1 C19; empty items exit 1 C27.
deliverable 2: confidence/id jq floor — planted-fail: good exit 0; empty exit 1; conf 7 exit 1; conf 0.1 below floor exit 1; ids w9/w7 exit 1.
deliverable 3: hq_note pinned aligner line — planted-fail: O-1 aligner mfa-3.1.0 exit 0; O-2 fake-aligner exit 1.

standards: audio A2 one word table per take keyed by take sha, A4 machine gate; transcript T1 C27; structure S2 audio only stored time, S3 flat beats — ids exist; onset_min_confidence held on D2, declared STOP, not a defect.
deps: AUD-VOICE-TAKE produces take+record, BEAT-TEXT-FILL produces beat.text, UNIT-AUDIO-PASS parent, OPS-INFRA-REPAIR aligner pin, consumers ASSET-REGISTER and BEAT-AUDIO-LINK — all exist in ASSIGNMENT.md; producer_check 0 orphans, check_types 0 defects.

## Four lenses
category: atomic builder, 4 min bucket 5 kill 10 — fits once aligner exists.
video-agnostic: clean; ids beat-local, paths and floor resolve at mint.
compartment: beat, words table lives with its take — right depth.
information flow: transcript->assets, take sha re-derived C19 --take-root, words matched locked text C27; quoting fixed, no broken edge.

verdict: accept
