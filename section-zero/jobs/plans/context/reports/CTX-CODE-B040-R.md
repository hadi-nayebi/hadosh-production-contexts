# CTX-CODE-B040-R — CODE-READ half for B040 (row 2084; was 2074)

job: CTX-CODE-B040-R · row 2084 · start 14:34:29 EST · end 14:37 EST
cap: 3 min (HARD). SPLIT ATTEMPT — B040 failed twice with nothing committed (14:12, 14:24).
READ ONLY: this report only. No beat-file edit (that is the W half, row 2085).
Authority package: workshop/ (SOURCE_MAP.md B040) + pair/ (40-picture.mp4, Beat-40-production.pdf art only).
All files verified with wc -l before citing: workshop/entry.py 134, workshop/void_scene.py 39, workshop/ending.py 145, workshop/timeline.py 51, workshop/ending-cues.json, pair/beat40.py 101, pair/notes.py 21.
Clock: CLOCK.md B040 cut voice 264.60–266.50, flash 265.133 (measured). Scene t = code t; cut t = scene t + t0.

## PICTURE claims (for the W half to paste into B040.md ## PICTURE (from code))

1. **Flash formula** — `flash = round((word('snapshot','picture') − 0.12)·30)/30 = 0.9333` scene t — src: workshop/timeline.py:26; workshop/ending-cues.json "flash": 0.9333 — pass: CTX-CODE-B040-R — maturity: raw
2. **Shutter leads "picture" by exactly 4 frames** — snapshot take origin 0.3667 (ending-cues.json); "picture" word 0.70–1.06 rel. take → scene 1.0667–1.4267; flash 0.9333 = picture onset − 0.1333 s = −4.0 frames at 30 fps — src: workshop/timeline.py:26; workshop/ending-cues.json takes.snapshot.words — pass: CTX-CODE-B040-R — maturity: raw
3. **Flash exposure** — white overlay BGR (248,251,254) → RGB (254,251,248), strength 0.96·(1 − s(age, .067, .38)); peak at flash, gone by scene age +0.38 s — src: workshop/ending.py:31–32 (memories()) — pass: CTX-CODE-B040-R — maturity: raw
4. **Photo slide (3D still)** — `slide = s(age, .12, 1.35)`; the captured frame starts FULL-FRAME 1292×728 at (−6,−4) and shrinks/slides to 200×112 at (210,580); cut 265.253 → 266.483 on the flash-anchored clock (below) — src: workshop/ending.py:29–30 — pass: CTX-CODE-B040-R — maturity: raw
5. **2D radial card** — `photo2` = Radial-map-snapshot.png, card at (26,594) 176×86; appear = s(age, .18, .80); depart = 1 − s(t, pair start − .66, pair start − .13); full at cut 265.933; depart starts at pair start (scene 7.65 → cut 271.85), so both cards are still present at beat end 266.50 — src: workshop/ending.py:10,26–28 — pass: CTX-CODE-B040-R — maturity: raw
6. **Card frame style** — outer border BGR (133,139,127) → RGB (127,139,133), inner border BGR (224,230,226) → RGB (226,230,224), 4 px / 3 px rounded corners; NOTE: `card()` does NO BGR→RGB conversion — the BGR tuples are pasted as-is by OpenCV, so the on-screen colours are the BGR values read as RGB — src: workshop/ending.py:15–21 — pass: CTX-CODE-B040-R — maturity: raw
7. **Base picture** — `endframe()` uses `flower(min(824, 775+i))` = `tail_still = flower(824)` (ending.py:11) before pair start; the frame is a still render, camera FIXED through B040 (entry.py `camera()` / `enter()` only run at entry_start = 36.83 scene t, far past this beat) — src: workshop/ending.py:11,115–119; workshop/timeline.py:27 (entry_start) — pass: CTX-CODE-B040-R — maturity: raw
8. **Shutter audio** — workshop/camera-shutter.oga, trimmed to first sample >4% of peak, gain 0.27/peak, mixed at flash (timeline.py:42); credit "Camera shutter by JanKoehl, Freesound 72714, via freedesktop sound theme" in assemble.py:16 metadata; verify_finish.py:27–28 checks flash luminance jump >90 and shutter deviation <12 ms — src: workshop/timeline.py:42; workshop/assemble.py:16; workshop/verify_finish.py:27–28 — pass: CTX-CODE-B040-R — maturity: raw
9. **Snapshot take** — workshop/voice/snapshot.wav (fal chatterbox clone); words: let's .31, keep .46, a .62, picture .70–1.06, of 1.06, this 1.13, pattern 1.30–1.68, too 1.68–2.20 (rel. take origin 0.3667) — src: workshop/ending-cues.json takes.snapshot; workshop/voice/snapshot.wav — pass: CTX-CODE-B040-R — maturity: raw
10. **Walkthrough step 4** — "we take another picture of it" — src: hadi-chat 2026-12-11 13:52 — pass: CTX-CODE-B040-R — maturity: raw

## OPEN conflicts (cut wins; never resolved by the worker)

- **OPEN-1 — script clock vs measured flash (0.40 s):** measured flash cut = 265.133 (B040.md cut_check) with flash scene t = 0.9333 implies scene t0 (cut) = 264.1997. But CLOCK.md B040 cut voice start = 264.60 and B040.md clock bullet says cut_t0 = 264.867. On CLOCK.md's t0 the flash would land at cut 265.533, not 265.133. Also CLOCK.md's note says "picture" 265.34, flash = picture −0.21, while the code rule is flash = picture −0.12 (4 frames); on the flash-anchored t0 the picture onset is 265.267, not 265.34. The 0.07 s residual is inside whisper-onset measurement error; the 0.40 s t0 gap is not. All cut times in claims 4–5 above use the flash-anchored t0 = 264.1997 and must be re-anchored if CLOCK.md's t0 stands. — src: workshop/timeline.py:26; workshop/ending-cues.json; plans/context/CLOCK.md B040; plans/context/B040.md cut_check — pass: CTX-CODE-B040-R — maturity: raw
- **OPEN-2 — B040.md W bullet has the slide backwards:** B040.md visual.timeline_from_chatgpt_code says the photo slide "starts at (210,580) 200×112" — the code starts FULL-FRAME 1292×728 at (−6,−4) and shrinks TO (210,580) 200×112 (claim 4). The W half must paste the corrected direction, not the old bullet. — src: workshop/ending.py:29–30; plans/context/B040.md L23 — pass: CTX-CODE-B040-R — maturity: raw
- **OPEN-3 — numbering conflict (already in B040.md conflicts[0], confirmed):** pair/beat40.py + pair/beat40.json call the NEXT beat's narration ("These two are close in size, history, and speed…") beat 40, and workshop/beat_notes.py calls the snapshot "38A"; review/final_clock + final_script call the snapshot B040. Use review/final_clock numbering. — src: pair/beat40.json; workshop/beat_notes.py:17; review/final_clock.json — pass: CTX-CODE-B040-R — maturity: raw

## Not in this beat (verified absent)
- entry.py / void_scene.py camera dolly and `void()` are NOT active in B040 (entry_start 36.83 scene t; void only when camera dist < .15, entry.py:89–90). The CRT/room staging in entry.py is the pre-B040 room, not a B040 picture element.
- pair/beat40.py is the NEXT beat's glint-trace code (houseboat/cutter traces at 0.30/1.70 s), not B040's flash/photo code; cited only for the numbering conflict.

## STATS
STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
(gaps_closed=1: PICTURE-from-code claims for B040 now written as a report; beat-file paste is the W half's job.)

## CLAIMS
1. Flash = 0.9333 scene t, formula in timeline.py:26 — src: workshop/timeline.py:26; workshop/ending-cues.json — pass: CTX-CODE-B040-R — maturity: raw
2. Shutter leads "picture" by exactly 4 frames (0.1333 s) — src: workshop/timeline.py:26; workshop/ending-cues.json takes.snapshot.words — pass: CTX-CODE-B040-R — maturity: raw
3. Flash exposure white BGR (248,251,254) → RGB (254,251,248), 0.96 strength, gone by +0.38 s — src: workshop/ending.py:31–32 — pass: CTX-CODE-B040-R — maturity: raw
4. Photo slide starts full-frame 1292×728 and shrinks to 200×112 at (210,580), cut 265.253→266.483 — src: workshop/ending.py:29–30 — pass: CTX-CODE-B040-R — maturity: raw
5. 2D radial card at (26,594) 176×86, full at cut 265.933, departs only at pair start (cut 271.85) — src: workshop/ending.py:10,26–28 — pass: CTX-CODE-B040-R — maturity: raw
