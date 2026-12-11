# VER-J0065b: tray ink labels re-review, commit 25af794 (branch muse/sz-p048-traylabels)

**Verdict: PASS.** Both defects from VER-J0065 are fixed. Size now sits 10.8 px from the rim wall, and its S measures 34 px on the frame. LH and MRD are unchanged, the B033 print was re-shot, and identity holds.

Reviewer 9d4bcd6a · 2026-12-11 03:06–03:14 EST · worktree `pipeline/jobs/p048-wt`, read only. Frames are in `pipeline/jobs/VER-J0065b/{A,B,C,Cref}/` (31 from the change, 2 from live). Tools are in `VER-J0065b/tools/` (lock.py, gaps2.py from VER-J0065, with the Size box set to [1073.75,443,85,36.75] and the assets read from p048-wt).

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Validator | PASS | 0 errors, 0 warnings, 107 beats, smoothness hits 0 |
| 2a | Size rim clearance | PASS | Ink to green rim is **10.8 px** on every frame from 4005 to 7200 (fade end to 240 s). Previously 1.0 |
| 2b | Size vs objects | PASS | Minimum ink-to-object distance (boats, chips, leaders, rays) **23.0 px** at 4560 (B025 yacht bow). Other frames: 33.0 (4005/4100), 46.5 (4400/4500/5900–7200), 34.4 (4680–5878). The yacht shadow sits below the baseline and stays clear (`crops/size_yacht4x_4560.png`) |
| 2c | Size cap | PASS | Dark-ink S on frame 5400: rows 444–477 = **34 px** (word ink 35 px rows 444–478, cols 1075–1157). Worker reported 35, same within threshold |
| 2d | Contrast | PASS | Size 7.08–7.40 on every fully visible frame (4003 onward). LH 6.17–6.43, MRD 5.90–6.61 |
| 2e | Lock / fade | PASS | Size centroid (1115.0–1115.2, 464.3) on all 25 visible frames, with no motion or pop. Fade-in is monotonic: cr 1.00 / 1.16 / 1.71 / 2.95 / 5.23 / 7.13 / 7.40 at frames 3993 / 3995 / 3997 / 3999 / 4001 / 4003 / 4005. Hand-off 5874–5878 is steady |
| 3 | Look | PASS | Dark ink straight on the tray with no plaque. Grid lines run behind the letters, and the word is keystoned with the tray plane (`crops/size_zoom4x_4500.png`, `_5400`, `_6322`, `_7200`) |
| 4 | LH / MRD unchanged | PASS | Asset sha1 is byte-identical to 61d89df (LH 0c020a20de20, MRD 63b6bbf82604). Centroids are the same as VER-J0065: LH (432.6–432.7, 279.0), MRD (424.4–425.1, 592.1). Rim 52.0 / 25.3 px. Object gaps by mask: LH ≥12 px, MRD ≥14 px (the J0065 eye-check notes about tight chips still apply; optional, not a fail) |
| 5 | B033 print | PASS | Snapshot asset changed (1a964de3 → 561c79cb). Frames 6400 / 6570 / 6700 show handwritten labels, Size at its new left position with a clear gap to the rim, and no plaques (`crops/print_size_6x.png`, `crops/print_6400_6570_6700.png`, `B/06570.png`) |
| 6 | Identity | PASS | md5 matches live pipeline/wt: frame 900 9c5453fc5615…, frame 3750 ce8030ef2945… |
| 7 | 412 px | PASS | All three labels readable (`crops/portrait412_7200.png`) |

Optional carry-over (not failing): widen the LH↔longship and MRD↔speedboat chip gaps toward 8 px edge-to-edge by eye if the word map gets re-spaced (P003).
