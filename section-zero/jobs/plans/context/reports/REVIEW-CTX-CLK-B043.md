# REVIEW-CTX-CLK-B043 — reviewing CTX-CLK-B043 (row 2348, B043, CLK) — 19:06–19:10 EST
Verdict: effective yes — 5/5 claims ok, 0 wrong, json_writes 0. gaps_closed 1 (CLK-B042 review's open note: next-line onset 274.10 now RMS-confirmed). plan_ready no.
1. OK — plans/jobs/CLK-ALL/words.json: [273.96, 274.2, "this"], [279.9, 280.16, "speed,"]; CLOCK.md:13 B043 | 274.06 | 280.26.
2. OK — assets-intake/review/final_clock.json "43" = {start 274.06666, end 280.93333}; "44" start 280.93333.
3. OK — assets-intake/workshop/ending-cues.json takes.cutter start 9.88, takes.home start 16.74667; 274.0667−9.88 = 264.1867, 280.9333−16.7467 = 264.1866 → one base. Sub-value defect (row left raw): cue words on that base compute size 278.43, speed 280.13, not 278.55 / 280.25 (+0.12); "history" not found under that key.
4. OK — plans/jobs/BA-B043/keys.json beat.start 287.927, voice.film [288.177, 294.936], words_film size 292.857.
5. OK — re-scan: ffmpeg -ss 272 -t 10 review-cut-2e35928.mp4, mono 16 kHz, highpass 300/lowpass 3400, 160-sample RMS (/tmp/r43.wav). Onset: −53 dB at 274.09, −40 at 274.10, −21 at 274.16 → 274.10. Offset: −41 at 280.31, −48 at 280.32, −56 at 280.34 → 280.32. B044 onset: −56 at 280.95, −44 at 280.96, −20 at 280.98 → 280.96. Also B042 end −48 at 273.54 confirmed.
Flipped raw→checked in context/B043.md: cut voice, final_clock 43, planned film, voice level check. Left raw: cue base (sub-values), spec start, ASR pauses (superseded by level row), NOT LIVE, deltas, OPEN pause gaps.
playbook fix (agrees with worker): CLK rows level-check every onset (10 ms RMS, voice band); the ASR +0.10 rule leaves B044 "But" 0.22 s early. Also: cue-word conversions must state the formula (base + take.start + word.start) so the arithmetic can be checked.
