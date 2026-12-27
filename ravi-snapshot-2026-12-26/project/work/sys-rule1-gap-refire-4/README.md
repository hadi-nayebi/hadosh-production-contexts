# SYS-RULE1-GAP-REFIRE-4 — grammar inverted (re-scoped redo)

Ravi rescope after three shortcuts on one claim: each round
enumerated number shapes and missed one (unit/e-notation, then
dimension/slash-unit, then fraction 32/35 in 54 live claims binding
on 32 and 35 printed separately). Stop enumerating.

## Fix (OPS jobsdb.py)

Every maximal whitespace token containing a digit in a derived
claim binds WHOLE as printed in its log (`_claim_tokens` +
`_token_printed` boundary: not flanked by a letter/digit/underscore
and not joined to a larger token by `. / - + : , % ×`; sentence
punctuation, brackets, `=` and `~` are boundaries). The only way
out is the named exemption list (`_claim_token_exemption`):
hashes (8+ hex with digit+letter, optionally ellipsis-truncated),
identifiers (one letter+digits f490/C1/G11, census named prefixes
rc0/mp4/unit3/python3.11/float64/sha256, uppercase job-ids
U3-GEN-C6/LIVE-5, identifier ranges c01-c06/f1305-1318,
underscore identifiers L5_look/test_rules_0155/script_sha256,
identifier/hash/word slash lists C1/C2/C3, G8/G9/G10/FONT), and
paths (draft/u3/compare.json, draft/u4/, u3_props.blend).
Count-bearing joined forms bind: count42, total27/0, arrows19,
PASS1130, total-42, total_42, 19B+5C, n=124, objects=1376.
A shape nobody listed binds whole — failure direction is stricten
(print the token or move it to basis), never a fragment binding.
worker_build gate sentence updated to the inverted rule.

## Known-bad first

- Reviewer plants round 3 before any edit: PLANTS FAIL 4
  (1280X720, 1280x720x30, 1/2, 16:9 unbound/fragment-bound),
  before-rev-sys-rule1-gap-refire-3.log. Rounds 1-2 plants PASS
  before (already fixed shapes) and after.
- Builder probe before: PROBE FAIL 43 failures, probe-before.log.
- After: from PROJ `python3 work/sys-rule1-gap-refire-4/probe.py`
  PROBE PASS 0 failures, rerun diff-empty (probe.log,
  probe-rerun.log). All three reviewer plant rounds PASS 0
  failures after (after-rev-*.log).

## Census (exemptions proven, no residual)

From PROJ `python3 work/sys-rule1-gap-refire-4/census.py`:
derived claims 278, digit tokens 976, bound tokens 743, bound
distinct 389; exempt hash tokens 33 distinct 30, exempt
identifier tokens 194 distinct 99, exempt path tokens 6
distinct 6, residual tokens 0. Every distinct exempt token is
printed in census.log; all are genuine names (frames, chunks,
gates, job ids, hashes, paths). Bound shapes include fraction
tokens 63, dimension tokens 4, count-joined word tokens 20,
equals value tokens 15. Unbound recorded entries 156 under the
stricter grammar (history, never re-judged). Rerun diff-empty.

## Consumers

- From OPS `python3 test_code_done_evidence.py` FAILURES: none
  (new inverted-grammar section: fraction/ratio/dimension/
  count-joined/equals-value printed whole pass, fragments refuse,
  exempt names unbound).
- From OPS `python3 test_code_done_review_entry.py` ALL PASS.
- From PROJ `python3 work/sys-rule1-gap-refire-4/catalogue.py`
  CATALOGUE PASS mutants 125 allowed survivors 29 (copied from
  round 1; two claim-mutant allows removed as stale — the
  inverted grammar now kills those mutants).

## Baseline same job

gap-baselines.json worker build rule 1 t 2026-12-26T09:19:52-05:00,
count_at_fix 15, fix_job SYS-RULE1-GAP-REFIRE-4. From OPS
`python3 review-method/archive_report.py --check` rc 0,
worker_build rule 1 total 15, 0 since source fix. Other SKILL GAP
lines in archive-check.log are not this job's: unseen spellings
(owner SYS-UNSEEN-SPELLINGS-GAP-2, scheduled) and prose count
drift (new, unowned at code-done — Ravi to own).

## Named limits (rule-12 form)

- Token-presence-not-proof: a token printed in the log for another
  reason binds; the gate proves printing, not derivation.
  Consumer: every derived entry; must-fix (c) wrong data is
  bounded by review of source/basis/command. Accepted, no owner.
- Identifier-shaped counts are exempt by design: C42, LIVE-5,
  COUNT-42, abcdef12 (hash-shaped) and count42.json (path-shaped)
  read as names. Census shows every live exempt token is a
  genuine name; a count written as a name is indistinguishable
  from one. Must-fix (c) absent on live census evidence;
  disposition dropped-with-reason, re-fires via archive if a
  reviewer archives it 3 times.
- Unlisted name shapes bind whole (slot-1, u2-cam-rig, rule1,
  extras2): stricten only, builder prints the token or moves it
  to basis. No live claim is re-judged (history), so no recorded
  entry breaks.
- Spaced fragments ("32 / 35") are two tokens and bind separately;
  that is the builder writing fragments, judged by review.
  Census: no live claim writes a fraction spaced.
- Add-record route owner SYS-CODEDONE-ADD-RECORD-BIND (LOCK-U3),
  unchanged by this job.

Diff vs pre/ also carries sibling SYS-CODEDONE-COPIED-RECORD-BIND
edits landed during this job (jobsdb copied-record gate,
test attempt_record/copied section, skill copied-record
sentences) — not this edit. No Blender, film, pins, manifests,
draft or delivery.
