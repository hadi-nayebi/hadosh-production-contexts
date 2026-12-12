---
id: N-766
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

# N-766 CODE ALL — orphan disposition verify (of N-756)

Independent python re-check 2026-12-11 vs `integrated/` + root
`section-zero-b001-035.final.json` (613,153 B) + 7 chunks
`integrated/section-zero/b*.json`. Nothing deleted/moved.

## Claims (3) — all dispositions CONFIRMED, none wrong

1. **chips-b031-035 WIRE then delete mirror — correct.**
   Exists, 16 files, 179,340 B: 14 webp under
   `assets/opening/muse/final/` (3,040–7,358 B), `layout.json` 10,341 B,
   `layout-proof-1280x720.png` 96,123 B. Root: 28 lines/occurrences
   `assets/opening/muse/final/chip-`, 14 lines (28 occ) `chips-b031-035`;
   chunks 0/0. `integrated/assets/opening/` absent → root srcs unresolved.
   `layout.json`/`layout-proof`: 0 refs root+chunks. Do-not-delete-before-wire stands.

2. **tilt-canoe DELETE-after-Ravi-ruling — correct.**
   Exists, 1 file, 614,250 B `section-zero-b001-035.tilt-snap.json`.
   `tilt-canoe`/`tilt-snap`: 0 refs root+all chunks. Diff vs root: 308 lines,
   not identical. Keep-until-ruling stands.

3. **assets KEEP (wired) — correct.**
   Exists, 21 files, 15,925,274 B, `B011–B031_ravi.wav` contiguous
   (206,740–1,122,708 B). `placeholder-ravi` refs: root 0, chunks
   6/4/5/5/5/6/11 = 42 total. Not orphan.

## Verdict
No wrong dispositions found; N-756 numbers reproduce exactly.
Awaiting Ravi ruling/wiring; no self-review, plan_ready no.
