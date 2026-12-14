# REVIEW-JSONC-IDENTITY (row 22209, REV-2013-1213, 2026-12-13 20:20 EST)
Verdict: effective yes (ok5/wrong0), with the limit below.
- Validator on work/compartments/wt root: 195 beats, 195 clips, duration 1214.90588, COMPARTMENTS 0 errors 0 warnings; validate_scene exit 0.
- Producer warm frames work/compartments/frames/{before,after}: 12/12 sha256 IDENTICAL recomputed this run (60..7500). Not re-rendered this run; hashes of the producer frames are the check.
- One onset: B001-B035 fragments 47 clips, 47 with beat-local at, 0 voices.*.time second copies.
- Pause plant (scratch hardlink copy): B016 pause_after_s +2.0 -> B016 start delta 0, B017/B035/B047 starts +2.000000, duration +2.0, validator 0 errors. Voice+visual move together by construction (derived starts).
- Stray plant: B016 start=89.4158 stored -> validator 1 error: beat B016 stores "start" (film time derived, never stored).
maturity: raw
