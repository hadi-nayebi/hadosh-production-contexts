# CLOCK — measured cut times B036–B050 (CLK-ALL, 2026-12-11 12:06:51–12:08:58 EST)
Method: cut audio 230–312 s from review-cut-2e35928.mp4 → faster-whisper base.en (offline, word timestamps), **+0.10 s offset applied** to every ASR time. Cut start = first word onset of the beat's line, cut end = last word end. Raw words: plans/jobs/CLK-ALL/words.json. Film times: live branch muse/section-zero-polish b036-040.json beats[] and audio_runs.audio-8 (voice runs). final_clock = assets-intake/review/final_clock.json (key = our beat number for B036–B050, matched by spec line text); spec = review/spec.json beats.

| beat | cut start | cut end | method (ASR word) | film start (beat / voice run) | film−cut (beat / voice) | final_clock start (Δ vs cut) | spec start (Δ vs cut) | note |
|---|---|---|---|---|---|---|---|---|
| B036 | ~~238.48~~ **238.58** [CLOCKFIX 2648] | 243.16 | "You" 238.38 → "tray." end 243.06 | 250.635 / 250.733 | 12.16 / 12.25 | 238.000 (−0.48) | 234.640 (−3.84) | cut wording "You guessed it, we need…" (no "again") |
| B037 | ~~244.04~~ **244.31** [CLOCKFIX 2648] | 249.82 | "Let" 243.94 → "below." 249.72 | 258.122 / 258.372 | 14.08 / 14.33 | 243.867 (−0.17) | 240.500 (−3.54) | |
| B038 | ~~250.64~~ **250.81** [CLOCKFIX 2648] | 259.06 | "Watch" 250.54 → "tray." 258.96 | 264.205 / 264.455 | 13.57 / 13.82 | 250.733 (+0.09) | 247.380 (−3.26) | |
| B039 | ~~260.14~~ **260.31** [CLOCKFIX 2648] | 263.76 | "What" 260.04 → "speed?" 263.66 | 273.217 / 273.467 | 13.08 / 13.33 | 259.933 (−0.21) | 256.560 (−3.58) | |
| B040 | ~~264.60~~ **264.90** [CLOCKFIX 2648] | 266.50 | "Let's" 264.50 → "too." 266.40; flash 265.133 | — (held) | — | 264.867 (+0.27) | 261.500 (−3.10) | "picture" 265.34; flash = picture −0.21 (ChatGPT rule −0.12) |
| B041 | 267.66 | 270.24 | "Which" 267.56 → "way." 270.14 | — | — | 267.667 (+0.01) | 264.300 (−3.36) | |
| B042 | 271.54 | 273.46 | "Look" 271.44 → "cutter," 273.36 | — | — | 271.833 (+0.29) | 268.467 (−3.07) | |
| B043 | 274.06 | 280.26 | "this" 273.96 → "speed," 280.16 | — | — | 274.067 (+0.01) | 270.700 (−3.36) | |
| B044 | 280.74 | 284.02 | "but" 280.64 → "up?" 283.92 | — | — | 280.933 (+0.19) | 277.567 (−3.17) | |
| B045 | 284.94 | 290.74 | "Move" 284.84 → "changes." 290.64 | — | — | 285.167 (+0.23) | 281.800 (−3.14) | |
| B046 | 291.76 | 294.62 | "To" 291.66 → "number." 294.52 | — | — | 291.633 (−0.13) | 288.267 (−3.49) | |
| B047 | 295.46 | 300.10 | "Where" 295.36 → "three." 300.00 | — | — | 295.433 (−0.03) | 292.067 (−3.39) | |
| B048 | 300.96 | 303.98 | "Let's" 300.86 → "way." 303.88 | — | — | 300.900 (−0.06) | 297.533 (−3.43) | camera move onset 301.07 (W-B048) |
| B049 | 307.68 (CLK-ALL) / 307.90 (CLK-2) | 315.40 | "Remember" 307.58 / 307.80 → "direction." end 315.30 (CLK-2) | — | — | 307.933 (+0.25 / +0.03) | 304.567 (−3.11) | start differs 0.22 s between runs (segment-initial word); no black frame at 314.2: mean luma 68→67→63 (314.5)→49 (315.0), a gradual darkening |
| B050 | 317.62 | 323.60 | "Then" mean 317.63 (CLK-2 317.62, CLK-R-B050 runs 317.60/317.66) → "it." end 323.60 (both runs, CLK-2 323.60) | — | — | 317.633 (+0.01) | 314.267 (−3.35) | B051 "Those" mean 324.90 = final_clock "51" 324.900 |

**CLOCKFIX 2648 (CTX-CLOCKFIX-B036-B040, 2026-12-11 19:23 EST) — B036–B040 cut starts corrected to measured 10 ms level scans** (review-cut-2e35928.mp4, 16 kHz mono RMS per 10 ms, speech > −35 dB, −40 dB cross-check). Old ASR starts (struck in the table) were 0.10–0.30 s early (segment-initial whisper onsets, see Caveats). Measured: B036 238.58 (this job: −35 dB 238.58 / −40 dB 238.57; same as rv-9658aad8 waveform note above); B037 244.31 (context/reports/REVIEW-CTX-AUD-B037-PASTE.md claim 1); B038 250.81 (REVIEW-CTX-AUD-B038.md claim 1); B039 260.31 (REVIEW-CTX-AUD-B039.md claim 1); B040 264.90 (REVIEW-CTX-AUD-B040.md claim 1 + REVIEW-CTX-AUD-B039.md claim 4). Cut END, film and film−cut columns are NOT re-measured here (film−cut by voice now: B037 14.13 per REVIEW-CTX-AUD-B037-PASTE, B038 13.72 per REVIEW-CTX-P-B038). Space3d clock: space `points` and `camera` keys are FILM time (no `clock` key on spaces.b036), not node time — see context/reports/CTX-CLOCKFIX-B036-B040.md.

Cross-check vs ChatGPT workshop takes (ending-cues.json take start + first word + 264.20): search 267.77 vs 267.66 (+0.11); cutter 274.26 vs 274.06 (+0.20); moves 285.32 vs 284.94 (+0.38); fourth 291.76 vs 291.76 (0.00); perpendicular 295.64 vs 295.46 (+0.18); entry 301.27 vs 300.96 (+0.31).

- **Which ChatGPT clock tracks the cut:** final_clock.json, within ±0.5 s on every beat B036–B049 (it marks the beat window incl. lead-in, so small ± is expected). spec.json / HANDOFF are **3.1–3.8 s early on EVERY beat from B036**, not only from B041 — never use them for cut time.
- **Drift:** film−cut is not constant. By voice: 12.25 (B036) → 14.33 (B037) → 13.82 (B038) → 13.33 (B039). The 10.43 offset (picture match) ≠ the voice offset (~12.2–14.3), i.e. our picture events are ~1.8–3.9 s earlier relative to our voice than the cut's are — every B036–B039 event must be timed per beat against its own voice, never with one global offset.
- **Caveats:** whisper onsets of segment-initial words can be ~0.1–0.4 s early (workshop-take cross-check is +0.0…+0.38 later); film voice runs are Ravi placeholder takes whose leading silence is unmeasured, so film−cut by voice is ±0.3 s; B049 end and B050 not measured (outside 230–312 window).

**CLK-R-B050 (2026-12-11 12:56:55–12:59 EST):** fresh independent re-verification of the B050 clock. Cut audio 313–328 s and 314–328 s (second run, shifted window) → faster-whisper base.en, +0.10 s. Raw words: plans/jobs/CLK-R-B050/words.json and words2.json. "Then" 317.60 / 317.66 (mean 317.63), "it." end 323.60 both runs, "Those" 324.88 / 324.92 (mean 324.90). CLK-2: "Then" 317.62, "it." 323.60, "Those" 324.90. All three agree within 0.04 s. Measured 317.62 stands; no CLOCK.md number changed. final_clock "50" start 317.633 = mean of the two fresh runs to 0.00 s; spec "50" start 314.267 is −3.35 s (spec is early, as on every B036–B050 beat).

> reviewed 12:12 rv-9658aad8: words.json matches claims (You 238.38, Let 243.94, Which 267.56, To 291.66); waveform onsets cut 238.58 (B036, ASR 238.48: within 0.1) and 267.68 (B041, ASR 267.66) confirm; spec B036 234.64 (−3.84) ok; fourth take 27.427+0.13+264.20=291.76 ok. Status: checked.

**CLK-2 (2026-12-11 12:10:47–12:11:44 EST):** cut audio 304–332 s → faster-whisper base.en (whisper-venv, audio as an array), +0.10 s. Raw words: plans/jobs/CLK-2/words.json (times there already include +0.10). Wording matches final_script B049/B050 word for word. final_clock tracks the cut within +0.03 s (B049 end/B050 start), +0.01 (B050), 0.00 (B051 start).

> reviewed CLK-2 5/5 (rv-c9ef56ab 12:14): words.json, final_clock 50/51, spec 50, luma 314.2=67.5/315.0=49.1 re-measured. Note: 'it.' is stored 323.38–323.60 (end already +0.10).

> verified REVIEW-CTX-CLOCKFIX-B036-B040-RW 19:27: B036 238.58 re-measured (10 ms RMS, 16 kHz, −35 dB 238.58 / −40 dB 238.57, quiet ≤−47 dB 237.80–238.55); B037–B040 values taken from AUD reviews, not re-scanned here. checked.
