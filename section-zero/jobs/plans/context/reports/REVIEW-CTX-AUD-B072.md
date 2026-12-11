# REVIEW-CTX-AUD-B072 — review of CTX-AUD-B072 (B072, AUD, ARC-9) — ravi — 18:45–18:50
Verdict: effective yes · verified_ok 5 · verified_wrong 0 · json_writes 0 · plan_ready no

1. Voice 460.36→467.42 s — OK. silencedetect −35 dB d=0.2 on review-cut-2e35928.mp4 458–476 s: silence_end 460.362, pauses 461.168–461.478 (0.309) and 463.467–463.908 (0.441), silence_start 467.415.
2. Pace 34 syl / 6.31 s = 5.39 — OK. My own count: "From this dis-tance, the in-di-vid-u-al homes al-most o-ver-lap" = 16; "We can trace their shared di-rec-tion back to the same o-ri-gin as the boats" = 18 → 34. Speech = 7.053 − 0.309 − 0.441 = 6.30 s → 5.39–5.40 syl/s (top edge of 4.8–5.4 band). Note final_script says syl 35 — its count is 1 high.
3. Pulse word times — OK. Independent faster-whisper base.en rerun (460–468 s clip): homes 461.86, direction 464.84, origin 466.12, boats 466.94 (worker: 461.88/≈464.93/466.12/466.92; all within ±0.03 s except the stress-estimated "direction"). Whisper stamps are ±~0.15 s; pulse times should be re-keyed on stressed-syllable onsets before PLAN.
4. On-screen objects — OK. Frame 461.9 s: tight cream/yellow arrow bundle with "house" label (homes on screen). Frame 466.9 s: origin dot lower-left, yellow "house" arrow up, blue/yellow, pink/white and green arrow bundles to the right with "boatness" label (origin + boats on screen).
5. final_script.json B072 start 486.19 → −25.83 s vs cut — OK. plans/.sz_jobs_base/jobs/P062-full-video/final_script.json (id B072: start 486.19, "est>cut", syl 35, speech 7.5, dur 8.3); 486.19 − 460.36 = 25.83.

playbook fix: AUD playbook should require syllables counted by hand per word (final_script "syl" over-counts B072 by 1) and pulses keyed to stressed-syllable onset, not whisper word start.
