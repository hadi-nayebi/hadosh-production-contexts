# REV-SYS-REDO-CHAIN-CAP — verdict: shortcut (narrow)

Review 2026-12-25 ~05:52–05:56 EST. No Blender. Test run under
flock cpu.lock nice 15; reads unlocked.

## What holds (reran / recomputed)

- test_redo_chain.py ALL PASS: enumeration lengths 0–6 × 7 spellings,
  boundary 2 allowed / 3 refused, note shapes, same-edit verdict+redo
  refused with file unchanged, right-way closure, live register validates.
- verdict_bucket identical to jobsdb._bucket on every live spelling
  (incl. "shortcut (superseded)", mixed summaries, "right-way").
- Live chains measured: WIP-STAGES-LIVE 5 shortcuts closed,
  U2-DUMP-ACCEPT 3 closed, RD-SET-U2 3 closed, RQ-FLAMENCO-TRIAL 2 open,
  U-PREVIEW-MODE 2 closed; capped now: none. Drift subjects == capped bases.
- One shared predicate module for drift + jobsdb; stable finding key
  REDOCHAIN:<base>; existing-job updates never refused (history safe).

## Defects (probed, inside the claimed scope)

1. **Round-1 spelling evades registration refusal.** chains() groups
   `X-1` into chain X (live precedent: AUDIT-FIXES-1), but
   new_redo_problems only refuses round >= 2. Measured: registering
   `X-1` into a 3-shortcut X chain is allowed; same for the bare base
   name when only suffix rounds exist. That is a new job into a capped
   chain under an alternate spelling of the claimed form
   (REV-CI-FRESHNESS-EDGES lesson).
2. **Review exclusion differs between enforcement points.** chains()
   excludes by `type == "review"` only; the registration guard also
   excludes the `REV-` prefix. Measured: REV-X/-2/-3 typed build form a
   capped REV-X chain in drift, while registering REV-X-4 is allowed.
   Live all 92 REV- jobs are type review, so no live instance; the
   one-predicate lesson (REV-SYS-REWORK-GATE) requires the same
   classification at both points.
3. **Launch of a pre-registered redo is not refused.** X-4 registered at
   2 shortcuts, third verdict lands, `status=running` update is allowed;
   only the drift order stops it. The process-review rule is "re-scope
   before any further redo launches" — enforce on the status transition
   (scheduled/held -> running/code-done) in jobsdb.update, never in
   validate() (an already-running job must not brick register writes).
4. Minor: note dict `{"decision": "ok", "text": "<long>"}` is rejected
   (`decision or text` picks the short one). Accept if either is valid.

Out of scope, not defects: X-04 / X-100 (leading-zero/>99 suffix is a
name by the stated boundary; renaming evasion declared out of scope),
deleting history in the same edit, drift firing on a dead chain until a
note (incl. "abandoned") is recorded.

## Redo

SYS-REDO-CHAIN-CAP-2: refuse any NEW non-review job whose base chain
(chains() grouping) already has >=3 shortcut verdicts without a valid
rescope_decision, any round incl. -1 and bare base; one review
classification (type review or REV- prefix) in chains() and the guard;
refuse scheduled/held -> running/code-done transition for a job in a
capped chain without note (existing running jobs untouched); note dict
valid if decision or text is valid. Each defect above becomes a
must-refuse test; boundary 2/3, closure, same-edit and live-shape tests
stay green.
