# REVIEW-SKEL-B085 - row 3408, batch b083-086a, claimed sz-next 73eafd0
Verdict: effective yes, verified_ok 5, verified_wrong 2, new_facts 2, duplicates 0, gaps_closed 1. Zero GitHub; local mirror layered/skel-wt + stage state.json rem (head 06ed8e65), blobs frag b083-086a.json 40b985af / B085_ravi.wav 410d2922 / captions/B085.png fde1427e == git hash-object of local mirror == rem exactly (landed bytes, L-036). push_log.json batch b083-086a sha 73eafd012c3a12d9ffe9e92f7725309f98d94350 == claimed commit, validator "SUMMARY 0 errors, 34 warnings; 91 beats" (local re-run timed out at 120 s with no output, not counted). Root final.json includes b083-086a beats/assets/audio_runs/nodes.
1. OK unit B085 578.185-584.675 (6.490 s) U06 ARC-12, narration verbatim "The name changes. The idea of a vessel that travels on water is still recognizable in both languages.", skeleton.job SKEL-B085, contiguous B084 end 578.185 / B086 start 584.675.
2. OK audio ravi-b085 sha256 c181eba8 == wav, clip [578.435,584.475125]=6.040125 s == wav duration, 48kHz mono pcm_s24le, gain 0.891, voices ravi only.
3. OK caption skel-cap-b085 sha256 5c2be3b2 == B085.png 1280x720, viewed verbatim on black with B085/ARC-12 header, node [576.051667,582.541667]=film-2.133333.
4. OK ASR faster-whisper base.en cpu_threads=1, ffmpeg-decoded f32: "The name changes, the idea of a vessel that travels on water is still recognizable in both languages." exact words.
5. WRONG pace hand 30 syl, -35 dBFS d=0.05 silences 0.951 s, net 5.089 s = 5.90 syl/s above 4.8-5.4 (too fast).
6. WRONG gaps speech-to-speech in 0.892 (+0.242 vs 0.650), out 0.843 (+0.193), both >0.8; lead 0.274 / trail 0.319 s.
Fix owed: SKEL-FIX-B085-PACE row 5752 pending owner ravi - slower Ravi re-take same words, never time-stretch, re-pin gaps to 0.650. No pre-existing SKEL-FIX-B085 row (no reversed premise). No -R: skeleton landed/tool-visible.
playbook fix: none.
