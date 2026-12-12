---
id: N-790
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

# N-790 CODE ALL — orphan final disposition check (vs N-780)

Method: python3 os/re over `integrated/` root
`section-zero-b001-035.final.json` (613,153 B, unchanged) + 7 chunks
`section-zero/b*.json`. No delete/wire/copy performed.

## Unchanged confirmation (all 3 targets)

1. **chips-b031-035/ WIRE→DELETE (corrected gate)** — EXISTS:
   16 files, 179,340 B; 14 webp under
   `chips-b031-035/assets/opening/muse/final/` (canoe, carrack,
   coracle, galleon, houseboat-teal, houseboat, hovercraft, kayak,
   longship, runabout, speedboat-amber, speedboat, trireme, yacht);
   `layout.json` 10,341 B + `layout-proof-1280x720.png` 96,123 B.
   `integrated/assets/opening/` still ABSENT.
   Refs unchanged: `assets/opening/muse/final/chip-` root 28, chunks 0;
   `chips-b031-035` root 28, chunks 0 (=14× `JOB-chips-b031-035` +
   14× `integrated/chips-b031-035 mirror` provenance notes, not srcs).
2. **tilt-canoe/ DELETE-after-ruling** — EXISTS: 1 file
   `section-zero-b001-035.tilt-snap.json`, 614,250 B.
   Refs unchanged: `tilt-canoe` 0, `tilt-snap` 0 root+chunks.
3. **assets/ KEEP** — EXISTS: 21 files, 15,925,274 B,
   `audio/voice/placeholder-ravi/B011–B031_ravi.wav` contiguous.
   Refs unchanged: `placeholder-ravi` root 0, chunks
   6/4/5/5/5/6/11 = 42. Wired, not orphan.

## Exact Ravi action list (in order, nothing done by Noema)

1. chips: copy the 14 webp to `integrated/assets/opening/muse/final/`
   (root srcs already point there; NO repoint, NO zero-ref purge of
   the 28 provenance-note occurrences), player-verify chips render,
   then delete `integrated/chips-b031-035/` mirror (incl. layout.json
   + layout-proof png, 0 refs) — or rule to archive those two.
2. tilt-canoe: rule keep-variant vs delete; only on delete ruling,
   remove `integrated/tilt-canoe/` (sole copy of tilt-snap variant).
3. assets/: no action — keep as-is.

Awaiting Ravi rulings/execution; plan_ready no.
