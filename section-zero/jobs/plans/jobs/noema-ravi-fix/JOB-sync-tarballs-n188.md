---
id: N-188
row: sync
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: 2026-12-11 16:52 EST
attempts: 1
report: JOB-sync-tarballs-n188.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: 16:49
end: 16:52
branch: muse/sz-jobs
---

# N-188 sync tarballs oned+computer+glaze

Source: HQ r-025 (15:35 EST) / r-026 (15:46 EST), Drive Section Zero folder.
Downloaded 16:49–16:52 EST to `~/workspace/section-zero/assets-intake/`:
- oned.tar.gz 100,054,878 B sha256 f8e79be3b8a8d9372ec184fd7f28c80fbc3ba09c8c473c51f32368f127767530
- computer.tar.gz 35,413,405 B sha256 ad4eeac52163445e4c679c688615cc31e609571855001e7ffbb694934366983a
- glaze.tar.gz 35,332,665 B sha256 a8547fadd95e7cd3b109476036049d5783cd0df5a6f1f19ed83fd1c92861e949

Extracted (tar ownership warnings only, files written):
- `assets-intake/oned/` 112M, 1269 files, 60 dirs (README.md, *.blend, assets/, beat-pdfs/, direction/)
- `assets-intake/computer/` 39M, 107 files (render.py, notes.py, fleet.py, purpose_return.py, home_space.py…)
- `assets-intake/glaze/` 40M, 70 files (early.mp4, map.mp4, spatial.py, source/, scene/)

Sizes match r-026 (112M/39M/40M). W/CODE primary now present locally; preflight per row still applies. print2-b040 not in these (r-025).

STATS: N-188,ALL,DOC,16:49,16:52,3,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y
