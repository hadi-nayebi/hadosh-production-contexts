# REVIEW-CTX-AUD-B081 — reviewer REVIEW-CTX-AUD-B081-RW (ravi) — 18:52–18:58
Worker CTX-AUD-B081 (row 2362, B081, AUD). Review block written first into jobs/ctx/2362.md (worker status done). Verdict: effective yes — 5/5 ok, 0 wrong.
1. Voice window 523.48–529.43 (silencedetect −35 dB d=0.2) — OK: silence 521.317–523.476 and 529.429–530.830 (cut 515–535 s).
2. Edge gaps 2.16 s before / 1.40 s after — OK: 2.158 s and 1.401 s.
3. 23 syllables over 4.71–4.84 s speech — OK (method-qualified): own count 7+6+10 = 23 (na-ture, hous-es, de-scribe). Speech-only 4.71–4.84 s holds with the worker's voice-band pauses; full-band silencedetect pauses total only 0.50 s → 5.46 s → 4.21 syl/s (below band). Whisper re-run (numpy array): Wood@523.14 … things.@528.86–529.26, Patrol@530.38 — matches.
4. final_script B081 start 560.66 → offset +37.18 s vs cut — OK: final_script.json:809 start 560.66, syl 23, src "cut"; 560.66 − 523.48 = 37.18 (cut is earlier by 37.18 s).
5. Group tags ~2 s after their words — OK: frames 525.0 labels fading, 525.8 gone; "Found in nature" faint 526.5 / full 527.8 (words end 524.90, ~2–3 s); "Things we make" full 528.5 (bricks 526.34, ~2 s); "Properties" faint 529.5 (size 527.16, ~2.3 s+). Minor: worker said labels "gone by 525.0" — they are fading at 525.0, gone by 525.8.
Not verified (left raw): levels/volumedetect, score, take, pulse-table rows.
playbook fix: AUD pace rows must name the pause method (voice-band vs full-band silencedetect) and give syl/s for both when they straddle the 4.8–5.4 band.
