---
id: N-149
row: ?
beat: B064
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 15:29 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 8
  minutes: 2
start: "15:27"
end: "15:29"
branch: muse/sz-noema-ctx
---
# B064 CODE observe (scene JSON audit vs W N-128)
SOURCE: staged p074-exec/b061-065.new.json parsed programmatically (114 nodes: 94 path/10 group/10 image, in-film-12). NOT live: live cc698c6 ends 278.907, B064 425.455-431.991 does not play. Repo shell brief-p074/b061-065.json has 0 nodes/signals/cues — all picture code is local stage only. json_writes=0, plan_ready: no.
CLAIMS:
1. Beat/voice exact in code: B064 425.455-431.991 U05 M09, narration verbatim W, voice-b064 asset ravi-b064 425.555-431.195 gain 0.861, voice_mode prose only (no voices{} dict — Ravi-only rests on non-strict root fallback, same defect class as B050 CODE). Do not move clip.
2. Clock split documented in readme: node/track keys = film-2.1333, beats/voice/cues/signals film time. Integrator mixing clocks shifts picture 2.1333s vs pulses (r-010 lesson). All times below converted to film.
3. Step->house construction exact by construction: copy-b063 dashed step grown 1.85x same direction, opacity out film 426.550-427.000 as house-arrow-b064 (#D8B986, width7, origin 200,384 -> tip 667.79,601.24) draws in same window; why="house=origin+1.85*step (screen space)". 2D screen-space fallback, not 3D — direction claim is schematic until space3d lands.
4. Pulses exist in code (W D14 zero-pulse cut defect addressed on paper): pulse-step-b064 cue 425.68 target copy-b063, pulse-houseboat-b064 cue 429.08 targets label-houseboat+step-b062, pulse-live-b064 cue 430.48 targets house-arrow+label-house; all amount 0.10 attack 0.15 release 0.20. DEFECT: all onsets ESTIMATED (clips not local, readme admits) — peak=onset-0.02 unverified, fails pulse standard until re-measured on placed ravi-b064. Also "house" mention (~427s sentence 1) has no pulse; live-pulse hits house label instead.
5. Label fade defect partly fixed, partly remains: label-houseboat (300x84, cap 35.8 per asset note) + step-b062 hold opacity 1 until film 430.950, fade out 430.950-431.400 — after houseboat pulse 429.25 but before voice ends 431.195, i.e. label vanishes during "live on" tail (W D10 ghost-fade narrowed, not eliminated). label-house (187x68, cap 38, plate webp) in film 426.550-427.000, leader to house tip 667.79,601.24, then leader+label translate up-left from film 431.650 (B065 flight) — exit continuity into cluster.
6. void-bg-b064 opaque full-frame #0a0a10, node time 423.3217-429.8577 = film 425.455-431.991 exact beat window; no neighbour-bg reliance. on_screen_text [] contradicts two label image nodes on screen (houseboat, house) — inventory defect, purpose still "draft: needs Hadi".
7. No camera node in fragment (world translation-only per readme, identity at entry/exit) — W D8/D9 camera-move/whip defects are cut-only; code risk is opposite: static world 425.455-431.991 except fades/draw/label flight start 431.650, still-picture >3s risk in B064 window needs player frame-diff at integrate.
8. Assets proposed not confirmed: label-house/label-houseboat srcs "proposed src, Ravi confirms on integrate", rough staged copies; houseboat label is plate SVG (houseboat ink-no-plaque rule — verify asset is ink, not plaque, before integrate).
GAPS closed: code-vs-W pulse existence, label caps, step/house geometry, clock convention verified with exact times. Open: live integration, pulse onset re-measure, voices{} dict, label fade tail, houseboat ink check, still-motion frame-diff, purpose/on_screen_text Hadi.
HADI: none found for B064 in sources read; no quote invented.
STATS: N-149,B064,CODE,15:27,15:29,2,8,8,0,0,0,4,pending-review,ravi,0,0,2,no,y
