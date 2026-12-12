---
id: N-808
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

# N-808 CODE ALL — orphan gate recheck (vs N-799)

Method: read `JOB-code-orphan-gate-n799.md`; python3 os/glob counts over
`integrated/` root `section-zero-b001-035.final.json` (613,153 B) + 7 chunks
`section-zero/b*.json`. No delete/wire/copy performed.

## Dispositions unchanged — confirmed (byte-identical to N-799)

1. **chips-b031-035/ WIRE→DELETE** — EXISTS 16 files, 179,340 B;
   14 webp `chip-{canoe,carrack,coracle,galleon,houseboat-teal,houseboat,
   hovercraft,kayak,longship,runabout,speedboat-amber,speedboat,trireme,
   yacht}.webp` + `layout.json` + `layout-proof-1280x720.png`.
   `integrated/assets/opening/` still ABSENT.
   Refs: `assets/opening/muse/final/chip-` root 28, chunks 0×7;
   `chips-b031-035` root 28, chunks 0×7 (provenance notes, not srcs).
2. **tilt-canoe/ DELETE-after-ruling** — EXISTS 1 file, 614,250 B
   (`section-zero-b001-035.tilt-snap.json`).
   Refs: `tilt-canoe` 0, `tilt-snap` 0 root+chunks.
3. **assets/ KEEP** — EXISTS 21 files, 15,925,274 B.
   Refs: `placeholder-ravi` root 0, chunks 6/4/5/5/5/6/11 = 42. Wired.

No drift since N-799/N-790.

## Gate checklist for Ravi (unchanged, nothing done by Noema)

- [ ] chips: copy 14 webp → `integrated/assets/opening/muse/final/`
      (root srcs already point there; NO repoint; do NOT purge the 28
      provenance-note occurrences as if zero-ref srcs)
- [ ] chips: player-verify chips render at wired path
- [ ] chips: only then delete `integrated/chips-b031-035/` mirror
      (incl. layout.json + layout-proof png) or rule to archive those two
- [ ] tilt-canoe: rule keep-variant vs delete; delete
      `integrated/tilt-canoe/` only on delete ruling (sole tilt-snap copy)
- [ ] assets/: no action — keep as-is (42 wired refs)

Gate BLOCKED on Ravi ruling/execution; plan_ready no.
