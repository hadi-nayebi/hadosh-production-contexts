---
id: N-664
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:16 EST"
branch: muse/sz-jobs
---
# N-664 DOC audit: dangling-asset census

Read-only grep of `JOB*.md` in ravi-fix/ only (564 files at snapshot); no project code run. ARC-tag: cross-cutting referential integrity. Dedup vs N-657 (validator gate absence / seeded T2 test): this is the instance census + taxonomy, not the gate claim. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Literal "dangling" census = 1 concrete instance in 564 files.** `dangling` appears in only 2 files / 3 hits; 2 hits are N-657's own meta-discussion, leaving exactly one recorded dangling reference: B035 `speedboat-ring-pulse` listed in beat layer props but occurring exactly once in the fragment — no such node/signal exists (JOB-ctx-code-b035-n474:27). Any TLDR implying a known dangling-asset backlog is unsupported: the corpus records one, and absence of the word elsewhere proves only that nobody grepped for it, not that refs resolve.
2. **The same defect hides under 5+ synonyms, 48 files in union, no shared registry.** `orphan` 6 files/8 hits, `phantom` 15/23, `nonexistent` 10/11, `asset.*MISSING` 18/19, `not exist` 22/23, `unresolved` 49/51; union of dangling|orphan|phantom|nonexistent|asset-MISSING = 48 files. Concrete non-"dangling" instances include orphan intake mapping `five/098.wav` unverified against X1 removal (JOB-ctx-code-b098-n358:27) and orphaned B102 inset setup after B100/B101 cut (JOB-ctx-code-b100-n360:26). A grep for any one term undercounts by ~8–48×; census must be by union + manual class, or it is fake precision.
3. **Three classes must not be merged, or cleanup breaks the film.** (a) Accidental dangling ref → fix/remove (B035 pulse prop). (b) Orphaned-but-real asset/setup → ruling needed, never auto-wire (five/098.wav: "do not wire into any beat"; B102 insets need re-authored opening). (c) Intentional phantom ids → preserve exactly (B069/B070 zero-length ids keep neighbours stable, JOB-ctx-code-b069-n329:29; renumbering shifts B071+ refs). A single "delete dangling assets" pass applied across classes deletes (c) and wires (b) — both recorded as defects. Registry rows need `class: dangling|orphan|phantom` + disposition before any deletion job is dispatched. plan_ready=no until Ravi adopts the taxonomy/registry.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-664,ALL,DOC,18:16,18:17,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
