# REVIEW-SKEL-FIX-B094f-WORDS (row 5638) — review of row 5407, 2026-12-12 00:23-00:25 EST
Verdict: effective yes. verified_ok 5, verified_wrong 0, new_facts 3, duplicates 0, gaps_closed 1, playbook_defects 1 (no SKEL-FIX playbook), json_writes 1.
Selection: second-newest slot; newest 5323 left, 5404/5573 already claimed by other reviewers, so next available 5407 claimed (review block written first).
Independent checks (local only, zero GitHub, scratch plans/work/review-b094fwords/):
1. Own ASR faster-whisper small.en int8 cpu_threads=1: old pristine2 B094f_ravi.wav (blob 460bcac3) "nest" p=0.867; new mirror2 take "Take Boat Away and the Ness part is left. Move that part to House, House Ness." Ness p=0.486, House Ness split = tokenisation. Script (fragment narration + context/B094f.md): "Take boat away, and the ness part is left. Move that part to house: houseness."
2. Pace own silencedetect -35 dB d=0.05: new net 3.325 s, 17 syl hand-count = 5.11 syl/s in band 4.8-5.4 (old 3.507 s = 4.85); -40 dB disclosed 4.57. Loudness -20.85 LUFS, TP -1.47 dB, 4.477958 s, 48 kHz s24 mono, sha256 6636c007bc19574060a2cc1bb043ee9ad081d1f5e081781bf30e0d0df072e460.
3. JSON diff pristine2 vs mirror2: only b094e-094j.json + B094f_ravi.wav differ; exactly 4 leaves (asset note, asset sha256, voice-b094f end 694.785792->694.875958 = 690.398+4.477958, why). Pristine fragment blob faf9ea45 matches claimed base.
4. validate.out SUMMARY: 0 errors, 48 warnings, 124 beats.
5. Landing: stage state.json rem B094f_ravi.wav = 28de26e78d63b98f8b76e3f017ee47257b22111e = mirror2 new-take blob; fragment rem 547d55f1 (moved off faf9ea45). Enqueue 1797052875612 drained/landed.
FIX-2155: >=1 new sourced fact closes named gap (ness heard as nest) — new take + ASR Ness + in-band pace. Ear/phone owed at VERIFY. No -R redo.
