# Unit 5 CLOCK TABLE v2 (UPDF-99-U05-V7, 2026-12-14): ONE clock = the live film

Source: live scene (work/audio-layer/live, muse/section-zero-polish as checked out 2026-12-13 ~21:35 EST; the v99 JSON compartment migration was identity-proven against v98, so these are the live v99 windows). B048 equals unit-04 CLOCK_TABLE v6 exactly. Built by make_clock_v2.py → groundtruth/live_clock_v2.json (word times: faster-whisper small.en on the take whose sha256 matches the live asset entry).
Supersedes CLOCK_TABLE.md v1 (staging clock 310.78–369.82 s, no windows for B049.1/B052.1/B053.1). All voice takes are Ravi TTS placeholders (TX-U05-LOCK row 9946); the clone swap is one-for-one at FINAL-RUN, so beat-local times stay valid.

| Beat | live window (s) | length (s) | voice on (beat-local s) | voice off (beat-local s) | gap to next voice (s) |
|---|---|---|---|---|---|
| B048 | 330.355–334.686 | 4.33 | 0.25 | 3.93 | 0.65 |
| B049 | 334.686–343.581 | 8.89 | 0.25 | 8.70 | 2.95 |
| B049.1 | 343.581–346.081 | 2.50 | silent | silent | — |
| B050 | 346.081–352.720 | 6.64 | 0.25 | 6.44 | 0.45 |
| B051 | 352.720–361.430 | 8.71 | 0.25 | 8.51 | 0.45 |
| B052 | 361.430–369.770 | 8.34 | 0.25 | 8.14 | 0.45 |
| B052.1 | 369.770–380.186 | 10.42 | 0.25 | 10.22 | 0.45 |
| B053 | 380.186–383.267 | 3.08 | 0.25 | 2.88 | 0.45 |
| B053.1 | 383.267–400.588 | 17.32 | 0.25 | 17.12 | 0.45 |
| B054 | 400.588–408.613 | 8.02 | 0.25 | 7.83 | 0.45 |
| B055 | 408.613–433.004 | 24.39 | 0.25 | 24.19 | 0.45 |
| B056 | 433.004–441.438 | 8.43 | 0.25 | 8.23 | — |

Checks: no voice overlaps (every gap ≥ 0.45 s; B049→B050 2.95 s carries the silent B049.1 lift). Unit 5 B049–B056 runs 334.686–441.438 s live (106.75 s); with the B048 hinge window (330.355–334.686) 111.08 s.
Heard vs locked: ASR of the 10 voiced Unit 5 takes (B049–B056) matches TRANSCRIPT_LOCKED.md word for word (normalized compare, 10/10 MATCH, 2026-12-14). B048 belongs to the Unit 4 lock; its 2026-12-13 retake file was not found locally by sha, so its window is taken from the live JSON only. Balloon text = locked text.
Panel times in the PDF are beat-local (seconds from the beat start in this table), so they hold in the compartment JSON where no film time is stored below root.
