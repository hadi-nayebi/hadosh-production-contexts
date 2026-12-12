---
id: N-426
row: 0001
beat: B001
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:37 EST"
attempts: 1
report: "primary oned reachable; historical-lock clock conflict flagged; original Beat 1 reading is approved; plan_ready no"
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "2026-12-11 17:35 EST"
end: "2026-12-11 17:37 EST"
branch: muse/sz-jobs
plan_ready: no
---

# N-426 B001 W observe — primary preflight

ARC: ARC-opening-hook (words→numbers without losing meaning; sets up 1D name-tag failure). Read-only text only; no code run. Primary compared against `sz-jobs/section-zero/jobs/plans/context/B001.md`. Not SKIP: primary reachable.

## Claims (max 3, 0 duplicates)

1. **Primary source is oned only; computer/glaze are reachable but out of scope for B001.** `assets-intake/oned/timeline.json` chapter `sentence-01`: firstFrame 0, frameCount 159, sentence “Have you ever wondered how a language model turns words into numbers without losing their meaning?”; same line is line 1 of `assets-intake/oned/transcript.txt`, and timeline assets include `voice-01: assets/voice-01.wav`. By contrast `assets-intake/computer/README.md` scopes that package to “Beats 45–76”, and `assets-intake/glaze/README.md` gives no B001 beat scope (camera-pass/cumulative rebuild only). Preflight PASS for oned; do not source B001 picture/voice from computer/glaze. Duplicate: no (B001.md lists oned items but never excludes the other two packages).
2. **Historical-lock clock conflicts with current clock — do not merge.** `assets-intake/oned/direction/historical-beat-01-lock.json`: LOCKED, approved_by Hadi, 2026-12-01, 153 frames, 5.1 s, final_frame 152, 30 fps. `historical-beats-01-03-lock.json`: frames 0–451 inclusive. Current `timeline.json` instead gives sentence-01 159 frames (0–158) and sentences 01–03 total 159+122+156=437 frames, with sentence-04 starting at frame 437 — matching B001.md live 0–5.267 s, not the 5.1 s lock. The locks are an earlier approved master (hashes recorded there), usable as provenance, never as the current B001 boundary. Defect flagged; unresolved which master any future re-cut must preserve. Duplicate: no.
3. **Beat 1 voice is an approved original reading — do not regenerate/replace.** `assets-intake/oned/README.md` “Approved audio edition”: “Hadi selected the original readings for Beats 1 and 4…” (Beat 18 falling “size” likewise installed with existing timing/music). So B001 `voice-01` is a selected take, not a placeholder; any Ravi-only/voice work touching B001 must treat replacement as a Hadi decision, and re-anchor picture to its actual word timing per `assets-intake/oned/AGENTS.md` if ever changed. Duplicate: no (B001.md records clean take/ncc and approved beats 001–010, not this original-reading selection).

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0; defects: 1 (historical vs current clock)
- plan_ready: no — B001.md C-pass second-by-second picture, film/cut offset, and camera gaps remain open; Ravi review pending. Never self-reviewed.

STATS: N-426,B001,W,2026-12-11 17:35 EST,2026-12-11 17:37 EST,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
