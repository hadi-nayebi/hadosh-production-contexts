# UPDF-FIX-U11-FRESH (row 12880) — partial, claimed + dl

Worker 2026-12-13 17:19–18:00 EST. Status: NOT done; row stays claimed, dl 2026-12-13 19:00 EST for the remainder below. Blocker is render-slot starvation, not the fixes: load average 20–27, heavy slot holds by other units 300–1268 s (plans/render_slot.log T720/T721/T723), P5 alone waited 17:28→17:39 for a slot.

## Done and measured
- Fresh-check state read, not redone: fresh_check_v1 4/17, v2 14/17, v3 P5/P6/P12 CONFIRMED, merged 17/17 (fresh_check_merged.md). Cosmetic leftovers were exactly this row: totals white not gold, P5 house leaf dot, P13 colours off-plan. Row 11832 is done + reviewed effective yes (not done-partial).
- v2 scene written: plans/context/units/unit-11/v2work/scene_u11_v2.py (+ shots_u11_v2.json samples 16, data_u11_v2.json, panels_u11_v2.py, run_render_v2.sh; build_pdf_u11_v2.py).
  - Totals: GOLD #fff1c2 → saturated #ffaa1e, total strength capped ≤1.9 (was 2.6–3.6); boatness/swarm/split/link gold likewise; lit leaves gold at strength 2.6 (was 5.0 white).
  - P5 house leaf: direction (0.51,0.82,0.25) mostly away from camera → y-component ×0.30 renormalized in leafcurve (all panels, consistent geometry); shaft now reads as an arrow, dot removed.
  - P13 nest colours to plan: sentences blue #4d8dff, paragraphs green #2fd35f, chapters amber #ff8c1a, book gold #ffaa1e, strengths 1.7–1.9 so hues survive fog glow.
- P5 rendered through tools/render_slot.sh (ticket T722, hold 17:39:45, rc 0): v2work/render/p05.png viewed — 3 totals clearly gold, boat/house/lantern leaves gold arrows. Pixel check at 1024×576: gold px 189 (v1) → 1154 (v2); near-white px 4765 → 1252 (remaining near-white = node cores).
- Description times vs live audio, measured locally: work/audio-layer/live/system/scenes/section-zero/unit-11.json, unit film 867.9–951.4 s, unit clock 0–83.5 s, 16/16 beats. desc_v2.json carries those times (panel splits keep v1 fraction); v1 estimate 73.4 s was 10.1 s short. appendix_v2.json + consolidation_v2.json updated: raw 72.0, capped ≤79 (builder-check only + Hadi has not reviewed visuals, 03:47 rule).

## Remainder (exact, dl 2026-12-13 19:00 EST)
1. Renders for panels 1–4, 6–12, 14–17 are queued as render_slot heavy tickets T725–T740 via v2work/run_render_v2.sh (P13 landed ~18:00, viewed: green paragraph / amber chapter / gold book arrows read clearly, blue sentence segments visible; pixel counts at 1024x576 v1->v2: green 576->2911, amber 9->329, gold 886->3344); they continue in background. Verify v2work/render/p01–p17.png + proj json all present, rc 0 in render_v2_done.log. Re-queue any missing panel only, one render_slot hold each.
2. `python3 v2work/panels_u11_v2.py` → panels_v2/ 17 jpgs + panels_v2.json (balloons ≤2/panel, area ≤0.20 asserted by script).
3. Builder-check fresh_check_v4.md: 17/17 table, labelled builder-check (NOT independent), cap 79; include gold/white pixel counts per panel vs v1, P13 blue/green/amber/gold counts, P5 house shaft visible. Independent fresh check still owed after that.
4. visual_gate: `build_pdf_u11_v2.py unit-11-storyboard-v2.pdf v2 fresh_check_v4.md` prints gate PASS/FAIL + score; copy PDF to ~/workspace/your_files/section-zero/; view pages.
5. Flip row 12880 done-unreviewed, update this report with counts/sha, one jobcommit.py UPDF-FIX-U11-FRESH with exact files.

Never edited: TRANSCRIPT_LOCKED.md, scene JSON, live branch.

## Completed 2026-12-13 ~20:52 EST (CTXREV-2043 finisher)
- All 17 v2 renders present (v2work/render/p01-p17.png+proj, render_v2_done.log ALLDONE rc 0); no re-render.
- panels_u11_v2.py rc 0: panels_v2/ 17 jpgs + panels_v2.json, balloons <=2/panel, area <=0.156.
- fresh_check_v4.md: BUILDER-CHECK (NOT independent) 17/17 CONFIRMED, cap 79; P2/P5/P7/P13/P14 viewed (gold totals clear; P5 house shaft visible, dot gone; P13 blue/green/amber/gold to plan); gold/near-white pixel counts per panel v1->v2 in the table (1024x576, thresholds stated). P5 gold 48->779, near-white 4658->1206. P13 blue 1553->2197, green 718->2790, amber 40->329, gold 564->1848, near-white 2024->241.
- build_pdf_u11_v2.py unit-11-storyboard-v2.pdf v2 fresh_check_v4.md: visual_gate PASS (gate True, fails []), 11 pages, raw 72.0 score 72.0 (below 79 cap; builder-check only + Hadi visual review + independent fresh check + Noema cross-check still owed). Copied to ~/workspace/your_files/section-zero/unit-11-storyboard-v2.pdf.
- consolidation_v2 unchanged (recomputed raw 72.0 = stored); consolidation_check exit 0 after REF.md PDF-cell refresh (PDF missing16->ok16, missing_cells 16/96 arrow owed); transcript_check exit 0 (27 sentences, 17 panels, 0 defects).
- Row 12880 flipped done-unreviewed. Never edited: TRANSCRIPT_LOCKED.md, scene JSON, live.
