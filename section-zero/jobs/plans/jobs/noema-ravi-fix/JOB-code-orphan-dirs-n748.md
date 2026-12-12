---
id: N-748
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

# N-748 CODE ALL — orphan dirs in integrated/

Scope (read-only, integrated/ not edited): `integrated/chips-b031-035`,
`integrated/tilt-canoe`, `integrated/assets` vs root
`integrated/section-zero-b001-035.final.json` and chunks
`integrated/section-zero/b001-005.json` … `b031-035.json` (7 files).
Method: `find -type f` counts; `grep -c`/`grep -r` per dir name and per basename.

## Claims (3)

1. **chips-b031-035 — MIRROR, not wired by exact path (16 files).**
   14 `.webp` + `layout.json` + `layout-proof-1280x720.png`.
   Each of 14 webp basenames: root=2 lines, chunks=0 (chunk b031-035 has
   41 `chip-` id lines, 0 `.webp` paths). Root src paths are
   `assets/opening/muse/final/chip-*.webp`, but `integrated/assets/opening/`
   does not exist; the files exist only under
   `chips-b031-035/assets/opening/muse/final/`. The only exact
   `chips-b031-035` refs in root are 14 note lines ("file in
   integrated/chips-b031-035 mirror", lines 7469–7534), 0 in chunks.
   `layout.json` and `layout-proof-1280x720.png`: root=0, chunks=0 — orphan.
   So: content referenced, location orphaned/mirrored; exact-path wiring absent
   in this tree (may resolve elsewhere — Ravi to rule).

2. **tilt-canoe — ORPHAN (1 file).**
   `section-zero-b001-035.tilt-snap.json` (a full b001-035 config copy).
   `tilt-canoe`, `tilt-snap`, and the basename: root=0, chunks=0.
   Nothing references it; root includes only `section-zero/b*.json` chunks.

3. **assets — WIRED via chunks (21 files).**
   21 `.wav`, all `assets/audio/voice/placeholder-ravi/B011–B031_ravi.wav`
   (B011–B031 contiguous). Each basename: root=0, chunks=1
   (`placeholder-ravi`: root=0 lines, chunks=42 lines across 7 chunk files).
   Root reaches them only through its 7 `section-zero/b*.json` includes.
   No orphan wav in this dir; conversely chunks reference placeholder-ravi
   wavs beyond B031 (e.g. B001–B010, B032+) that are absent here — noted,
   not counted as a claim.

## Verdict
Orphan: tilt-canoe (1/1), chips layout/proof (2/16).
Mirror-not-exact-wired: chips webp (14/16).
Wired: assets wav (21/21, via chunks only).

No self-review; reviewer: ravi.
