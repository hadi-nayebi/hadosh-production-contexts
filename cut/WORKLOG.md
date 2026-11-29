# r3 work queue

The hourly scheduled run and live sessions both work from this file. Take the first item that isn't done and isn't blocked, finish a verified increment, tick it, add a line to the log, then commit and push.

**Status keys:**
- `[ ]` open
- `[~]` in progress (note the session and the hour)
- `[x]` done (with the commit)
- `[B]` blocked (by what)

## Source of truth

`cut/index.html` is the only compiler source; edit it directly. The r2 unit builders are kept for reference in `cut/plan/build/r2-reference/` (they read r2 cue tables; r3 builders go in `cut/plan/build/`). Hadi reviews audio by ear when asked: send him the WAVs.

**Locked (do not change without Hadi's explicit request):** the Unit 1 opening sound, `plan/locked/u1-radio.json` (approved 2026-11-28 21:54 ET). `build_u1.py` and `tools/synth_audio.py` refuse any change to its tuner spec, its render, or the pause before the narrator.

**Log times:** take them from `date -u` or the commit time, never from memory.

## Every run, before the queue

Re-read `reviews/*-verbatim.md` sentence by sentence and check that each request maps to a point in the review checklist and to a beat in `PLAN.md`. Fix any gap in the plan first, and log it. While waiting on Codex, use spare time to tighten the plan against the verbatim feedback.

Asset intake: Codex uploads only to the shared Google Drive folder `R3 production assets` (AGENTS.md, asset transfer protocol). Each run, search it for files newer than the last intake. Download each with the Drive connector (files under 10 MB; larger PNGs arrive as `-L`/`-R` halves to rejoin). Check it against the request, copy it over its placeholder, record it in `ASSETS-r3-audit.md`, and commit.

## Queue

1. [x] Standards, skills, review notes, scene decisions, asset audit (cad1566 and earlier)
2. [x] Beat sheet and timeline from the voice track: `tools/beats.py`, `plan/beats.json`, `plan/timeline.json`
3. [x] r3 shot plan (`PLAN.md`) and asset request (`plan/asset-request.json`), posted to Codex in HQ.json
4. [x] E8: `tools/audit.mjs` plus a compiler audit pass (`window.film.audit`) enforce T1–T3, T5, L1–L3 and I3 on the sizes actually drawn, with thresholds in video.json `standards`. On r2 it fails at P9 (2024/2026 at 17 u against 33 u) and P14 (analogy labels outside title-safe), as required. Nodes take `tier` (T1/T2/T3), `role: "texture"` and `strokeRole`.
5. [x] E9: `mix.py --stems` writes each bus and the clip map. `tools/audioqa.py` checks, per voice and agent clip, speech minus each other stem separately (A3), effect onsets near speech (A5), continuous beds from the effects stem's floor (A6) and loudness (A1); thresholds are in video.json `standards.audio`. The master target is now −14 LUFS / −1 dBTP. On r2 it fails 18 clips on effects (L18 at 16.2 dB, L24 at 17.1 dB), finds the beds (agent static 0.6–7.9 s, Unit 2 hum 42–78 s, Unit 3–4 room tone 89.5–151.8 s) and the −16.1 LUFS loudness, matching Hadi's review.
6. [x] E1: layer `depth` (parallax, scale under dolly, Koschmieder haze, contrast, depth-of-field blur with a `focus` camera track for rack focus), constants in STANDARDS I10 and video.json `depth`. Blurred layers are drawn and blurred at reduced resolution (same image, mean difference 0.26/255; 1.22 → 0.82 s per motion-blurred 1080p frame). Test film `tests/depth/` built from the delivered U1 plates (sky d 8, clouds 6, far skyline 4, mid skyline 2.5, room set 1; pull-back then rack focus to the skyline). `?video=` / `--video` load any film. (hourly run 2026-11-28 22:35Z, commit 67e9ad1)
7. [x] E3/E4: image `frames` (asset-id list chosen by a `frame` track; fractional values crossfade, or a hard swap with `frameMode: "step"`) and named `blend` modes (screen, add, multiply, overlay, soft-light). Tested in `tests/frames/` on the real U1 radio (dial glow with additive blend, needle travel) and the paper placeholders. video.json `easings` gains the plan's signature, enter and exit curves.
8. [x] E2: bird agents. Swarm `flock.topo: k` (alignment and cohesion over the k nearest, separation metric), forces `minSpeed` and `turnRate` (flight envelope for free-flying agents), population `shape: "sprite"` with `sprite {asset, frames, flapHz, glide}` drawn from the real U1-starling-sheet, oriented to a smoothed heading and mirrored when flying left, and `impulse.mode: "tangent"` for releasing a formed shape. Test film `tests/flock/` (built by `tests/flock/build.py`): "Both bids compared." breaks into birds, 1,800 birds murmurate over the U1 dusk plates, form "3.2 quadrillion" (130 u glyphs, legible at 25% and 390 px), then release along the tangent and regather. validate and audit pass (test 0–13 s at 0.1 s; Unit 1 0–44.6 s). (hourly run 2026-11-28 23:33Z, commit a1b277c)
9. [x] E5: `lights` node: rects or a `data` asset; wave, random or index ignition with a ramp, flicker and level range. With `litAsset`, each window reveals a lit twin plate's real pixels. `tools/find_windows.py` finds windows on a plate, and with `--lit` it takes them exactly from the twin's difference. Tested in `tests/lights/` on U1-skyline-mid: colour fills look fake, and detection on a generic skyline needs curating, hence the lit twin. U2-facade-A-lit requested from Codex.
10. [x] E6: `tools/strokes.py` thins each glyph of a font to a skeleton (Zhang-Suen) and traces it into ordered pen strokes (em units). `plan/build/lib.py chalk_text()` turns text into chalk `path` nodes drawn stroke by stroke at handwriting speed (brush ≥ 4 u, L4; size checked against the tier). Tested on Crimson Text Italic. When Codex's `hand-chalk` font arrives: run `tools/strokes.py` on it into `units/04-board/assets/strokes.json`.
11. [~] E7: builder framework `plan/build/lib.py` (timeline- and beat-driven clips, word cues, depth projection) done. `build_u1.py` writes Unit 1 as `units/01-scale/radio.json` (beats 1.0–1.6) and `sky.json` (1.7–1.14), split at the window with the outside plates back-projected so the cut matches. Its picture audit passes (0–44.6 s). E2 is done, so next: the words become birds, the flock forms "3.2 quadrillion" and does the 300×, tenth and ten-laps beats, the hero flies to the decimal point, and the dive into the city. Units 2–4: not started.
11b. [x] Placeholders: `tools/placeholders.py` wrote 74 labelled placeholders (images at the requested size and alpha; silent sound effects; a 1 s music stand-in) at the exact paths Codex delivers to. Nothing in the queue waits on assets. The gate fails while any placeholder remains (R4).
12. [~] Asset intake (running log in `ASSETS-r3-audit.md`; 13 of 77 delivered and accepted so far): as Codex delivers, check each file (size, alpha, matching light and angle), record it in `ASSETS-r3-audit.md`, and ask for a redo if it fails.
13. [~] (live session, 23:43Z: flock beats 1.2–1.14; open from Codex s-codex-024/026/027 and PLAN 1.9: the growth label reads ">300×", not "×300"; `tools/audit.mjs` 0–12 s fails I3 at 3.0, 3.4, 6.2 and 10.3 s (line-like nodes over the radio words A1–A4), already failing at 8f32729) Unit 1 build (against placeholders until assets land), then stills at the busiest moment of each beat at full size, then 25%-scale and phone-width review.
14. [~] (live session, 23:57Z) Unit 2 build and stills
15. [x] Unit 3 build and stills (1be434e, 006d8a0, 2e4544c): take-02 paper and dictionary in; the GOOGLE · 2017 impression stays on the page (I11, s-codex-027); stepped frames are clean cuts; the 3.6 text-birds lift off the shelf rings. Reviewed full size, at 25% (contact sheet) and at 390 px. For the gate: the room→desk handoff is a 0.35 s dissolve matched on the lamp; the plates' desks differ, so it may read as a crossfade.
16. [~] (hourly run 07:49Z) Unit 4 build and stills. Done so far: `units/04-board/assets/strokes.json` from Kalam Regular; `chalk_text` keeps the asked rate (cps includes pen lifts); `tests/chalk/` writes PLAN 4.1's first two lines on U4-board. `plan/build/build_u4.py` first build (4.1 in picture): the dawn flare resolves into U4-classroom, one push to the board (zoom 1.69, the board at 85% of the frame, rail in shot) landing before "series", then the board handwritten at the narration's words: "In this series" (T3 48), "predict the next word" (T1 34) by "another", the arrow (5 u), "the cat sat on the mat" (T2 27), "agents doing jobs" (T1 34) before L25. `review-u4.json` plays it alone; validate and audit pass. Next: 4.1 agent sketch (figure, checklist, wrench), 4.2 timeline on the lower board, 4.3 eraser and chalk title with the hero, chalk effects and sun-shaft dust. `tools/strokes.py` now turns each open stroke top-to-bottom or left-to-right as a hand writes, and drops thinning spurs (319 → 198 strokes; dots on i, j and punctuation kept)
17. [ ] Mix: music and effects per §4 of `PLAN.md`; measure with `qa.py`.
18. [ ] Full render (per-unit files, concat with `-c copy`, mux).
19. [ ] Review gate (`video-review-gate`, ideally a fresh agent), written to `reviews/r3-gate.md`. Fix and repeat until it passes.
20. [ ] Deliver: send the master to Hadi in chat, post the 720p proxy and the gate result in `HQ.json`.

## Waiting on Codex

| Request | Posted | Status |
|---|---|---|
| Voice takes L01, L13, A1 | 2026-11-28 | **delivered and accepted** (f90ab83) |
| U1 images (10) | 2026-11-28 | **delivered and accepted** (2f03519) |
| U2 (27, plus U2-facade-A-lit added 2026-11-29), U3 (20), U4 (5) images, font, music, 12 sound effects | 2026-11-28 | **delivered and accepted** (2c7eb6d, e2aa7f1) |
| U2-sky-night redo at 5760×3240 (take 01 was a 5760×900 strip) | 2026-11-29 07:36Z | waiting |

If a request is still waiting more than 6 hours after Codex's next scheduled run, post a reminder in `HQ.json` naming the missing IDs, and say so in the run's final message so Hadi can push Codex.

## Log

- 2026-11-28 21:45Z: queue created; items 1–3 done.
- 2026-11-28 21:40Z: item 4 (E8 audit) done by the live session; item 5 is next.
- 2026-11-28 21:46Z: verbatim review ledger added; a sentence-by-sentence pass found two partly captured points, now P21 (symbol size) and P22 (board colour), with STANDARDS I9 and plan updates.
- 2026-11-28 21:57Z: placeholders for all 74 requested assets; ChatGPT handoff written for Hadi; nothing in the queue blocks on assets now.
- 2026-11-28 22:16Z: item 5 (E9 audio checks) done by the live session; item 6 (E1 depth layers) is next.
- 2026-11-28 22:17Z: intake of the three voice takes and the 10 U1 images, all accepted; `tools/timeline.py` and `plan/gaps.json` added; timeline regenerated (149.6 s).
- 2026-11-28 23:00Z (hourly run): feedback pass found P12 only partly mapped (Hadi named the Unit 2 example borders; the plan had no beat for them). Added "Example frames" to Unit 2 in PLAN and the P12 row. Item 6 (E1 depth layers) done; item 7 (E3/E4 frames and blend) is next. Codex is uploading U2 images to Drive (U2-cog-doctor, U2-cog-translator, U2-library-window seen at 22:33Z); intake waits for the git delivery, as with every earlier batch. Codex's 22 SFX and the Kalam font are in Drive only; asked for them in git.
- 2026-11-28 23:05Z: Hadi approved the A1, L01 and L13 takes by ear. r2 builders copied to `cut/plan/build/r2-reference/`. Live session took E3/E4.
- 2026-11-28 23:07Z: E3/E4 done (live). The live session takes E7 for the builder framework and Unit 1. The hourly run should take E2 (flock) next. (Log times corrected to commit times.)
- 2026-11-28 23:14Z: Unit 1 first build (live): radio room with real assets, agent words at measured onsets with transcript spellings, push-through into the dusk sky, all labels at their beats; audit passes. Compiler: text legibility shadows; depth layers honour named blends. E2 (flock) is now the critical path for Unit 1.
- 2026-11-28 23:33Z (hourly run): feedback pass, all 22 points still map to PLAN beats, no gaps. Codex: no new messages or deliveries since s-codex-020; the U2–U4, font, music and SFX request is about 2 h old, so no reminder yet. Item 8 (E2 bird agents) done; first full-size murmuration was an even scatter over the whole sky (failed P16 by eye), retuned to a dense body with ragged edges (weaker separation, alignment 2.4, cohesion 1.8, centre pull 240). Next open: item 9 (E5 lights) and item 11 (Unit 1 flock beats on E2).
- 2026-11-28 23:43Z: live session takes item 13 (Unit 1 flock beats). Hourly runs: next open item; suggested order Unit 2 builder on placeholders (14), then E5 lights (9), E6 strokes (10).
- 2026-11-28 23:47Z: Unit 1 flock beats built (live). Words break into warm-lit birds that fly to the window; the sky murmuration forms "3.2 quadrillion" with the hero as the decimal point; the 2024 knot of 11 grows into the 2026 disk (×300); people's writing rises warm from the city at 1/10 the area; Google splits into ten such flocks; the river and the ten laps past the gate, with a ×1…×10 counter; the dive into the city. Compiler: sprite `tint`. Audit on 0–44.6 s at 0.25 s: PASS. Next for Unit 1: real sound effects and music when Codex delivers them; a review clip for Hadi.
- 2026-11-28 23:53Z: E5 window lights done (live); lit-twin facade requested from Codex. Unit 1 review clip rendering.
- 2026-11-28 23:55Z: E6 chalk strokes done (live).
- 2026-11-28 23:57Z: live session takes Unit 2 (item 14). Hourly runs: take Unit 3 (item 15) next, using `plan/build/lib.py` and `build_u1.py` as the pattern. Unit 3's images are placeholders at their requested sizes, so build against them.
- 2026-11-29 02:05Z: Hadi: assets travel only through Google Drive. Handoff, request and AGENTS.md corrected; HQ s-claude-012 asks Codex for -L/-R halves of the three files over 10 MB, plus the six new U2 entries. Live session moving the full Drive batch in.
- 2026-11-29 02:28Z: live session. Codex's Drive batch is moved in (tools/intake.py, 92 of 101 delivered). Unit 1 sound is real and passes A3–A6: gaps widened for clear channel changes, measured effect gains, score aligned (MUSIC_SHIFT). Unit 1 picture fixes: (1) the swarm showed its end state (the dive line) for the first 0.5 s of the sky unit, because S.cur wasn't set after precompute; fixed in the compiler. (2) Black showed under the city through the window during the pull-back; the near skyline is enlarged, with an assertion. (3) A hard line at the clouds plate's bottom; fixed with the image `edgeFade`. (4) The dark murmuration read at 1.3:1 on the dark upper sky. Fixes: airlight haze (#547275 instead of dark navy for dusk), a sky exposure grade of +0.7 and the number lowered 25 u; now about 2.7:1 and clearly legible (target 3:1, gate to confirm). Unit 1 sound sent to Hadi for a listen. Review render running.
- 2026-11-29 02:47Z: Hadi's r3 sound review (S1–S4, ledger): the Unit 1 opening was a list of clips, with robots louder than the narrator and tonal 'sweeps'. Rebuilt as one continuous radio: `tools/synth_audio.py` tuner, sharing the needle's dial track, with gaps re-timed (A1 1.4 s, A2–A4 0.85 s, L01 1.3 s). Measured: radio voices −11/−11/−13/−18 dB re narrator. STANDARDS A5 tightened, A7 content check at intake, A8 continuous source. New listening copy sent (unit1-sound-r3b). Unit 2 street builder started (`plan/build/build_u2.py`, `review-u2.json`); the push into the window still needs work (the lit fill covers the interior).
- 2026-11-29 03:02Z: Hadi approved the Unit 1 opening (r3b): "This is what a radio switching channel looks like." His one change was to double the pause before his voice: 0.40 → 0.80 s (L01 gap 1.70). The radio render is byte-identical. Sealed in `plan/locked/u1-radio.json` with guards in the builder and renderer (tested: both trip on any change). Sent unit1-sound-r3c.
- 2026-11-29 07:36Z (hourly run): feedback pass found Hadi's r3 sound review (S1–S5) traced in the verbatim file but missing from the checklist and the plan, and PLAN 1.0–1.6 and §4 still described the retired clip-by-clip radio (sweep files, A1 at anchor level, 0.40 s pause). Fixed: r2-hadi.md points 23–27, PLAN beats and §4 now state the locked tuner with its measured levels, §6 maps S1–S5. PLAN 1.9 label is now ">300×" (Codex s-codex-024/026/027). Intake of Codex's s-codex-026 (13 of 14 accepted, e2aa7f1): halves rejoined, B/C facades and street, U3 paper and dictionary redos; U2-sky-night came as a strip and is re-requested. One placeholder remains. Item 15 resumed.
- 2026-11-29 07:49Z (hourly run): Unit 3 done (item 15). Unit 4 started: Kalam strokes, chalk timing fix, chalk test on the board plate (see item 16).
