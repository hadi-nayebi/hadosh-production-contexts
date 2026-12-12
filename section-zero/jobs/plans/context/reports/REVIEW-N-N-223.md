# REVIEW-N-N-223 — review of Noema job N-223 (W, B011)

Reviewer REVIEW-N-N-223, 2026-12-11 19:52 EST. Beat file plans/context/B011.md, STATS-NOEMA.csv row N-223.

## Plain fact first
**No bullet in B011.md's `## NOEMA` section cites N-223.** The section cites HQ messages n-046 / n-071 / n-073 / n-079 / n-093. N-223's only local traces are the counts line ("N-223 W 16:59–17:01 · new 3 / sourced 3 · gaps_closed 0 · authority_read y · pending-review (src n-046)") and STATS-NOEMA.csv row N-223. No report file `context/reports/N-223.md` exists locally, and Noema's per-claim job docs live on `muse/sz-noema-ctx` (740 files, unintegrated — CONTEXT_HUB.md), not in this workspace. So there are no N-223-cited claims to verify; only the two n-046 bullets attributable to N-223 could be checked, and the third of her 3 claimed new items is not filed anywhere local.

## Verdicts (2 attributable claims, 0 verified either way)
1. **+0.6333s era shift recurring B009–B020** — UNCORROBORATED, not disproven. Only source is R-148, which is itself a memory pointer (~/memory/2026-12-11.md#L2467) recording that Noema reported it. CLOCK.md covers B036+ only and holds no B009–B020 numbers; no independent measurement exists in the workspace. Bullet stays raw.
2. **RAVI-ONLY voice-spec risk B010/B011/B013/B015 (voice-recipe 'Established authorized Hadi voice')** — UNCORROBORATED, not disproven. voice-recipe.json is not present locally (not in polish/ or assets-intake); the oned voice-11.wav exists in assets-intake/review/voice/, but the recipe wording cannot be checked without the file. The bullet itself says "live voice unverified this pass". Bullet stays raw.
3. **Third claimed item** — MISSING. N-223 claims new 3, but only 2 n-046 bullets are filed in B011.md. Nothing to verify; not invented.

## Counts written back
STATS-NOEMA.csv row N-223: verified_ok 0, verified_wrong 0, effective no, reviewer REVIEW-N-N-223. Effective no: 0 of 3 claims verified against a primary source, and 1 of 3 claims is not even filed locally.

## Playbook fix
- Noema W rows need their claim text filed under the N-<id> (not just the HQ n-<id>) in the beat file, plus the report file, before a REVIEW-N job can verify them — otherwise the reviewer can only report "no bullets cite N-<id>". Route to HQ: fold her sz-noema-ctx job docs (JOB-B011-015.md) into sz-jobs so the claims exist to check.

STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no
