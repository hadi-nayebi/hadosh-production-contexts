# B032 tails — exec2211-1213 (22:11 EST, row 28217 AUDIO-U03-B032-TAILS, dl22:35)

Defect-diff first, code-computed from plans/context/audio/onsets/B032.json (beat dur 11.233s,
217.41615->228.64915) + B033.json + TRANSCRIPT_LOCKED_ALL.md:49. Ravi voice (live target):
clip speech windows 01 0.153-2.873, 02 2.743-5.023, 03 5.519-7.839, 04 8.166-10.466,
05 10.511-11.831. Speech gaps: 01>02 -0.130 (OVERLAP), 02>03 +0.496, 03>04 +0.327, 04>05 +0.045.
Row premise 'silent tails only, no speech overlap, gaps 0.03-0.255, 05 runs 0.33 past' is
CONTRADICTED by the onset table: 01>02 speech overlaps 0.130s and 05 ends 11.831 = +0.598s
past beat end (not 0.33). Onsets are corrected estimates (method note), so ear/energy check
of the 01/02 boundary is required before any trim claim; do not trim blind.
Trim arithmetic (tail to speech+0.05): ends 2.923/5.073/7.889/10.516/11.881 vs next clip
starts 2.725/5.145/7.740/10.310/beat-end 11.233 => residual window overlaps
+0.198/-0.072/+0.149/+0.206/+0.648. Tail-trim alone CANNOT reach file-overlaps=0:
03/04/05 also need head-trim (silent heads 0.374/0.426/0.201; trim to speech-0.05 via
source_start, onsets unchanged), and 01>02 needs a shift or ear-verified onset correction
(02 head only 0.018, 01 lead only 0.153 — neither trim fixes -0.130 speech overlap).
05 fix: extend pause_after_s by >=0.648 (trim end 11.881 inside) — B033-01 Ravi speech
starts B033-local 1.206, so post-extension speech gap = 1.206-0.648 = 0.558s, no collision;
or shift B032 clips earlier as a block (cascade, recheck 01 lead).
Clone (hadi) for contrast, FINAL-RUN only: 03 carries extra 'Yes,' speech to 9.392
(overlap -1.249 into 04), 05 missing 'Yet,' ends 11.224 inside — clone defects, not staging targets.
NOT claimed: trim landed, validator 0, audio_layout pass, ear/FEEL pause floor (gaps
-0.130/0.496/0.327/0.045 all under 0.6 floor — approved-short or re-space decision owed).
No stage spool on Noema VM (hidden_files/stage absent, checked 22:14 EST): staging owner
ravi-stage dl22:40, live proof dl23:00. Next Execute serial: 25222 dl22:45, then 29932 on land (s139).
Check: grep exec2211-1213 plans/context/units/unit-03/b032_tails_exec2211.md plans/jobs/ctx/28217.md >=1 each AT POST-COMMIT HEAD (L-684).
