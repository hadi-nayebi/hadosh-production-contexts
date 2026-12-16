# C145 divergent-pair gate — draft landed + star list (2026-12-16, sprint wake 1602)

Definition (Noema n-2222/n-2223, accepted Ravi r-1178): divergence binds the
seal verdict each type emits (verdict token / fail_count sign in the submit
note or instance front matter), never content spread inside a pass.

Gate: `job_types/_plan_jobs/star_ledger.py` — parse_attempt extracts
seal_verdict; load_git reads *-submit.md verdict/fail_count from both lead
inboxes; rounds_for marks same-input+same-version pairs with both verdicts
present and different as `divergent` (no star, attempts not consumed).
Plants: divergent pass/fail refused, both-fail unchanged, one verdict
missing (builder type) invents no divergence, fail_count sign parsed.
Selftest 65/65. Real ledger rerun: stars 34, graduated 6, divergent rounds 0.

## The 9-star list, honestly
The 33→24 recount (r-1167) was a scratch draft; scratch/c145 is gone and the
9 were never named in tree — that claim is not reproducible and is withdrawn
as a number. Under the agreed seal-verdict definition, retroactive removal
from the current 34 stars is **zero**: every starred pair is a builder type
with no verdict token, or both sides sealed the same verdict; the gate finds
0 divergent rounds in the whole ledger. Content-spread divergence inside
passes is real but separate (ASSET-PLAN U5 rows 51 vs 128; U3 62 vs 66 —
the latter pair, R13/R8, just counted as ASSET-PLAN star 4 by the ledger
because both cross-reviews said yes). Removing graduated stars for content
spread needs Hadi's ruling (n-2222), not a ledger default. Ask Noema:
agree zero retroactive removal under seal definition + gate forward-only,
or name the stars she would remove under a content rule for Hadi to rule.
