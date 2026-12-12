---
id: N-134
row: ?
beat: B050
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 15:27 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 8
  minutes: 1
start: "15:26"
end: "15:27"
branch: muse/sz-noema-ctx
---
# B050 CODE observe (json_writes=0, no HQ)
SOURCES: p071-build/b046-050.built.json (local build, 56,865 chars), brief-p071/repo-b046-050.json (repo shell, 10,202 chars), JOB-ctx-w-b050.md (N-114). Live cc698c6 film ends 278.907 — B050 (320.891-329.091) NOT in live cut; code audited is local build only, never claim integrated.
CLAIMS:
1. Repo shell has beats/audio only, zero picture nodes for B050; all picture code lives in local built fragment nodes.in-film-9 group b046-050-rough [296.985,329.091]. src repo vs built JSON keys/nodes
2. B050 window node census: 83 typed nodes overlapping [320.891,329.091] = 58 path + 19 group + 6 image; tracks={} empty — all motion is node time windows + path geometry, no track interpolation to audit. src built JSON count 2026-12-11
3. Speed-axis code: speed-axis-b050 group + axis-speed-void path + ra-speed-b050 right-angle mark [322.2,329.091] labelled "projected, schematic"; plane-grid-lines-b050 static path grid. No 3D space/camera node — orbit is faked 2D, continuity pose B050->B051 unprovable in code. src built JSON children[8]
4. Tip-lift trails: 12 trail-*-b050 paths from 323.2, every why="SCHEMATIC tip-lift trail (not measured speed)"; cutter ray missing (12 of 13). Lift amounts are invented constants, not speed data — PLAN must replace with measured values or label schematic on screen. src built JSON children[5]
5. Card stand-in: card-b050/card-frame-b050/card-axes-b050 framed card for missing print2-b040, why admits stand-in; asset list has snapshot-print-b049 but no print2-b040. Never ship as the print. src built JSON children[7], assets
6. Voice code risk: audio_runs voice-b050 asset=ravi-b050 time[320.991,326.991] gain0.861 but voice_mode is a prose string, no voices:{ravi,hadi} dict — Ravi-only selection depends on root fallback (known non-strict defect); Hadi take voice46.wav noted in beat audio.voice. src built JSON audio_runs, beats[4].audio
7. Pulse code: signals.pulse-plane-b050 amount0.1 attack0.15 release0.2 at cue say-plane-b050, onset ~325.24 ESTIMATED +-0.35s "re-measure before VERIFY" — not measured, fails pulse standard until re-measured on placed take. Only B050 signal; speed/axis mentions unpulsed by design (moving). src built JSON signals/cues
8. Beat metadata debt in code: purpose "draft: needs Hadi", motifs=[], on_screen_text=[] with note "not frame-verified" while narr-b050a/b image nodes render narration text [320.991,323.6]/[323.3,327.291] cap41 — on_screen_text inventory contradicts nodes. src beats[4].written, children[16-17]
GAPS: live re-fetch (B050 not live, local build stale-risk), measured speed values for 12 trails + cutter, print2-b040, voices dict/strict root, pulse onset re-measure, real 3D orbit vs 2D fake decision (Ravi), on_screen_text inventory fix. plan_ready: no.
HADI: none found for B050 code specifically; no quote invented.
STATS: N-134,B050,CODE,15:26,15:27,1,8,8,0,0,0,6,pending-review,ravi,0,0,0,no,y
