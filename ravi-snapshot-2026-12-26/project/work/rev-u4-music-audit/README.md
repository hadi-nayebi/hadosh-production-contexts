# REV-U4-MUSIC-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Critical list covered on the real product:

- Known-bad re-run from a scratch copy (builder evidence untouched):
  diff vs builder log is the warning path line only. Old U6 chimes and
  old U4 baked shutter flagged, locked U3 reference flagged only in the
  crossfade second, splice/dip/baked plants flagged, file-name variants
  UNJUDGED — through classify+judge together.
- Audit re-run diff-empty (run log modulo warning path; segments.csv and
  files.csv byte-identical): bed 3139200 samples = 1962 f, 131 segments
  all PASS, resid_max -76.0 dB, resid_med -143.3 dB, rms_min -51.6 dB,
  no low stretch. One continuous recording run from sample 8574735;
  volume only (gain_med 0.0573..0.1143).
- Joins: 3->4 sample-contiguous (2040335 + 6534400 = 8574735), levels
  -45.4 -> -44.7 dB. 4->5 restart: U4 ends recording 11713935; my
  two-regressor fit of the U5 head second (census.log) finds both the new
  offset and the U4-tail offset present (coef ~0.052 / ~0.039), so the
  crossfade-from claim is real, not only plan arithmetic.
- Shutter separate: effects nonzero 1118187..1133400; bed segments
  t 23.0 (resid -91.8 dB) and t 23.5 (-143.4 dB) both PASS.
- File census 18 exact-name rows re-derived; decisions in
  U4-GEN-INPUTS task text, depends_on includes U4-MUSIC-AUDIT.
- Unseen-spelling census + plants (census.py/log): recursive census of
  the three dirs, count_outside 87 (mostly non-audio; see archive).
  Underscore/.WAV/-2/./trailing-space/.flac plants all UNJUDGED named.

Archive (3 rows, --check rc 0): non-recursive glob left the same-basename
pre-rollout bed unnamed (consumer exact path + sample count, conclusions
unchanged); judge NaN row PASSes (live bed int32, no NaN shape live);
duck/gap dB printed from hardcoded gain literals (values match
segments.csv gain bounds, no consumer reads them). Named limits accepted
on builder evidence (crossfade taste is Hadi's; sub-knot effect shape;
voice/mix named not judged).
