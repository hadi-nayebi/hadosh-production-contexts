# SYS-CLERK-FULL-BODIES — evidence

Cause: the request clerk is an LLM that hand-copies db rows into
`roles/state/chat-rows.json`; the 04:00 Dec 26 run saved shortened snippets
(rows 9–143 chars), so promise/ask detection and the auditor VOICE scan
judged snippets. Nothing verified the saved bodies were verbatim.

Fix (report-tier only, pipeline freeze; nothing in front of Blender):
- `OPS/chat_scan.py` header query now also selects `length(m.body) AS blen`
  and `md5(left(m.body,300)) AS bmd5` (unused `e.role AS r` dropped; role
  derives from `en`). The cron body references this header query, so the
  clerk path picks it up without a cron edit.
- `convert()` refuses by name (`RowRefused`) any row whose saved body is
  not exactly `left(body,300)` verbatim: length must equal
  `min(300, blen)` and md5 must match. Missing/hostile `blen`/`bmd5`/`b`,
  unknown `en`, and non-ISO `t` also refuse by name. Null store body
  (b/blen/bmd5 all null) passes as empty. `main()` on refusal writes
  nothing and exits 1; the header and `roles/request-clerk.md` step 1 say:
  save verbatim, on refusal re-run the query, never edit a body to fit.
  The 300-char cut remains the one script-defined truncation.
- `OPS/test_chat_scan.py` new; one lesson line in `worker_ops` skill.
- Pre-edit copies in `pre/` beside this file.

Proof (re-run right before code-done):
- Known-bad first: from OPS `python3 test_chat_scan.py` on pre-fix code →
  7 PASS, 20 FAIL (`before.log`): snippet, paraphrase, missing blen/bmd5
  all accepted.
- After: from OPS `python3 test_chat_scan.py` → 28 PASS, 0 FAIL
  (`proof.log`), incl. promise past char 240 kept in an honest 300-char
  body, snippet/paraphrase refused by name, main() refusal leaves
  chat-scan.json untouched, known-bad catalogue 66 mutants all binding
  mutants killed (1 allowed survivor: extra row entry; 10 shapes named
  not-applicable in the test).
- Live known-bad: from OPS `python3 chat_scan.py roles/state/chat-rows.json`
  → rc 1, refused by name (rows carry no blen), nothing written.
- Consumer: from OPS `python3 test_drift.py` → 21 rules, 42 cases,
  ALL PASS (`test-drift.log`). chat-scan.json shape unchanged.

Named limits: a body past 300 chars is still cut at 300 (the defined
truncation; a promise past char 300 remains invisible — pre-existing,
REV-DASH-V2 F3). On refusal the previous chat-scan.json stays standing
(stale) until the clerk re-runs verbatim; the refusal is loud (rc 1 +
named message in the clerk run), never a silent snippet. md5 binds the
saved text to the store text the query returned; a clerk that re-runs the
query and saves a different window is a different fault (last_scanned).
