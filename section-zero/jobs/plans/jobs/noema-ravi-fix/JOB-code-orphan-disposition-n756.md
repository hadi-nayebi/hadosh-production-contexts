---
id: N-756
beat: ALL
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

# N-756 CODE ALL — orphan-dirs disposition proposal

Source: JOB-code-orphan-dirs-n748.md. Proposal only — nothing deleted,
moved, or edited in `integrated/`. Sizes/counts re-measured 2026-12-11
(`du -sb`, `find -type f`, `grep -c/-rc` vs root
`integrated/section-zero-b001-035.final.json` + 7 chunks
`integrated/section-zero/b*.json`).

## Claims / proposals (3)

1. **integrated/chips-b031-035 — WIRE, then delete mirror.**
   179,340 bytes, 16 files: 14 `.webp` (72,876 B total, 3,040–7,358 B each)
   under `assets/opening/muse/final/`, `layout.json` (10,341 B),
   `layout-proof-1280x720.png` (96,123 B).
   Evidence: root has 28 `assets/opening/muse/final/chip-` src lines
   (14 chips × 2) and 14 `chips-b031-035` note lines; chunks 0 webp paths;
   `integrated/assets/opening/` does not exist — so root's exact src paths
   resolve to nothing in this tree. `layout.json`/proof: 0 refs root+chunks.
   Proposal: copy/move the 14 webp to `integrated/assets/opening/muse/final/`
   (exact root src), verify in player, keep `layout.json`+proof as layout
   source/proof until wiring verified, then delete the mirror dir.
   Do NOT delete before wiring — these are the only copies in the tree.

2. **integrated/tilt-canoe — DELETE candidate, KEEP until Ravi rules.**
   614,250 bytes, 1 file: `section-zero-b001-035.tilt-snap.json`.
   Evidence: `tilt-canoe`/`tilt-snap` refs root=0, chunks=0 (re-verified;
   `tilt` content hits are scene wording, not path refs). Near-duplicate of
   root final (613,153 B) but not identical: 308 diff lines.
   Proposal: delete after Ravi confirms the 308-line delta holds no unique
   intended tilt-snap state worth merging into root; if it does, wire/merge
   that delta first, then delete. No action taken here.

3. **integrated/assets — KEEP (wired, not orphan).**
   15,925,274 bytes, 21 files: `audio/voice/placeholder-ravi/B011–B031_ravi.wav`
   (206,740–1,122,708 B each, contiguous).
   Evidence: `placeholder-ravi` chunk refs b001-005:6, b006-010:4,
   b011-015:5, b016-020:5, b021-025:5, b026-030:6, b031-035:11 (42 total);
   root reaches them via its 7 chunk includes (N-748: each basename chunks=1).
   Proposal: keep as-is; no wire/delete. Open gap (from N-748, not a claim):
   chunks reference placeholder-ravi wavs beyond B031 absent from this dir.

## Verdict
Wire: chips-b031-035 webp (then delete mirror). Delete-after-ruling:
tilt-canoe. Keep: assets. Awaiting Ravi ruling; no self-review.
