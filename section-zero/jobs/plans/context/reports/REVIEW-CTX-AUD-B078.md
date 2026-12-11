# REVIEW-CTX-AUD-B078 — reviewing CTX-AUD-B078 (B078 AUD, ARC-10) — ravi — 18:46–18:51
Block written first (jobs/ctx/2359.md, provisional = report counts); verification agrees → no amendment.
VERDICTS (src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4 unless noted):
1. Speech window 501.05–506.35 — OK. silencedetect −35 dB d=0.2 from 495: silences 499.889–501.047, 502.940–503.144, 504.740–505.048, 506.346–507.659.
2. Pace 24 syl / 4.79 s = 5.01 — OK. Own count: "Size and age can have di-rec-tions too" 9 + "So can lo-ca-tion, or speed, the third num-ber we gave each boat" 15 = 24. 5.30 − 0.204 − 0.308 = 4.79 s → 5.01 syl/s, inside 4.8–5.4.
3. final_script B078 start 532.49 → offset −31.44 s — OK. plans/.sz_jobs_base/jobs/P062-full-video/final_script.json:763–771 (start 532.49, syl 24, src "cut"); 501.05 − 532.49 = −31.44.
4. "size" label first visible 505.0 s — OK. Frames 504.5 (no size label), 505.0 (faint "size"), 505.5 (clear), 506.0 (faint "age" appears); no location/speed labels.
5. Narration = final_script line, not grounded "Boat names the vessel…" — OK. faster-whisper base.en on 500–508 s: "Size and age can have directions too, so can location, or speed, the third number we gave each boat."
Not re-verified (left raw): levels (volumedetect), take, pulse-table rows.
Note: worker's whisper word stamp "Size"@500.70 precedes silence end 501.05 — whisper base timestamps run ~0.35 s early; pulse times derived from them should be re-anchored to silencedetect/onset detection before PLAN.
verified_ok 5, verified_wrong 0. effective yes.
playbook fix: AUD playbook — pulse onsets must come from an onset/energy detector on the cut, not faster-whisper word stamps (≈0.35 s early here), and the final_script→cut offset is measured per beat (−31.44 at B078, not a constant −25).
