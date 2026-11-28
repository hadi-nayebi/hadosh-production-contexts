# r3 work queue

The hourly scheduled run and live sessions both work from this file. Take the first item that isn't done and isn't blocked, finish a verified increment, tick it, add a line to the log, then commit and push.

**Status keys:**
- `[ ]` open
- `[~]` in progress (note the session and the hour)
- `[x]` done (with the commit)
- `[B]` blocked (by what)

## Every run, before the queue

Re-read `reviews/*-verbatim.md` sentence by sentence and check that each request maps to a point in the review checklist and to a beat in `PLAN.md`. Fix any gap in the plan first, and log it. While waiting on Codex, use spare time to tighten the plan against the verbatim feedback.

## Queue

1. [x] Standards, skills, review notes, scene decisions, asset audit (cad1566 and earlier)
2. [x] Beat sheet and timeline from the voice track: `tools/beats.py`, `plan/beats.json`, `plan/timeline.json`
3. [x] r3 shot plan (`PLAN.md`) and asset request (`plan/asset-request.json`), posted to Codex in HQ.json
4. [x] E8: `tools/audit.mjs` plus a compiler audit pass (`window.film.audit`) enforce T1–T3, T5, L1–L3 and I3 on the sizes actually drawn, with thresholds in video.json `standards`. On r2 it fails at P9 (2024/2026 at 17 u against 33 u) and P14 (analogy labels outside title-safe), as required. Nodes take `tier` (T1/T2/T3), `role: "texture"` and `strokeRole`.
5. [x] E9: `mix.py --stems` writes each bus and the clip map. `tools/audioqa.py` checks, per voice and agent clip, speech minus each other stem separately (A3), effect onsets near speech (A5), continuous beds from the effects stem's floor (A6) and loudness (A1); thresholds are in video.json `standards.audio`. The master target is now −14 LUFS / −1 dBTP. On r2 it fails 18 clips on effects (L18 at 16.2 dB, L24 at 17.1 dB), finds the beds (agent static 0.6–7.9 s, Unit 2 hum 42–78 s, Unit 3–4 room tone 89.5–151.8 s) and the −16.1 LUFS loudness, matching Hadi's review.
6. [ ] E1: layer `depth` (parallax, scale under dolly, haze, contrast, cached depth-of-field blur), then a test scene with 3 plates (I8).
7. [ ] E3/E4: image `frames` sequences and `blend` modes.
8. [ ] E2: bird agents (sprite wing poses by flap phase, heading orientation, topological 7-neighbour kNN, turn-rate limit), then a test murmuration and text formation, using the U1-starling-sheet placeholder until the real strip arrives.
9. [ ] E5: `lights` node (window rectangles, ignition, flicker), plus a window-finder tool for facade plates.
10. [ ] E6: `tools/strokes.py` (skeletonize handwriting-font glyphs into stroke paths). Build and test it on Crimson Text Italic now; switch to the `hand-chalk` font when it arrives.
11. [ ] E7: rewrite `build_u1.py` … `build_u4.py` into `cut/plan/build/` to read `beats.json` and `timeline.json`, following `PLAN.md` beat by beat.
11b. [x] Placeholders: `tools/placeholders.py` wrote 74 labelled placeholders (images at the requested size and alpha; silent sound effects; a 1 s music stand-in) at the exact paths Codex delivers to. Nothing in the queue waits on assets. The gate fails while any placeholder remains (R4).
12. [~] Asset intake (running log in `ASSETS-r3-audit.md`; 13 of 77 delivered and accepted so far): as Codex delivers, check each file (size, alpha, matching light and angle), record it in `ASSETS-r3-audit.md`, and ask for a redo if it fails.
13. [ ] Unit 1 build (against placeholders until assets land), then stills at the busiest moment of each beat at full size, then 25%-scale and phone-width review.
14. [ ] Unit 2 build and stills
15. [ ] Unit 3 build and stills
16. [ ] Unit 4 build and stills
17. [ ] Mix: music and effects per §4 of `PLAN.md`; measure with `qa.py`.
18. [ ] Full render (per-unit files, concat with `-c copy`, mux).
19. [ ] Review gate (`video-review-gate`, ideally a fresh agent), written to `reviews/r3-gate.md`. Fix and repeat until it passes.
20. [ ] Deliver: send the master to Hadi in chat, post the 720p proxy and the gate result in `HQ.json`.

## Waiting on Codex

| Request | Posted | Status |
|---|---|---|
| Voice takes L01, L13, A1 | 2026-11-28 | **delivered and accepted** (f90ab83) |
| U1 images (10) | 2026-11-28 | **delivered and accepted** (2f03519) |
| U2 (27), U3 (20), U4 (5) images, font, music, 12 sound effects | 2026-11-28 | waiting |

If a request is still waiting more than 6 hours after Codex's next scheduled run, post a reminder in `HQ.json` naming the missing IDs, and say so in the run's final message so Hadi can push Codex.

## Log

- 2026-11-28 21:45Z: queue created; items 1–3 done.
- 2026-11-28 22:00Z: item 4 (E8 audit) done by the live session; item 5 is next.
- 2026-11-28 22:10Z: verbatim review ledger added; a sentence-by-sentence pass found two partly captured points, now P21 (symbol size) and P22 (board colour), with STANDARDS I9 and plan updates.
- 2026-11-28 22:20Z: placeholders for all 74 requested assets; ChatGPT handoff written for Hadi; nothing in the queue blocks on assets now.
- 2026-11-28 22:35Z: item 5 (E9 audio checks) done by the live session; item 6 (E1 depth layers) is next.
- 2026-11-28 22:50Z: intake of the three voice takes and the 10 U1 images, all accepted; `tools/timeline.py` and `plan/gaps.json` added; timeline regenerated (149.6 s).
