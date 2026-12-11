# REVIEW-CTX-AUD-B073 — review of CTX-AUD-B073 (B073 AUD, ARC-9) — ravi — 18:49–18:53
Block written first (provisional = report counts), then verified; verification agrees → no amendment. Result: 5 ok / 0 wrong, effective yes.
1. ok — silencedetect −35 dB d=0.2 on cut 458–490 s: silence end 468.734, inner silences 470.378–470.751 and 472.087–472.479, silence 473.689–476.252 (B072 gap 467.42→468.73 = 1.32 s; B074 at 476.25). src: review-cut-2e35928.mp4
2. ok — pace: own syllable count 26 (The·house·boat·point·ed·us·to·ward·homes 9; The·cut·ter·has·a·dif·fer·ent·pur·pose 10; Where·does·the·cut·ter's·step·point 7); speech 4.96 − 0.765 pauses = 4.195 s → 6.20 syl/s, above 4.8–5.4 (still 5.96 with 25 syl). final_script "syl": 28 is an overcount. src: own count + silencedetect
3. ok — pulses: faster-whisper base.en (numpy input) on cut 466–478 s: houseboat@468.76, homes@469.86, cutter@470.78, 2nd cutter@472.78, step@472.94 → pulses 468.74 / 469.84 / 470.76 / 472.92, all ≥0.5 s apart. src: review-cut-2e35928.mp4
4. ok — frames: 469.0 yellow "house" arrow + "boatness" label, blue step at white tip; 471.0 labels gone, two blue steps from tip; 473.0 reframed, blue steps pointing up. src: ffmpeg -ss 469/471/473
5. ok — final_script.json id B073 start 494.49, src "cut" (lines 703–711) → +25.76 s vs cut 468.73; VOICE_BATCH_arc-v4.md grep B073 = 0. src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json
Note: whisper puts "The"@468.64, ~0.09 s before silencedetect end — within whisper's ±0.15 s; t0 = 468.73 stands.
playbook fix: AUD line in playbooks/CTX.md should say "measure clock from cut audio always; final_script `src: cut` and `syl` fields are untrustworthy (B071–B073 ≈ −25.3..−25.8 s; B073 syl 28 vs counted 26)".
