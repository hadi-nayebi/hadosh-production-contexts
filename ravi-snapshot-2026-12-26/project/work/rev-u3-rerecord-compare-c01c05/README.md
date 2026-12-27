# REV-U3-RERECORD-COMPARE-C01C05 — verdict: right way

No must-fix. Critical list covered:

- Re-records honest: record-c01..c05.log all PASS fails 0 (c01 1–842, c02 813–1330,
  c03 1273–2218, c04 2159–2978, c05 2919–3491), each `film_gate.py record` with no
  caller command, under cpulock. Film-check records (10:04–10:05Z) bind live-at-review-start
  pin file SHA, script daad52b4… (= pin = live script then), pin inputs (5/5 matched live),
  ref files, proof and trace files, manifest SHA and blend SHA — all verified equal.
- No pin hand-edited: pin files pinned_by U3-COMPARE-EPISODE-AXIS, mtimes 09:18–09:27Z,
  before this job started (09:56Z). c06 untouched: no draft/u3/c06 exists.
- Derived re-judge (read-only, scratch out): from PROJ under cpulock
  `python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c05 --gen gen --ref v6 --out work/rev-u3-rerecord-compare-c01c05/compare-c05-rerun.json`
  → PASS fails 0, identical judged counts/camera to record-c05.log; proof byte-identical
  to draft/u3/c05/compare-proof.json.
- Derived verify re-run under cpulock: `python3 work/daily-u3-c5/verify.py` PASS,
  identical to builder verify.log modulo cpulock line. Delivered SHAs re-hashed:
  chunk b31cc73c…, joined e3131006…, still bd0e7da9… — unchanged.
- c04 reclassify: classification pairs == c04-pairs.json exactly (24 = 19 B + 5 C, 0 A),
  judgment pending-hadi, gate_script_sha256 == live gate script at review start;
  stale-classification joined delivery refused rc4 by name (deliver-joined.log) before
  reclassify through the tool; classified FAIL carried openly in deliver-joined2.log.
- Own plants (plants.py/log, copies only, film_gate's own validators): 13/13 PASS —
  old/missing pin SHA, tampered script/inputs/blend refused by name (first run, before
  concurrent edits, each refusal distinct); classification class-A, decided judgment,
  duplicate/empty pairs, wrong chunk, stale blend all refused by name.

Named limit / live-state note: during this review the concurrent U3-BEAD-ON-ARROW edited
spec/arrows.json (10:16:48Z) and compare_gen_u3.py (10:18:24Z), so the c01–c05 records no
longer bind live files and required_problem now refuses by name ("edited after it was
pinned") — fail-closed, exactly as designed. That staleness is the bead job's planned
rebind/redraw scope, not this builder's defect; delivered C5 bytes are frozen and unchanged.
