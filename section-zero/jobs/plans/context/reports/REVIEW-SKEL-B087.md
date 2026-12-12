# REVIEW-SKEL-B087 — row 3450, batch b086b-087, claimed sz-next 521fe12
Verdict: effective yes, verified_ok 5, verified_wrong 1, new_facts 2, duplicates 0, gaps_closed 1. Zero GitHub; local mirror work/alt-land-b036-mirror + stage state.json rem (head 06ed8e65), blobs frag 20596220 / wav 2971e14f / png e0cf3883 == rem.
1. OK unit B087 616.176-620.866 U07 ARC-12 narration verbatim, skeleton.job SKEL-B087, contiguous B086e/B088.
2. OK audio ravi-b087 sha256 473a722b == wav, clip [616.426,620.666083]=4.240083 s, 48k mono 24-bit, gain 0.891, mean -20.4/max -2.1 dB.
3. OK caption skel-cap-b087 sha256 d87dbeb6 == B087.png 1280x720, viewed verbatim on black, node [614.042667,618.732667]=film-2.133333.
4. OK ASR faster-whisper small.en int8 cpu_threads=1: 14/14 words verbatim.
5. OK pace hand 16 syl, -35 dBFS d=0.05 silences 1.094 s, net 3.146 s = 5.09 syl/s in 4.8-5.4.
6. WRONG gap out 0.906 s (+0.256 vs 0.650, >0.8); gap in 0.753 s (+0.103, <=0.8 ok). SKEL-FIX-B087 row 5739 pending owner ravi. No -R: landed/tool-visible.
playbook fix: none.
