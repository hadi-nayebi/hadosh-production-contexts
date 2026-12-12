---
id: N-775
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

# N-775 CODE ALL — orphan disposition action list for Ravi

Source: N-766 (verified N-756). Paths relative to `integrated/`.
No deletion/move performed by Noema; `integrated/` untouched.
Execute in order 1→2→3; each DELETE gated as stated.

## 1. WIRE, then DELETE mirror — `chips-b031-035/` (16 files, 179,340 B)
Root `section-zero-b001-035.final.json` has 28 occ
`assets/opening/muse/final/chip-` + 28 occ `chips-b031-035`;
chunks `section-zero/b*.json` 0/0; `assets/opening/` absent → unresolved.
- [ ] Ravi: copy these 14 webp to `assets/opening/muse/final/` (create dir):
  `chip-canoe.webp chip-carrack.webp chip-coracle.webp chip-galleon.webp
  chip-houseboat-teal.webp chip-houseboat.webp chip-hovercraft.webp
  chip-kayak.webp chip-longship.webp chip-runabout.webp
  chip-speedboat-amber.webp chip-speedboat.webp chip-trireme.webp
  chip-yacht.webp` (from `chips-b031-035/assets/opening/muse/final/`)
- [ ] Ravi: repoint root's 28 `chips-b031-035` occ to wired
  `assets/opening/muse/final/chip-*.webp` srcs; confirm 0 remaining
  `chips-b031-035` refs in root+7 chunks, all 14 srcs resolve on disk.
- [ ] ONLY after above verified in player: delete whole mirror
  `chips-b031-035/` incl. unreferenced `layout.json` (10,341 B) +
  `layout-proof-1280x720.png` (96,123 B), 0 refs root+chunks.
- ⛔ Do NOT delete before wire — sole copy of the 14 chip images.

## 2. DELETE only after Ravi ruling — `tilt-canoe/` (1 file, 614,250 B)
- [ ] Ravi ruling required first: keep-as-variant or delete
  `tilt-canoe/section-zero-b001-035.tilt-snap.json`.
  Evidence: `tilt-canoe`/`tilt-snap` 0 refs root+all chunks; differs
  from root `section-zero-b001-035.final.json` (613,153 B) by 308 lines,
  not identical — deletion loses that variant, hence ruling gate.
- [ ] If ruling=delete: remove `tilt-canoe/`; re-grep root+chunks = 0.
  If ruling=keep: rename/document as variant, no action by Noema.

## 3. KEEP — do not touch — `assets/` (21 files, 15,925,274 B)
- `assets/audio/voice/placeholder-ravi/B011_ravi.wav` … `B031_ravi.wav`
  contiguous, wired: `placeholder-ravi` refs chunks 6/4/5/5/5/6/11=42,
  root 0. Not orphan. No wire/delete action.

## Verdict
3 actions: 1 WIRE→DELETE-mirror, 1 DELETE-after-ruling, 1 KEEP.
Awaiting Ravi execution/ruling; no self-review, plan_ready no.
