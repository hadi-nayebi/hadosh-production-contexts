# CTX-CODE-B046-R — CODE-READ half for B046 (row 2086; was 2076)

job: CTX-CODE-B046-R · row 2086 · start 14:34:32 EST · end 14:37 EST
cap: 3 min. READ ONLY — report only, no beat-file edit (split attempt: B046 failed twice with nothing committed, 14:12 and 14:24; WRITE half CTX-CODE-B046-W, row 2087, pastes the PICTURE section from this report).
Row note: dispatched as row 2076, renumbered to 2086 — the 14:27 loop run took 2076 first for a REVIEW row.

## Clock (CLOCK.md)
- Cut voice 291.76–294.62 ("To" 291.66 → "number." 294.52). final_clock "46" 291.633–295.433. spec.json 288.267 (−3.49, workshop clock — do not use).
- All scene-t → cut-t conversions below use +264.20 (CLOCK.md anchor; cross-check: fourth take start 27.427 + first word 0.13 + 264.20 = 291.76, exact).

## Files verified (wc -l, all exist under ~/workspace/section-zero/assets-intake/)
- workshop/ending.py — 145 lines (authority: SOURCE_MAP B043–B047)
- workshop/entry.py — 134 lines (NOT used in B046 — B048 CRT entry only)
- workshop/void_scene.py — 39 lines (NOT used in B046 — void only)
- computer/reveal.py — 48 lines (NOT used in B046 — computer/ B049+)
- workshop/timeline.py — 51 lines (word() lookup, entry_start)
- workshop/stage_render.py — 134 lines (flower(1068) base picture)
- workshop/ending-cues.json — takes + word times (fourth take origin 27.27, start 27.43, end 30.59)
- workshop/beat_notes.py — 59 lines; workshop/HANDOFF.md — 34 lines

## Walkthrough (src: hadi-chat 2026-12-11 13:52, step 6)
"When we want to show that difference to get the fourth number we step inside the computer so we zoom in the point in the computer" — B046–B048. This beat is the setup: the fourth slot opens; the step inside the computer itself is B048.

## CLAIMS (PICTURE rows for the WRITE half to paste verbatim)
1. Base picture is the settled 13-ray flower, static — `endframe()` uses `flower(1068)` (stage_render.py flower) for the whole beat; no camera move, no `demonstrate()`, no `corner()`, no `enter()` in B046 — src: workshop/ending.py:117-138 (endframe) — pass: CTX-CODE-B046-R — maturity: raw
2. Bracket card is typeset at render time, NotoSans Regular 30 px, card h 49, radius 5, at x=132, y=562 — src: workshop/ending.py:34-47 (strip), :48-49 (coords) — pass: CTX-CODE-B046-R — maturity: raw
3. Card labels are `[ size, history, speed ]` with 7 px gaps, 12 px left pad, 24 px right pad; fill RGBA (238,231,209,246), outline (154,145,118,246) — src: workshop/ending.py:36-47 — pass: CTX-CODE-B046-R — maturity: raw
4. Label colour (58,65,57) BGR = (57,65,58) RGB; highlight (149,70,32) BGR = (32,70,149) RGB; brackets (68,75,66) BGR = (66,75,68) RGB — src: workshop/ending.py:37-40 (BGR tuples in OpenCV code; converted) — pass: CTX-CODE-B046-R — maturity: raw
5. Fourth slot opens on the word "fourth": `slot = smoothstep(word('fourth','fourth')−0.15, +0.32)`; word "fourth" take 2.48–2.91 → cut 294.15–294.58, so slot reveal cut 294.00–294.47 — src: workshop/ending.py:50; workshop/ending-cues.json fourth words — pass: CTX-CODE-B046-R — maturity: raw
6. Only the right edge moves: left field is copied stable, only the right 24 px edge slides as the card widens by the '?' label width — src: workshop/ending.py:62-67 — pass: CTX-CODE-B046-R — maturity: raw
7. The '?' is rust (147,67,30) BGR = (30,67,147) RGB; it sits in the fourth slot once slot=1, giving `[ size, history, speed, ? ]` — src: workshop/ending.py:39-40 — pass: CTX-CODE-B046-R — maturity: raw
8. Bracket stays visible the whole beat: coords visibility envelope `vis` rises at cutter "size" (cut ~278.8) and only falls at entry_start−0.13 (B048); in B046 vis=1 throughout — src: workshop/ending.py:131-133 (endframe vis) — pass: CTX-CODE-B046-R — maturity: raw
9. Beat note: ChatGPT id '42' "Open a fourth slot", lines [27.93, 30.06]: "Let a fourth bracket slot appear as 'fourth number' is spoken. The question mark holds the place of purpose while the three established quantities stay visible." — src: workshop/beat_notes.py:22 — pass: CTX-CODE-B046-R — maturity: raw
10. HANDOFF timing (workshop clock 4:48.26 = cut 291.76): "To give purpose a direction of its own, we'd need a fourth number." A fourth slot opens in the feature list — src: workshop/HANDOFF.md:22 — pass: CTX-CODE-B046-R — maturity: raw
11. entry.py / void_scene.py / reveal.py are NOT used in B046: `endframe()` calls `enter()` only at t ≥ entry_start (B048) and `corner()` only in B047; reveal.py belongs to computer/ (B049+) — src: workshop/ending.py:136-138 — pass: CTX-CODE-B046-R — maturity: raw

## Cut vs code
- No conflict. Code slot reveal 294.00–294.47 vs W-pass cut frames (bracket opens ~294.0, '?' at 294.5–295.3) agrees within 0.5 s sampling. Code camera static; cut static — match.
- OPEN (carried from B046.md gaps[1]): is the '?' pulsed or simply revealed? The code only reveals via the bracket slide (ending.py:50-64); no pulse exists in the recipe. Left OPEN for PLAN.

## STATS
STATS new_items=11 sourced_items=11 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no authority_read=y (code package; live fragment n — beat unbuilt, not a failure)

## Files changed
- plans/context/reports/CTX-CODE-B046-R.md (this report) — ONLY file changed. B046.md NOT edited (WRITE half, row 2087, does that).
- plans/CTX_JOBLIST.md (row 2086 → done)
- TIMINGS.md + tldr/AGENT_LOG.md (start/end)
