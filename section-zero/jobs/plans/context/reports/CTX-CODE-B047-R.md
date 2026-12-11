# CTX-CODE-B047-R — CODE-READ half for B047 (row 2088)

job: CTX-CODE-B047-R · row 2088 (renumbered from 2078 — the 14:27 loop run took 2078 first for a REVIEW row) · start 14:34:25 EST · end 14:36 EST
cap: 3 min. SPLIT ATTEMPT — B047 failed twice with nothing committed (14:12, 14:24), so this is READ ONLY: report written, no B047.md edit. The WRITE half (CTX-CODE-B047-W, row 2089) pastes the PICTURE section from this report.
parent row 2023 (CTX-CODE-B047) stays pending until the W half flips it.

## What this pass adds (to the W half, from code)
- `## PICTURE (from code)` claims 1–10 below: objects, camera, colours (BGR→RGB), timings (scene t → cut t via CLOCK.md B047 295.46–300.10), every line `file:line` verified by `wc -l` + `sed -n` read.
- Walkthrough step 6 quoted (src: hadi-chat 2026-12-11 13:52); conflicts with the cut logged OPEN, never resolved.

## Scripts read (all verified to exist)
- workshop/ending.py — 145 lines (corner() L94–113, endframe() L114–135, strip()/coords() L41–71)
- workshop/timeline.py — 62 lines (T, word(), entry_start L36, entry_duration L37)
- workshop/ending-cues.json — entry_start 36.82666666666667, entry_duration 6.0, takes perpendicular origin 31.0
- workshop/beat_notes.py — 59 lines (Beat '43' row L23: "Reach the limit of the room", [31.98, 35.7])
- workshop/HANDOFF.md — 34 lines (sequence table: 4:52.06 "Where could its arrow go? … The three existing axes are recalled at the common origin.")
- workshop/entry.py — 134 lines (CRT entry, frame() L85; NOT used in B047 — entry starts at entry_start, scene t 36.83 = cut 301.03, after B047 ends)
- computer/reveal.py — 48 lines (NOT used in B047 — first-photo growth is B049, walkthrough step 7)
- computer/render.py — 238 lines (NOT used in B047 — fleet stream/pose/glow are B049+ void, walkthrough steps 7–8)
- computer/notes.py — 91 lines (B047 not named; '47' line L12 is a B049+ note)

## Clock (scene t → cut t)
- Workshop scene t is relative to the last frame of the intro; cut t = scene t + 264.20 (workshop→cut anchor, CLOCK.md B040 flash 265.133; verified against B047 CLOCK.md: scene t 31.23 → cut 295.43 = final_clock "47" 295.433).
- word('perpendicular','perpendicular') = scene t 34.54 (ending-cues.json: origin 31.0 + word start 3.54) = cut 298.74.
- corner() window: start = 34.54 − 0.16 = scene t 34.38 = cut 298.58; end = entry_start − 0.15 = 36.68 = cut 300.88. Duration 2.30 s.
- Beat cut voice range 295.46–300.10 (CLOCK.md); corner strokes are visible for the last ~1.5 s of the beat and fade out 0.22 s before B048's turn starts (cut 301.03).

## STATS
STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS (PICTURE claims for the W half to paste, verbatim)
1. Base picture is the settled selected flower frame flower(1068) — fixed camera, no move in B047; endframe() returns the selected still and only adds corner() strokes until entry_start — src: workshop/ending.py:10-11,114-135 — pass: CTX-CODE-B047-R — maturity: raw
2. corner() draws the three existing axes back at the common origin on "perpendicular": start = word('perpendicular','perpendicular') − 0.16 = scene t 34.38 = cut 298.58; end = entry_start − 0.15 = scene t 36.68 = cut 300.88; strokes live 2.30 s — src: workshop/ending.py:94-99 — pass: CTX-CODE-B047-R — maturity: raw
3. Three strokes, one per axis, lengths .63 / .76 / .50 (axes 0/1/2), drawn 0.45 s each staggered 0.15 s apart (axis 0 first), from origin a = origin.copy() with a[2] = 2.20977 — src: workshop/ending.py:100-107 — pass: CTX-CODE-B047-R — maturity: raw
4. Stroke colour BGR (112,120,78) width 3 = RGB (78,120,112), a single muted green for all three axes — src: workshop/ending.py:106 — pass: CTX-CODE-B047-R — maturity: raw
5. Right-angle marks for axes 0 and 1 only: size .16, drawn start+.40 → start+.92 (scene t 34.78–35.30 = cut 298.98–299.50), BGR (135,141,94) width 2 = RGB (94,141,135) — src: workshop/ending.py:108-112 — pass: CTX-CODE-B047-R — maturity: raw
6. Fade: strokes fade in over 0.25 s from corner start and out over the last 0.65 s before corner end (mix factor s(t,start,start+.25) × (1 − s(t,end−.65,end))) — src: workshop/ending.py:113 — pass: CTX-CODE-B047-R — maturity: raw
7. The coordinate bracket '[ size, history, speed, ? ]' stays on screen all beat at (132,562), 49 px tall, NotoSans 30, '?' in orange-brown (147,67,30); the '?' slot opened at word('fourth','fourth') in B046 and does not close in B047 — src: workshop/ending.py:41-71 — pass: CTX-CODE-B047-R — maturity: raw
8. Camera is the settled flower(1068) frame — no camera move, no zoom, no CRT in B047; entry.py's CRT/dolly camera (frame(), entry_start 36.83 = cut 301.03) begins only after B047 ends — src: workshop/ending.py:114-135; workshop/entry.py:85 — pass: CTX-CODE-B047-R — maturity: raw
9. Beat purpose (ChatGPT's own note): Beat '43' "Reach the limit of the room", [31.98, 35.7] scene t = cut 296.18–299.90 — "Allow the question about the new arrow to land. Recall the three existing directions at their common origin on 'perpendicular to all three.'" — src: workshop/beat_notes.py:23 — pass: CTX-CODE-B047-R — maturity: raw
10. Walkthrough step 6 (Hadi, 2026-12-11 13:52): "When we want to show that difference to get the fourth number we step inside the computer so we zoom in the point in the computer" — src: hadi-chat 2026-12-11 13:52 — pass: CTX-CODE-B047-R — maturity: raw

## OPEN conflicts (cut wins; W half must put these in GAPS, never resolve)
- OPEN-1: single axis colour (cut) vs live coloured axes — corner() draws all three strokes in one muted green RGB (78,120,112); the cut shows the three existing axes recalled in one colour, while the live video's History/Size/Speed axes are separately coloured. The W-pass open question ("single axis colour (cut) vs our coloured History/Size/Speed axes") is confirmed by code — src: workshop/ending.py:106; B047.md GAPS — pass: CTX-CODE-B047-R — maturity: raw
- OPEN-2: corner start vs W-pass first visible frame — code says strokes begin cut 298.58 (0.42 s after the beat's first 0.5 s sample at 298.5); the W pass first saw strokes at cut@299.0. Consistent within sampling, but a C pass at 0.5 s must confirm the exact first frame — src: workshop/ending.py:96; B047.md EVENTS — pass: CTX-CODE-B047-R — maturity: raw

## Gaps closed
- 1: CODE picture for B047 now exists as a verified report (was: no CODE pass, authority package read only partially by W). Not closed: C pass every 0.5 s (still owed), CPT concepts (no C### ids), OPEN-1, OPEN-2.

## Files
- plans/context/reports/CTX-CODE-B047-R.md (this report; READ only — B047.md NOT edited)
- plans/CTX_JOBLIST.md (row 2088 → done; parent row 2023 stays pending for the W half)
- TIMINGS.md + tldr/AGENT_LOG.md (start 14:34:25, end 14:36)
