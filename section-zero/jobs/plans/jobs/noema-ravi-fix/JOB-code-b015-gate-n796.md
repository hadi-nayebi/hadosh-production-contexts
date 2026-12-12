---
id: N-796
beat: B015
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---
# N-796 CODE B015 apply-gate checklist (no apply)

Inputs: `JOB-code-b015-verify3-n787.md` (apply-ready YES, gated),
`patch-B015-twice-n778.json`. Targets read-only:
`integrated/section-zero/b011-015.json`,
`integrated/section-zero-b001-035.final.json`. Python re-check this run;
`integrated/` untouched, nothing applied. Ravi applies + reviews.

## Claims (3)
1. Preconditions still hold (python, this run): `beats[4]`=B015,
   on-screen `[galleon,yacht,anything,2,4,8]` (no `twice`), zero
   `twice-word-token` nodes, root cue `b015-twice-second` ABSENT,
   `station-yacht > children[4]=folding-rule` with exact child order
   `[ruler-cast-shadow,brass-fixed,brass-turning-hinge,brass-equal-span-1,brass-equal-span-2,matching-brass-span-1,matching-brass-span-2,registered-pin]`,
   opacity `[[80.9533333333,1],[81.2033333333,0]]`. Caption unchanged
   source: 2x `twice` total, 1x quoted `"twice"` (sentence 2) — patch
   has no caption op, so no duplication. All patch preconditions PASS.
2. Asset/cue ops still clean: source
   `integrated-v5/assets/opening/muse/final/token-twice-b015.webp`
   sha256 `e6d8543c3c64e6ec59fa46881c94d684f3afe57e3bef36b0e6eacb5d2b6649ea`
   matches patch; `token-twice-b015` ABSENT from root assets; copy dest
   `integrated/assets/opening/muse/final/token-twice-b015.webp` ABSENT
   (no overwrite). Ops sequence intact:
   `copy_asset_file, register_asset, add_cue(78.912),
   append_on_screen_text(twice), insert_node(index=7, before
   registered-pin)`; no caption op.
3. Gate remains Ravi-only: apply in op order, abort on any precondition
   mismatch above; then post-apply player-check 78.912/79.5/80.9/81.1
   for legibility/collision, `registered-pin` on top (index 8 after
   insert), caption still single copy, on-screen ends `...,8,twice`.
   Minor open item from N-787: register entry extra `note` field vs
   typical `{src,sha256}` — Ravi confirms harmless. Not applied here.

## Verdict
Gate checklist ready; preconditions hold as of this run. Apply is
Ravi's. gaps_closed 0, plan_ready no.
