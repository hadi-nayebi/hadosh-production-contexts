# REVIEW-SKEL-B086d - row 3438, batch b086b-087, claimed sz-next 521fe12
Verdict: effective yes, verified_ok 5, verified_wrong 1, new_facts 2, duplicates 0, gaps_closed 1. Zero GitHub; local mirror layered/skel-wt + stage state.json rem (head 06ed8e65), blobs frag b086b-087.json 20596220 / B086d_ravi.wav aaa4126c / captions/B086d.png 516f2dbe == rem exactly (landed bytes, L-036). Root final.json includes b086b-087 beats/assets/audio_runs/nodes.
1. OK unit B086d 604.876-610.244 (5.368 s) U06 ARC-12, narration verbatim "Keep the meaning, change the language. That's a text calculator, and translation is its first job.", skeleton.job SKEL-B086d, contiguous B086c/B086e.
2. OK audio ravi-b086d sha256 a02b374f == wav, clip [605.126,610.043625]=4.917625 s, 48kHz mono pcm_s24le, gain 0.891, voices ravi only.
3. OK caption skel-cap-b086d sha256 095cf89d == B086d.png 1280x720, viewed verbatim on black with B086d/ARC-12 header, node [602.742667,608.110667]=film-2.133333.
4. OK ASR faster-whisper base.en cpu_threads=1 (numpy f32 input; av decode path broken): "Keep the meaning, change the language. That's a text calculator, and translation is its first job." exact.
5. WRONG pace hand 23 syl, -35 dBFS d=0.05 silences 0.949 s, net 3.968 s = 5.80 syl/s above 4.8-5.4 (too fast). Existing SKEL-FIX-B086d row 5345 claims 4.68 opposite direction (REALCHECK method); SKEL-FIX-B086d-PACE row 5740 created pending owner ravi superseding that measurement. No -R: skeleton landed/tool-visible.
6. OK gaps in 0.592 (-0.058 vs 0.650), out 0.590 (-0.060), within <=0.8; lead 0.072 / trail 0.065 s. Re-pin to 0.650 with new take (in fix row).
Validator/identity 526 frames: not re-run (claims only, not counted); structure/hash/ASR/caption measured above.
playbook fix: none; pace method differs REALCHECK vs review (-35dB all-silence) giving opposite fix directions for same beat - one named method needed.
