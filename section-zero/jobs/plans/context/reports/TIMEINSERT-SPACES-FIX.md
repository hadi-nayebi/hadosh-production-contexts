# TIMEINSERT-SPACES-FIX (row 12520) — report

2026-12-13 06:28 EST, Ravi (subagent), json_writes 0 (no staging change needed), no GH API.

## STATS
- Space keys the old tool left unshifted on row 9221's insert (256.1738 +5.6): 315 (b036-040 285, b051-055 30).
- Fixed-tool dry run on work/9221/pristine4, same insert: spaces b036-040 285, b051-055 30 (= hand fix exactly).
- Self-test plans/context/tests/test_time_insert_spaces.py: PASS 6/6 (planted pre-fix case caught).
- Rows audited, pristine vs worktree, space keys >= insert T: 8954 315/315 moved, 9551 88/88 moved, 10372 0 at/after T; unmoved 0, 0 0.

## CLAIMS
- plans/context/time_insert.py: new canonical copy (base work/6150/time_insert.py) + `spaces` pass (Editor.space_keys + run()).
- plans/context/tests/test_time_insert_spaces.py: planted bad case + shift + inverse + refusal.
- plans/playbooks/CUE-RETIME.md: points to the canonical tool; lesson line added.
- plans/hq/LESSONS.md L-495 + HQ message lesson-L-495-timeinsert-spaces.
- No staging fix enqueued: rows 8954/9551/10372 left 0 space keys unshifted. B036 eye-first minus beat-start 0.098 s on both 9221 base and final tree.
- Owed: identity render on current staging (machine loaded); 10372 apply.py skips lens keys (harmless here, only lens track ends 266.6 s).
