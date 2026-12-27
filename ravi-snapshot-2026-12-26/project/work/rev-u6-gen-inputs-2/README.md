# REV-U6-GEN-INPUTS-2 — verdict: right way

Reviewed 2026-12-26 ~14:56–15:01 EST. Scope: MF-REV1 redo only
(`work/u6-gen-inputs/` findings/map/chunks/census/probe_floor + README
numbers). MF1–MF16 stand as reviewed in REV-U6-GEN-INPUTS.

## Covered (critical list, film build / retime inputs)

- Pipeline rerun under `render-slot/cpulock --job REV-U6-GEN-INPUTS-2 --
  nice -n 15` (audioenv python): findings, map, chunks, census, probe,
  probe_floor all rc 0; findings.json, retime.json, chunks.json,
  table.csv, inventory.json byte-identical to before (sha256 checked).
- Floor measured everywhere: every gap row carries floor_s/under
  (26 gaps: 17 sentence, 2 question, 7 mid-sentence). Independent
  census on the voice track: 24 interior silences ≥9 f, exactly the
  24 silence rows in findings.log, plus the 2 zero-pause boundaries
  (apart./cluster.) = 26 rows. All 19 sentence/question word
  boundaries in words-u6.json map to a gap row; none unmeasured.
- Five under-floor sentence gaps, inserts to the 0.70 s floor,
  voice-only: limit. 0.40 s +9 f, patrol. 0.40 s +9 f,
  properties. 0.37 s +10 f, apart. 0 s +21 f, cluster. 0 s +21 f;
  total +70 f. Question gaps 1.60 s / 1.57 s inside floor 1.45 /
  ceiling 1.65; 4 over-ceiling cuts unchanged, −93 f.
- GEN 2323 f = 2346 − 93 + 70 (77.43 s); chunks C1 1–702 (23.40 s),
  C2 703–1319 (20.57 s), C3 1320–1835 (17.20 s), C4 1836–2323
  (16.27 s), contiguous, each starts in voice silence (chunks.py
  rerun, CONTIGUOUS 1-2323 True).
- Music recomputed from retime.json, not constants: start sample
  8257864, GEN end 249.472 s, headroom 12.560 s in the 262.032 s
  recording (arithmetic re-derived: 8257864/48000 + 2323/30 =
  249.472). README chunk/retime/music numbers updated; no stale
  2253/247.139 figures remain.
- Known-bads: probe_floor FAILs on the pre-redo shape (floor fields
  and under list removed: 2 FAILs, rc 1), on an insert 1 f short of
  the floor, and on an under-floor gap dropped from the under list
  (my plants, /tmp/rev-u6-2/); probe.py 11/11 incl. bad-insert
  refusal. Spelling/shape census: word endings in words-u6.json are
  only letters, '.', '?', ',' (202 words, 0 outside), so the
  terminal-punctuation kind classification covers every live shape.

## Review escape (logged)

The fifth gap, "properties." → "We" (f497–507, 0.37 s, 11 f), was
missed by REV-U6-GEN-INPUTS's MF-REV1 enumeration — hidden by the
same 12 f minimum that hid the zero-pause boundaries. Confirmed on
the voice track above. Logged in ops/review-escapes.jsonl; missed
kind folded into section_zero_unit_upgrade rule 4 (census-proven
pause enumeration) the same hour.

## Archive

None new. (Question ceiling 1.65 s vs ~1.6 researched was archived
in REV-U6-GEN-INPUTS; both question gaps ≤1.60 s, unchanged.)

Unit 6 build may start on these inputs.
