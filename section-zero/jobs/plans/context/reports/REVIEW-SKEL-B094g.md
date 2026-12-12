# REVIEW-SKEL-B094g — row 3534, batch b094e-094j, claimed sz-next 9425faf
Verdict: effective yes, verified_ok 6, verified_wrong 0, new_facts 2, duplicates 0, gaps_closed 1. Zero GitHub; local mirror work/alt-wt + stage state.json rem (head 06ed8e65), blobs frag 547d55f1 / wav 080d1cf9 / png 93d73d94 == rem.
1. OK unit B094g 694.986-700.693 U07 ARC-14 narration verbatim, skeleton.job SKEL-B094g, contiguous f/h.
2. OK audio ravi-b094g sha256 f06e47d4 == wav, clip [695.236,700.492875]=5.256875 s, 48k mono 24-bit, gain 0.891, mean -20.4/max -2.0 dB.
3. OK caption skel-cap-b094g sha256 e99baf7e == B094g.png 1280x720, viewed verbatim on black, node [692.852667,698.559667]=film+2.133333 offset.
4. OK ASR faster-whisper tiny.en int8 cpu_threads=1: 20/20 words verbatim.
5. OK pace hand 20 syl, -35 dBFS d=0.05 silences 1.233, net 4.024 s = 4.97 syl/s in 4.8-5.4. Contradicts REALCHECK 4.55 behind pending SKEL-FIX-B094g row 5357 — re-check its premise before re-take.
6. OK gaps in 0.539 (-0.111 vs 0.650), out 0.633 (-0.017), within <=0.8 band.
playbook fix: none; pace method (all-silence vs >=0.2 s pauses) differs between SKEL-FIX claims and REALCHECK — one named method would stop false FIX rows.
