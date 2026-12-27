# REV-U4-TEXT-CARD-ORIENTATION-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: census.py + census.log
(reviewer census and unseen plants). Builder evidence:
work/u4-text-card-orientation-audit/ (README, audit.py, cards.csv
160 rows, known-bad/run/rerun logs).

Critical list covered:
- Known-bad and audit re-run from a scratch copy: known-bad.log,
  run.log and cards.csv all diff-empty against builder evidence.
  Plants through classify+measure+judge together: pinned PINNED,
  edge-on EDGE-ON-60, back-visible BACK-VISIBLE-90, size-derived
  SIZE-CAMERA-DERIVED, squash/shear/NaN/rotating-prop flagged by
  name; fixed/tracking/skewed-prop/extra-member PASS; synonym
  near-miss named; tiny-only edge-on settled PASS (window
  disclosed); back-behind-camera counted behind.
- Reference locked Unit 3 GEN c01: drawn FONT 116, FIXED-PASS 82,
  PASS 26, NEAR-MISS 8 named; card facing max 21.6 over 26 cards
  (axis 19.4, boat 21.6, readout 19.6), so the PASS bound 25 sits
  above the locked maximum.
- Census: keys 1516 = judged drawn FONT 160 + named unjudged 1356
  (non-FONT 1323 + never-drawn FONT 33); classes prop 76,
  terminal 4, axis 16, boat 26, readout 38; verdicts FIXED-PASS
  78, PASS 34, SKEW-25 6, SKEW-45 14, EDGE-ON-60 26, NONFINITE 2.
  No PINNED/SIZE-CAMERA-DERIVED/SQUASH/SHEAR/BACK-VISIBLE; csvar
  min row Ink | 6 has cammove 0.018/posmove 0 (still camera, not
  pinning); depth+scale rows 28 scale_depth_cv min 0.0459 above
  the 0.02 derived bound.
- Findings spot-derived from cards.csv: end rush boat EDGE-ON-60
  visible skew f1894-1919 max 76.2 then behind 43-48f/back 40f;
  axis/readout SKEW-45 f1894-1902; early tray axis SIZE 37.6 /
  smaller 34.2 / EARLIER 42.4 sustained all settled frames, roll
  35.4 vs reference axis 19.4; modes boat reaimed 20, rotates 4
  (f10-89), readout rotates 14 (f10-89/f21-89); prop FIXED-PASS
  grazing max 84.5 normal_var 0; terminal NONFINITE duplicates
  B001 | LLM#2 / B007 | Google#2.
- Decisions (1)-(6) verified in U4-GEN-INPUTS task text, depends_on
  includes the audit.
- Unseen-spelling census (census.py): synonym count_outside 6
  (Tag | SIZE/EARLIER/RECENT/SPEED/02, B036 | Speed heading, all
  EMPTY rigs named unjudged); plants Caption | SPEED, Glyph |
  canoe, Ink|CANOE.001, Cover | English.001 near-miss named;
  Ink | speed, INK | CANOE, Ink | CANOE#3 judged PASS.

Archive (3 rows, archive_report.py --check rc 0, lesson folded
into worker_research same hour): roll printed never judged
(upside-down PASS plant; live cards roll max 35.4); rotation mode
boundary step into absence misreads gradual reaim (live rotates
spans continuous, reaimed rot_span never); texty regex misses
tag/heading synonyms (6 EMPTY rigs). Pinned-with-0.05-jitter and
prop-rotates-while-tiny plants pass inside the disclosed
thresholds/settled window; named limits accepted on builder
evidence (glyph extent not in dump, reference c01 only, settled
window). SKILL GAP lines still print (census near-miss x7,
NaN-judge x6, unseen-spellings x4 since 09:36 baseline), owned
elsewhere.

Ravi closes and refills.
