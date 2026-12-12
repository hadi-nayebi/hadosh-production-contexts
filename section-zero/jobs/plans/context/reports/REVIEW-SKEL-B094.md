# REVIEW-SKEL-B094 — row 3492, batch b093-094d, claimed sz-next e2180bc
start 00:42 end 00:44 EST 2026-12-12 (row 5726). Exact-template block written FIRST in jobs/ctx/3492.md, then local verification only. Zero GitHub. Scratch work/review-b094/.
Verdict: effective yes (tool-visible: B094 unit/take/caption blobs in staging at claimed e2180bc3), verified_ok 4, verified_wrong 2, new_facts 2, duplicates 0, gaps_closed 0. No -R: skeleton change is tool-visible and landed, so effective yes despite pace/gap defects; remedy is existing SKEL-FIX-B094 row 5353 with corrected premise. Open: ear/phone check owed (VERIFY-SKEL-b093-094d).
1. OK staging: state.json rem (head 06ed8e65) frag 48f613f7 / wav ba4a1e49 / png 25b7ddfe == work/alt-wt blobs; push_log batch sha = claimed, validator 0 errors.
2. OK unit B094 657.859-663.235 U07 ARC-12 narration verbatim, skeleton.job SKEL-B094, contiguous B093/B094a.
3. OK audio ravi-b094 sha256 a41e16e8 == wav, clip [658.109,663.034792]=4.925792 s, 48k mono 24-bit, gain 0.891, mean -20.4/max -2.0 dB, ravi only.
4. OK caption skel-cap-b094 sha256 c412707c == B094.png 1280x720, viewed verbatim on black, node [655.725667,661.101667]=film-2.133333.
5. OK ASR faster-whisper tiny.en int8 cpu_threads=1: 15/15 words verbatim.
6. WRONG pace hand 24 syl, -35 dBFS d=0.05 silences 0.835, net 4.091 s = 5.87 syl/s above 4.8-5.4. Reverses REALCHECK 4.79 premise of SKEL-FIX-B094 row 5353 — slower take needed; row corrected.
7. WRONG gap-in 0.901 s (+0.251 vs 0.650, >0.8); gap-out 0.606 s (-0.044) in band.
playbook fix: none; pace method (all-silence vs >=0.2 s pauses) differs between house reviews and REALCHECK — one named method would stop reversed FIX premises.
