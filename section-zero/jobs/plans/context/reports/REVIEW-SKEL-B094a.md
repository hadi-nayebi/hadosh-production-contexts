# REVIEW-SKEL-B094a — row 3498, batch b093-094d, claimed sz-next e2180bc
Verdict: effective yes, verified_ok 5, verified_wrong 1, new_facts 2, duplicates 0, gaps_closed 1. Zero GitHub; local mirror work/alt-wt + stage state.json rem (head 06ed8e65), blobs frag 48f613f7 / wav 4c6cf40d / png 3482fcd7 == rem. push_log b093-094d sha e2180bc3, validator 0 errors.
1. OK unit B094a 663.235-668.069 U07 ARC-13 narration verbatim, skeleton.job SKEL-B094a, contiguous B094/B094b.
2. OK audio ravi-b094a sha256 98de0f3a == wav, clip [663.485,667.868792]=4.383792 s, 48k mono 24-bit, gain 0.891, mean -20.2/max -2.1 dB.
3. OK caption skel-cap-b094a sha256 bf4f969b == B094a.png 1280x720, viewed verbatim on black, node [661.101667,665.935667]=film-2.133333.
4. OK ASR faster-whisper tiny.en int8 cpu_threads=1: 17/17 words verbatim.
5. WRONG pace hand 19 syl, -35 dBFS d=0.05 silences 1.173, net 3.211 s = 5.92 syl/s above 4.8-5.4. REALCHECK 5.09 (20 syl, pauses <0.2 s excluded) hid it; SKEL-FIX-B094a row 5729 created pending owner ravi. No -R: landed/tool-visible.
6. OK gaps in 0.606 (-0.044 vs 0.650), out 0.616 (-0.034), within <=0.8 band.
playbook fix: none; pace method (all-silence d=0.05 vs >=0.2 s pauses) differs between reviews and REALCHECK — one named method would stop false/missed FIX rows.
