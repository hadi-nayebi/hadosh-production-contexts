# CTX-CODE-B048-R — CODE-READ half, beat B048 (row 2090)

READ ONLY — no beat-file edit. Split attempt (B048 failed 3× with nothing committed: 14:12, 14:27, 14:31). B048.md NOT edited. The WRITE half (row 2091) pastes these claims as `## PICTURE (from code)`.

Start 14:43:13 EST, end 14:44 EST. json_writes=0.

## Clock used
- CLOCK.md B048: narration cut 300.96–303.98 ("Let's" 300.86 → "way." 303.88); camera move onset measured cut 301.07 (W-B048).
- Scene→cut anchor: flash-anchored t0 = 264.20 (CLOCK.md L22 cross-check; B040-R OPEN-1: flash scene t 0.9333 = measured cut 265.133 → t0 264.1997). entry take cross-check: entry 301.27 vs measured 300.96 (+0.31).
- entry_start = word('entry','step') − 0.10 = scene t 36.8267 → **cut 301.03** (workshop/timeline.py:28; workshop/ending-cues.json takes.entry origin 36.3667). Code onset 301.03 vs W-measured 301.07 — 0.04 s agreement.
- Entry words (scene t → cut): "let's" 300.92, "step" 301.13, "inside" 301.36, "computer" 301.85, "map" 303.12, "way" 303.70.
- Move: 6.0 s continuous (timeline.py:29, entry_duration=6.0), ends scene t 42.83 → **cut 307.03**; then 0.90 s hold (timeline.py:29, N).

## PICTURE claims (for the W half to paste, each `pass: CTX-CODE-B048`)
1. **Entry switch**: `endframe()` hands the frame to `enter()` (workshop/entry.py `frame()`) once `t >= entry_start`, with progress `min(1,(t-entry_start)/entry_duration)` — src: workshop/ending.py:135 — pass: CTX-CODE-B048 — maturity: raw
2. **Camera**: level dolly, focal 1480, eye starts [0,2,0]; Bézier eye path start_eye → approach (glass_mid + ahead·0.99) → end (glass_mid − ahead·0.09); travel `smooth(p,0,.975)`, look blend `smooth(p,0,.64)` from the tray view to the glass — src: workshop/entry.py:12,17,33-42 — pass: CTX-CODE-B048 — maturity: raw
3. **Base picture**: the room is a photograph (`room-extension.jpg`, 1280×720 pano) with the live tabletop image pasted on top; the CRT is a real mesh (`mesh.npz`: vertices/triangles/colours/normals/names, glass parts masked) rasterised over it, with a contact shadow under chassis/keyboard — src: workshop/entry.py:43-53,111 — pass: CTX-CODE-B048 — maturity: raw
4. **Lighting**: mesh shading `.69+.33·max(0,norm·light)+.095·spec^18`, light dir (−.5,.86,−.41) — src: workshop/entry.py:99-100 — pass: CTX-CODE-B048 — maturity: raw
5. **Glass portal**: the void shows inside the screen through the glass mask; portal alpha = GaussianBlur(3×3, σ.48) × (1−.45·(1−smooth(p,.45,.80))), so the portal ramps in over scene t 39.53→41.63 = **cut 303.73→305.83** — src: workshop/entry.py:111-115 — pass: CTX-CODE-B048 — maturity: raw
6. **Full void**: when the eye is within .15 of the glass the frame is all void (`void(p,CENTER)`) — reached near the end of the 6.0 s move, ~cut 306.9 — src: workshop/entry.py:90 — pass: CTX-CODE-B048 — maturity: raw
7. **Void look**: procedural, 1280×720, centre (640,360); light = 2.4·grad + 4.7·fog + 6.0·sheen + 4.2·far + 6.5·near + 2.6·beam, ×(1+progress·.35), progress = smooth(p,.48,.98); base per channel BGR (9,7,5) + coeffs (1.72,1.20,.55)·light — blue-dominant dark teal void — src: workshop/void_scene.py:2-3,9,13,23-26 — pass: CTX-CODE-B048 — maturity: raw
8. **The dot**: single pale-green dot, radius r = 2.3+2.65·progress (2.3→4.95 px); glow BGR (123,174,142) = RGB (142,174,123); disk BGR (193,221,195) = RGB (195,221,193) — src: workshop/void_scene.py:29,33,35 — pass: CTX-CODE-B048 — maturity: raw
9. **Bracket fades out**: the coordinate strip `[ size, history, speed, ? ]` visibility falls over entry_start−.75→−.13 (scene t 36.08→36.70 = cut 300.28→300.90), so it is gone just as the camera starts turning — src: workshop/ending.py:131-133 — pass: CTX-CODE-B048 — maturity: raw
10. **Not used in B048**: `computer/reveal.py` (48 lines: fleet stream/pose/glow) belongs to B049+ — it is not imported by ending.py or entry.py and plays no part in the entry; the entry picture is entry.py + void_scene.py only — src: workshop/ending.py:1-8; computer/reveal.py:1-48 — pass: CTX-CODE-B048 — maturity: raw
11. **Beat note**: ChatGPT id '44' "Step through the screen", take [39.56,43.28]: "Begin one rightward turn and push on 'step.' Keep the keyboard and CRT fixed in the workshop. Pass through the glass, then hold one centered point in the dark volume." — src: workshop/beat_notes.py:24 — pass: CTX-CODE-B048 — maturity: raw
12. **Walkthrough step 6**: "When we want to show that difference to get the fourth number we step inside the computer so we zoom in the point in the computer" — src: hadi-chat 2026-12-11 13:52 — pass: CTX-CODE-B048 — maturity: raw

## OPEN conflicts (cut wins; W half must put in GAPS, never resolve)
- **OPEN-1 — picture runs past narration**: narration ends cut 303.98 (CLOCK.md) but the entry picture runs to cut ~307.03 (move end) / final_clock B048 end 307.933; the picture spans B048 narration + the B049 lead-in. Already logged in B048.md GAPS as clock.picture-vs-narration (checked) — PLAN must decide the B048/B049 boundary on picture, not on the last word. Cut@304.5 (dolly to screen) and cut@306/308 (void dot) in B048.md agree with the code (portal ramp 303.73–305.83, full void ~306.9). — src: CLOCK.md B048; workshop/timeline.py:28-29; plans/context/B048.md GAPS — pass: CTX-CODE-B048 — maturity: raw
- **OPEN-2 — anchor residual**: flash-anchored t0 264.20 puts the entry take at cut 301.27 vs CLOCK.md measured 300.96 (+0.31); all cut times above use the flash anchor and must be re-anchored if CLOCK.md's t0 stands (same 0.40 s t0 question as B040-R OPEN-1). — src: CLOCK.md L22; workshop/ending-cues.json — pass: CTX-CODE-B048 — maturity: raw

## Files checked (wc -l before citing; cited lines read back)
- workshop/entry.py 134 lines; workshop/void_scene.py 39; workshop/ending.py 145; workshop/timeline.py 60 (checked lines read); workshop/beat_notes.py 59; computer/reveal.py 48. Cited lines verified by sed/awk: entry.py:12,17,33-42,85,90,111-115; void_scene.py:2-3,9,13,23-26,29,33,35; ending.py:135,131-133; timeline.py:28-29; beat_notes.py:24.

## Rows
- Row 2090 → done 14:44 CTX-CODE-B048-R. Parent row 2024 stays pending for the W half (row 2091).

STATS new_items=12 sourced_items=12 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Entry switch at entry_start, progress (t-entry_start)/6.0 — src: workshop/ending.py:135
2. Camera: focal 1480, eye [0,2,0], Bézier to glass, smooth(p,0,.975)/smooth(p,0,.64) — src: workshop/entry.py:12,17,33-42
3. Room photo + mesh.npz CRT rasterised over it — src: workshop/entry.py:43-53,111
4. Glass portal alpha ramps cut 303.73→305.83 — src: workshop/entry.py:111-115
5. Void: 1280×720, light weights 2.4/4.7/6.0/4.2/6.5/2.6, base BGR (9,7,5)+(1.72,1.20,.55)·light — src: workshop/void_scene.py:2-3,9,13,23-26
