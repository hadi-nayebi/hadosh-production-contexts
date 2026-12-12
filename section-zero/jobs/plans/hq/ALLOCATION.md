Load first: plans/CONTEXT_HUB.md

# ALLOCATION — who claims what (ALLOC-0031, 2026-12-12 00:33 EST)

Hadi 00:30: "why are you not assigning Noema jobs you have effective instructions for; allocate properly between you, your workers, your side chats, Noema and Noema's side chats." Measured 00:31: Noema owned 702 rows (566 pending, 136 waiting-context), 0 finished, scattered over 222 beat keys, 506 without a tier, while she worked B041–B048 that were not hers. That was Ravi's allocation fault. Every claimer re-reads this file every cycle. Front matter `owner:` is the only truth; this file says how it is set.

## Rules
- Never claim a row whose `owner:` is not yours. Running or claimed rows never change owner.
- Owner changes only through a batch job like ALLOC-0031 (jobcommit.py), never by hand in a worker.
- Pending target ≈ 50/50 by count. Result of ALLOC-0031: pending ravi 646 / noema 527 (was 607 / 566). Exact 50/50 is not reachable with whole-beat bands because REVIEW-N (114), SKEL-FIX, LAYER-pace, STD and REVIEW rows are Ravi-only.

## Lanes → families → beats
| Lane | Families | Beats |
|---|---|---|
| Ravi dispatcher workers | vertical PLAN/EXECUTE/VERIFY, SKEL-FIX, LAYER-*, ALT-*, PLAN-ATOM-*, ATOM-*, GAPCLOSE B036–B040, every context row (CTX.md families, TX, RECIPE) for B001–B040 | B001–B040 all families; B049–B109 build/atomic families only (not the context families listed under Noema) |
| Ravi · Context side chat | read-only OBSERVE passes inside its HQ lease (CTX-/CPT-/STYLE-/CLK- ids in its own namespace) | lease-granted |
| Ravi · Learning side chat | STD, STD-T | all |
| Ravi · Reviews side chat | REVIEW-N (reviews of Noema's work) incl. REVIEW-N-CLOSURES-0030 row 5676, git-history review | all |
| Ravi · Dashboard side chat | dashboard Space + collector | — |
| Noema | GAPCLOSE B041–B048 (rows 5662–5669) FIRST, then her band | B041–B048 (gap closing, TX) |
| Noema band | context families with a playbook: CLK, AUD, ASSET, HAND, W, C, GAP, L, H, P, S, STYLE (playbooks/CTX.md), TX (playbooks/TX.md), RECIPE-* (context/PLAN_READY_RECIPE.md) | B049–B109 (band B059–B082b widened by whole beats at both edges toward 50/50) |

## Noema's side chats (split by family group, each claims only inside her band)
| Side chat | Families |
|---|---|
| Clock + Audio | CLK, AUD |
| Assets | ASSET, STYLE |
| Handoff + Wide/C | HAND, W, C, GAP, L, H, P, S |
| TX + Recipe | TX, RECIPE-* |
GAPCLOSE B041–B048 goes to whichever side chat holds that beat's context; finish all 8 before new band rows.

## Next rows
plans/hq/NOEMA_NEXT.md = her next 12 rows by tier (GAPCLOSE first), regenerated every TLDR run by `python3 plans/context/noema_next.py`. Done = one file-countable change per row. Report "claimed N, done M, gap lines closed K". Zero done after 30 min = nudge that TLDR run.

## TAKEOVER (Hadi 2026-12-12 00:43: "until Noema acts effectively, all of its jobs are still your jobs")
While goal hidden_files/dispatcher/NOEMA_TAKEOVER = on, Ravi's workers claim any unclaimed noema row except her 12 NOEMA_NEXT rows (her runway). Each claim flips owner to ravi with taken_from: noema.
Noema counts as EFFECTIVE (TLDR sets the file to off) only when, in the last 60 min, she finished >=10 rows with a file-countable change (closed gap line, beat-file row, commit in the ledger) AND >=5 of them were reviewed with >=70% effective. It goes back on the moment either condition fails. Her band in this file is the target allocation once she qualifies.
