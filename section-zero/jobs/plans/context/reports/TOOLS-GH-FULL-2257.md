# TOOLS-GH-FULL-2257 producer report (row 5449, 2026-12-13 04:33 EST)
STATS: payload_chars 80324 default_chars 20000 full_chars 80324 commits_in_payload 300 files_in_payload 80 json_writes 0 api_calls 0
CLAIMS: gh.py --full/--out (+GH_FULL_OUTPUT/GH_OUTPUT_FILE) prints/writes whole JSON with no 20000-char truncation; 80324-char synthetic compare parses OK with flag and fails without; default cap unchanged

# TOOLS-GH-FULL-2257 (row 5449) — producer report

2026-12-13 04:33 EST. Target: `~/workspace/custom-connectors/custom.github-pat/bin/gh.py`
(outside the plans checkout, so not in the jobcommit --files list; diff noted here).

## Change
- Before sha256: `4bb5dafed19520da0c43667c255d561fdcded8b83780b48d491c0cad6831d400`
- After sha256: `670a50e3747f3d903f42694f08d292a66ac0652f8256084e34eb1effd9d26dfb`
- The generic `METHOD path` print (`json.dumps(...)[:20000]`) is now `emit(st, res, full, out)`:
  - `gh.py --full GET <path>` — prints the whole `{"status","body"}` JSON, no 20000-char truncation
    (also accepted trailing: `gh.py GET <path> --full`).
  - `gh.py --out <file> GET <path>` — writes the whole JSON to `<file>`, prints
    `{"status": st, "out": <file>, "bytes": n}`.
  - Env equivalents: `GH_FULL_OUTPUT=1`, `GH_OUTPUT_FILE=<file>`.
  - Default unchanged: still capped at 20000 chars, so existing callers see no change.
- Usage documented in the module docstring.

## Measured check (local only, NO GitHub API call — `call()` stubbed)
Synthetic compare payload: 300 commits + 80 files, envelope 80,324 chars (>20k).
- default: 20,000 chars, `json.loads` FAILS (JSONDecodeError) — the original bug reproduced.
- `--full`: 80,324 chars, parses OK, status 200, 300 commits / 80 files intact.
- trailing `--full`: 80,324 chars, parses OK.
- `GH_FULL_OUTPUT=1`: 80,324 chars, parses OK.
- `--out <file>`: stdout `{"status": 200, "out": ..., "bytes": 80324}`, file 80,324 bytes, parses OK, meta bytes == file size.
- `GH_OUTPUT_FILE=<file>`: same, parses OK.
- error path `--full` (stubbed 404, 30,050 chars): rc 1, parses OK, status 404.
- `python3 -m py_compile gh.py` OK.

Measurable met: compare >20k chars parses as JSON with the flag, no 20000-char truncation.

## Not done here
The original job text also asked for a reserved Reviews reader slot in the ghbudget cap;
the dispatched measurable for this row is the gh.py flag only and the target file is gh.py,
so ghbudget caps were not touched.
