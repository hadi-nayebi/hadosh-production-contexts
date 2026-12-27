# REV-KIT-PREFLIGHT-ARROW-GRAPH-SPLIT

Verdict: **shortcut** — one must-fix group.

## Covered (evidence beside this file)

- Builder census re-run diff-empty (rerun.log vs census.log): live enum
  problems 253, live modules 14, problems assigned 253, probes missing 3,
  sub-jobs 6, plan check PASS, known-bad plants refused by name.
- Register entries match plan.py exactly (probes.log): all six sub-jobs
  scheduled, est/deps/task/claim_proof/skills equal to PLAN, skill paths
  exist; remainder est 15, depends on all six, split_into names all six;
  every sub-job reaches LOCK-U3 transitively (pipeline freeze), none
  launched, serial same-file chain.
- Unseen-spelling census (probes.log): kit modules 78, assigned 14,
  count_outside 64 (modules with no live enum problems, named outside the
  assignment). Plants: Grid_Asset.py spelling refused both ways,
  duplicate probe row refused by name.

## Must-fix (c — feeds wrong data downstream)

The split assigns the enum class and the PROBES rows, but one of the four
preflight FAIL cases the original job owned is assigned to no sub-job:
the layer-enumeration selftest case. Live (census.log): layers 15,
layer_probs empty, FAILURE_MODES 15, PROBES 12 — the selftest check
hard-codes len(layers) == 12, so it still FAILs after every sub-job
lands; adding the 3 PROBES rows does not change the layer count. No
sub-job or remainder task mentions layer enumeration / len(layers)
(probes.log, all False), and the remainder task forbids absorbing
remaining problems, so the known failure surfaces only at integration
and files a new job then — late discovery the split exists to prevent.
The other three cases are covered: unit1/unit2 live-spec global
problems are enum consumption + PROBES mismatch, and the enum case is
the 253 assigned problems. Birthplace: builder census covered the
largest class (enum) and PROBES, never the claim_proof reference's
four FAIL cases one by one. Lesson folded into worker_ops same hour.

Redo scope (exactly the must-fix): assign the layer-enumeration count
case to a sub-job (extend KIT-PREFLIGHT-PROBES-ROWS task/claim_proof —
same layer rows — or a new atomic job in the chain with remainder
depends_on/split_into updated), and make plan.py census/check name each
of the four owned FAIL cases with its owning sub-job, refusing an
unassigned case by name. Nothing else changes.

## Archive

1 row, archive check rc 0, lesson folded into worker_ops: plan check()
accepts est_min True / -5 and raises TypeError on a non-string boundary
(probes.log) — archive because check() is builder-only, live register
values verified exact and valid, no later step reads it; a/b/c absent.
Named limits (split-time estimates, vocabulary correctness per sub-job
review) accepted on builder evidence.
