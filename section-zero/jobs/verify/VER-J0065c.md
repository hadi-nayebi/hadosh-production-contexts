# VER-J0065c — merge check of 8df0c2a (P048 tray ink labels onto live) — PASS
Job J0095 (REVIEW, agent 113b1077), 2026-12-11 03:22–03:24 EST. Read only, nothing merged.

| Check | Result |
|---|---|
| Parents of 8df0c2a | 25af794 + cc1c9b2 ✔ |
| validate_scene.py in p048-wt2 | 0 errors, 0 warnings, 107 beats, smoothness hits 0 ✔ |
| compare muse/section-zero-polish...8df0c2a | merge base cc1c9b2; exactly 6 files: 3 J0065-ink-*.webp, J0065-snapshot-6322.webp, b021-025.json, b031-035.json ✔ — **behind_by 1, not 0** (see note) |
| b021-025.json + 4 webp blobs vs 25af794 | identical blob SHAs ✔ |
| b031-035.json diff cc1c9b2 → 8df0c2a | only: asset j0065-snapshot-6322 added; beat props entry wordmap-label-* → plane-labels/label-longer-history & label-more-recent (why updated); the two wordmap-label-* children removed (children: []); print-photo asset snapshot-6322 → j0065-snapshot-6322 ✔ |
| Live content kept | line-b033-02 asset, voice-b033-02 node (asset line-b033-02) present; no other deletions in diff ✔ |
| Frame md5 | merge/04500 = after4/04500 (0cde5a06…), merge/05400 = after4/05400 (c58631f0…), merge/07200 = rr/07200 (dc5e176b…) ✔; after4/07200 differs (pre-restart render, as stated) |
| Look 06322 / 07200 | Longer history / More recent designs / Size in black handwritten ink on the tray, no plaques; Size well inside the rim; 07200 speedboat/houseboat highlight intact ✔ |

## Note for merge
Live has moved on since the merge: 43c1a72 (P066/J0090 full-length timeline) is on muse/section-zero-polish and not in 8df0c2a. It touches none of the 6 P048 files (it changes live.js, the root section-zero-b001-035.final.json, B036+ fragments, validate_scene.py), so a merge should be clean, but the merged result must be re-validated (with 43c1a72's validator and root) before going live.
