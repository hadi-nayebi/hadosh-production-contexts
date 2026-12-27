# REV-KIT-ARROW-SEAT-RECORD-SYNC — verdict: right way

No must-fix. Critical list covered (check/gate + every-job items):

- Cause verified: diff vs builder `pre/` confined to `kit/test_arrow_logic.py` live K6 block.
  Old block renamed synthetic pair6 records (shaft_d 0.014) to live ids; probe OLD problems
  name shaft_d/length/overlap seat+world for both B023 entries vs filled spec
  0.018/0.852/0.083/0.0/null (live spec read directly, unchanged mtime Dec 26 10:16 UTC).
- Derivation at source: bound fields + surface_z/clearance from entry, head/axis from
  plan_arrow, world dims from expected_head; no hand-copied values, no spec/K6 change.
  Own plants (`plants.py`/`plants.log`, using the test's own _seat_rec6/_world_rec6):
  mutated spec values (0.02/1.1/0.05/0.01) and static overlap derive clean; clearance
  missing in spec clean; episode overlap (real shape) refused by name (no span declared),
  confirming the builder's named limit; second-entry stale shaft_d refused by name;
  dims rotated clean (consumer judges sorted extents), dims doubled refused by name.
- Every field stale-mutated refused by name: builder probe re-run byte-identical
  (seat id/shaft_d/length/overlap/head_len/head_base_d/axis_z/surface_z/clearance,
  world shaft_d/length/overlap, missing fields, clearance-vs-0.01, TODO_DUMP per entry).
- Derived re-runs: probe diff empty; import checks 814 fails 0 diff empty; judge same
  ex-digest, no PROBLEM names test_arrow_logic (rc 1 pre-existing others);
  full test under cpulock rc 0 ALL PASS 820, after-rerun.log diff-empty vs builder after.log.
- Named limits accepted on rule-12 evidence: commands-owners entry stale at close/next
  film CI (flagged for Ravi); episode history-axis fails loudly (plant-proven);
  history_axis only, map_arrows judged elsewhere unchanged.

Archive (2 rows dropped, see review-archive.jsonl): live-spec TODO/NaN/bool derivation
raises named ValueError / missing length KeyError instead of a problem list — fail
closed, test rc nonzero, live spec filled, no silent pass; world dims order [hb,hb,hl]
vs gate_records [hl,hb,hb] — consumer sorts extents, wording only.
Note: archive_report --check rc 1 on pre-existing dead target line 185
(SYS-RULE1-GAP-REFIRE done, no resolution record) plus unseen-spellings SKILL GAP
(owner SYS-UNSEEN-SPELLINGS-GAP registered); neither is this job's.
