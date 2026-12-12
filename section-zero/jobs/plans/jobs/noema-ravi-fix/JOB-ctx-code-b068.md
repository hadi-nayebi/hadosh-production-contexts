---
id: N-153
row: "?"
beat: B068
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
  minutes: 1
start: "15:28"
end: "15:29"
branch: muse/sz-noema-ctx
base: cc698c6
json_writes: 0
plan_ready: no
---
# B068 CODE observe (staged p075-exec b066-072.json in-film-13 vs live cc698c6: B068 not live, film ends B039)
CLAIMS:
1. Beat shell INFERRED_PROVISIONAL_do_not_key: B068 film 452.831-458.961 contiguous script durations; node keys film-2.1333. Plan scene 449.678-455.812, narration "Wood, brick, and stone can be sorted by price or by how long they last." Integrator re-keys placed shell verbatim; clocks must not mix. src beats/brief-b066/B066-070_v2.1.md:142
2. Voice shell EMPTY: audio_runs voice-b066-072=[]; no Ravi clip/gain/voices dict — Ravi-only unprovable in code, placed clip splices at integrate, never invented. src audio_runs
3. Material recolour per-word, correct INK: house-local-wood-* #EDC588 opacity in node 450.3667-450.6167, brick #E392AA 450.8167-451.0667, stone #94C7CC 451.2667-451.5167 (0.45s stagger, smooth) — fixes cut D11 all-at-once ~1.1s late; timings estimated vs plan onsets wood450.02/brick450.47/stone451.21 scene, re-measure placed clip. src nodes/tracks, plan:113,149
4. Labels on-object no legend, cap38 plate assets: label-wood box[72,150,192,88] in with wood, brick[360,36,180,88], stone[1020,430,195,84]; held node to 457.0667 (into B071) then out — verify plan label-exit and ink-no-plaque scope (plates, not ink) at integrate. src nodes/assets
5. Price axis opens on "price": axis-price draw+opacity node 452.2667-452.6667 smooth, plaque-price cap38 box[1000,52,178,78] same window; q-slot/chip-q out 451.7667-452.0667 just before — question→answer handoff clean in code. src nodes
6. Price lift: house-lifted-* opacity in node 452.8667-453.6667, tips y track same window dy per COST_LEVEL (tip-00 +116.33) smooth 0.8s, kept into B071 per plan (no undo, B079 data) — but COST_LEVEL/provisional home data unmeasured, replace with measured values. src nodes, plan:91
7. NO PULSE in B068: signals only pulse-house-b066, pulse-homes-b067, b072 x3 — wood/brick/stone/price mentions have no pulse; DEFECT vs one-per-spoken-mention standard, add measured-onset pulses (spacing: wood-brick 0.45s plan <0.5 floor, choose/drop rule needed). src signals/cues
8. 2D fallback rough: world-b066-072 scale/y/x tilt approximation, no space3d/camera/R21 colour track (opacity crossfade of duplicate paths instead); wire-cabin-wood/wire-manor-stone stand-ins; B069/B070 zero-length archived, no nodes, stay removed. src nodes/beats
GAPS: placed clock/voice splice, onset re-measure, B068 pulses, measured COST data, label plate/exit ruling, player frame check. plan_ready no.
HADI: none direct found.
STATS: N-153,B068,CODE,15:28,15:29,1,8,8,0,0,0,3,pending-review,ravi,0,0,2,no,y
