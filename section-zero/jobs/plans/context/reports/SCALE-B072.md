# B072 — small job report (OBSERVE review, no push)
- beat: B072
- plan_ready: no
- sources_read: ~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B072.md (29 lines); ~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md (ARC step); neighbors B071.md/B073.md for duplicate diff

## 3 sourced claims (exact src lines)
1. ARC step served = ARC-9 House tour (B06x–B077 range includes B072): house sequence duplicates boat sequence.
   - exact: `| 9 | House tour | Coming back, new concepts get added. A second tour on the house side, same way as the boat side, making other things like bricks/materials. The sequence duplicates itself once with the house. | | B06x–B077 |`
   - src: HADI_ARC_20261211-1635.md:L32 (cite per L14: `src: hadi-chat 2026-12-11 16:35 ARC-9`)
   - 13-arrow constraint for this house pass: exact `2D → 3D local maps (adding one dimension) happen twice: once for boats, once for houses. Start with fewer arrows, introduce one or more, always end at 13.` — src: HADI_ARC_20261211-1635.md:L44
2. Only beat-specific content is proposed narration, unsourced/raw — NOT verified:
   - exact: `- **narration**: From this distance, the individual homes almost overlap. We can trace their shared direction back to the same origin as the boats. — src: none — pass: ? — maturity: raw`
   - src: B072.md:L11
3. Not in live video / nothing stable:
   - exact: `- Not in the live video (live head muse/section-zero-polish). Nothing stable yet.`
   - src: B072.md:L7 (under `## STABLE — in the live video now`, B072.md:L5)

## Gaps (all OPEN)
- W: exact `- **gaps[0]**: W pass: ChatGPT intake sources not read — src: none — pass: ? — maturity: raw` — B072.md:L16
- C: exact `- **gaps[1]**: C pass: cut frames not keyed — src: none — pass: ? — maturity: raw` — B072.md:L17
- H: exact `- **gaps[2]**: H pass used memory only; main-chat transcripts not re-read (time cap) — src: none — pass: ? — maturity: raw` — B072.md:L18
- No ARC-step tag on B072 PROPOSED rows (required: HADI_ARC L15 `A beat's PROPOSED rows say which ARC step they serve. A beat that serves no ARC step is a GAP.`); ARC-9 assignment above is inferred from beat range L32, not stated in B072.md.
- Narration/camera/assets for homes-overlap pull-back unverified against primary W/C; no decision changed, gaps_closed=0.

## Duplicates vs existing
- duplicates=7/8 claims: hadi_direction[0..3] ARC-LOCK/LOOK/CUT-FLOOR/LADDER (B072.md:L12-L15) + gaps[0..2] (B072.md:L16-L18) verbatim identical in B071.md and B073.md (diff-checked this pass; only title/narration/review lines differ).
- Narration (B072.md:L11) unique vs B071/B073 and grep-unique in plans/context/ except B072's own review L28, but src:none so uniqueness ≠ verified.
- Prior review already in file agrees: B072.md:L25-L29 `verdict: NOT plan-ready` / `claims=8 verified_new=0 wrong=0 duplicates=7 gaps_closed=0 plan_ready=no`.

## plan_ready
- plan_ready: no — raw maturity only, sole beat-specific claim unsourced, W/C/H gaps open, 7/8 duplicates, no primary citation, no ARC tag in file. Next: primary W/C pass for B072 narration/camera, add ARC-9 tag, then non-owner re-review.
