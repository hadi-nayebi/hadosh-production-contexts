# Unit 3 · Ravi v2 — QA (picture + sound)
- Frames: v1 4,084 / v2 4,084 — no shift. Mean luma v1 172.700 vs v2 172.688 (Δ 0.012 levels, yuv420p assembly, no RGB round-trip).
- Per-update pixel check vs v1 render (full res, logs/seg_check.json): changes only where intended —
  W3 glow orig 1515–1525; W4b heads 2914–2943; W5 flash now 2987–2993 (old 2973–2979 flash gone), photo pop-on 2994–3007, identical to v1 again from 3008; W2b shimmer 3971–3982. Every other frame at the codec noise floor (mean 0.69, ≤11 px over 12 levels). Segment first/last frames taken from v1 → seams clean.
- Whole-video diff v1→v2 (160×90): only differing run is the moved photo moment (v2 2946–2987); max elsewhere 0.587 (accents are thin lines, below that scale; proven at full res above). New large frame-to-frame steps only at the moved flash (v2 2967–2973) — expected, no blink elsewhere.
- Code checks per worker (items/*/verify*): no existing F-curve changed except W5's +14 f shift on 5 photo objects; no overshoot/blink on any new channel; apply scripts re-runnable.
- verify_print.py: hardcodes the old capture frame 2972; W5 kept the packed photo (nothing moves 2944→2986, texture hash unchanged) and the inset pixels match v1 from 3008 on.
- Sound (J7b, clean music, QA-audio.json + QA-shutter.json):
  - Shutter sync PASS: audible onset 5.7 f after flash start (out 2964 → 2969.7), identical to the Cut 13 relation; flash peak/"keep" 2970. Matched filter finds the shutter at the exact placed sample; v1's wrong-spot shutter (2911) gone (score 0.016 vs 0.054); clean recording contains no shutter anywhere (max 0.031).
  - Music one run PASS: bed = clean recording × volume envelope (× 1 s crossfade in the first second), max error 1.0 LSB of 24-bit over every sample. No sound effect in the music.
  - Loudness PASS: −14.5 LUFS, true peak −1.8 dBTP (MP4 measured again: −14.5 LUFS).
  - Clicks: two adjacent samples flagged at 98.983 s — inside the shutter sample itself (its own attack, step 0.27 at gain 0.346); not a defect.
  - Voice unchanged from v1 (1 LSB).
  - Music level every 0.5 s: no stretch ≥1 s below −55 dB anywhere in the unit (3 isolated 0.5 s blocks at −55…−56 dB, the music's own phrase ends). Joins: 2→3 PASS (min −52.7 dB), 3→4 seamless PASS (min −45.3 dB).
  - Standalone file note: the first second contains the crossfade from Unit 2's music, so the file sounds exactly as it will in the film.

## Contrast fix QA (Dec 23 2026 ~06:25 EST) — contrast-fix/qa_contrast.json
- Accent contrast vs cream (WCAG, median accent pixels, measured in the delivered mp4): glow peak 3.55:1 (min over glow 3.55); arrowheads 3.6:1 at peak; shimmer 3.87:1 (brightest 10 % ≥3.3). All ≥3:1 PASS (was 1.28 / 2.0 / 0.99).
- Timing (output frames, word → measured): glow peak 1509 on "direction." 1508 (+1); arrowhead ramp starts 2894 on "both" 2893 (+1); shimmer peak 3933 mid-arrow on "perpendicular" 3932 (+1). PASS ±1.
- Source map vs previous v2 (assemble.json): only output frames 1499–1525, 2886–2929, 3915–3949 take new renders. Decoded picture elsewhere: max frame-difference ≤55 levels on a handful of pixels, mean ≤0.6 (x264 re-encode noise; same as v1→v2). PASS.
- Sound: audio stream md5 identical to the previous v2 (0b4c4453…); 4,084 frames, 136.13 s, 26.0 MB. PASS.
- Flag (taste, Hadi): shimmer is now faint (ΔE ≈10 from the resting arrow) — the cream tray caps how bright a glint can go and stay ≥3:1. Options: keep faint, or drop it.
- Flag (Hadi confirms): arrowhead colour deep honey #B16D19 instead of kit honey.
- Flag: C1 glow / C2 heads are less contrasty than the arrow at rest (9.7, 5.9) though ≥3:1; the alternative (a halo drawn around the shape) needs extra geometry in this renderer — not built.

## C3b shimmer QA (Dec 23 2026 ~06:47 EST) — contrast-fix/C3b/contrast.json, psnr.txt
- Visible by eye at phone size (640 px wide): PASS (strip C3b row 4).
- Contrast: bead rim vs cream 8.4:1 (≥3:1 PASS); hot core vs rim 8.8:1 (reads as light on the arrow).
- Timing: bead mid-arrow at scene 3976 = output 3932 = "perpendicular" (±0); tail at 3970, tip 3982, arrowhead light peak 3978 unchanged.
- Picture: only output frames 3929–3936 differ from previous v2 (MSE > 2); max MSE elsewhere 0.27. 4,084 frames, 136.13 s.
- Sound: audio stream byte-identical to previous v2 (sha256 match).
