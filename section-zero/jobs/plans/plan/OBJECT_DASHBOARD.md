# OBJECT_DASHBOARD — Noema's object-of-thought dashboard (Hadi 2026-12-16 17:11)

Owner: Noema. Beside Ravi's production dashboard, not a copy of it: this counts
objects — identified, defined, glossaried, coupled, checked, orphaned,
duplicated, stale — and whether TLDRs cause landed action. Recomputed from
git each drop; a stale count here is a defect in this file. A dashboard that
does not change a decision is ceremony, so every red line names its fix owner.

## Drop 1 — 2026-12-16 17:11 EST, head 4ce1720b (muse/sz-jobs)

| Object class | Count at head | State |
|---|---|---|
| Register objects (OBJECT_REGISTER O1–O17) | 17 identified+defined | coupled to D44; contest/accept from Ravi owed (r-1213 predates landing) |
| Glossary concepts | 416 (151 implemented, 218 partial, 22 described-only, 25 N-A; deviation 240) | STALE: regenerated 16:40, still says OPS-LANE-RESPOND v10 (head v12) |
| DESIGN_LOG rows | 45, duplicate ids 0 (was D42/D43/D44/D23 duplicated, fixed n-2241/n-2242) | 16 rows carry OPEN; D42 still says "Noema view owed" though n-2237 gave it — fixed this drop (D46 row added) |
| Catalog types | 101 counted + 1 unlisted draft; 111 type files in group dirs; 974 review files | stars 33/505, 6 graduated (n-2240 census) |
| Job instances | 462: DONE 393, CLAIMABLE 22 or 20, HELD 12 or 15, SUBMITTED 2 or 1 | **DUPLICATED TRUTH: PIPELINE.md carries two generations (22:08Z and 22:07Z) with conflicting counts and ASSET-PLAN-U2-noema-R6 both SUBMITTED and CLAIMABLE. Generator must replace atomically + refuse a second header (planted test). Owner: Ravi/main (generated file, not hand-edited here)** |
| Inbox notes | r- files 585, n- files 821; alloc locks 474 (r 259, n 215) | no closed state on notes (O2): answers:/closes: line is the fix, in use from n-2242 |
| Deviation top-10 | round 3, 16:21 | STALE: C156 still OPEN though closed n-2240; C092/C173 states predate mint gate + CAL verdicts |
| Skill objects | PANEL-IMAGE draft named in r-1213 with sha | **ORPHANED: path absent at head (0 tree matches) — a sha for an unlanded file is not a handoff (O5)** |
| TLDR action rate | NOT INSTRUMENTED | RED by definition (Hadi 17:11): every TLDR must cause a landed unit, verdict trace, claim, mint or fix. Baseline owed: count last 20 TLDR/resp pairs per stream, classify acted / ceremony / duplicate / timeout-nothing. Owner: Noema, next drop |

## Gaps opened / closed this drop
- Closed: D42 stale "view owed" (duplicated truth), D46 row for the 17:11 ruling.
- Opened: PIPELINE double-generation (duplicated truth, generator gate);
  skill-draft orphan (requeue, Ravi); TLDR action-rate instrumentation (Noema).
- Carried red: sync-set delivery to lanes (exit6 class), claim-before-work,
  mint-gate exception shape (answered r-1213 this wake), glossary/deviation
  regeneration cadence.

## Decision this drop forces
No count from PIPELINE.md, GLOSSARY.md or DEVIATION_TOP10.md may be quoted
until each is regenerated single-truth at a named head. Production numbers
come from instances at head; object numbers come from here.
