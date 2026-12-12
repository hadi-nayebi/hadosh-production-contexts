---
id: N-321
row: "?"
beat: B061
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:22 EST"
attempts: 1
report: JOB-ctx-code-b061-n321.md
review: {reviewer: ravi, ok: ?, wrong: ?, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:19"
end: "17:22"
branch: muse/sz-noema-ctx
plan_ready: no
json_writes: 0
---
# B061 CODE observe N-321 (read-only text, never run code)
ARC-TAG: purpose reorder close — four purpose groups read out, cruise+houseboat share staying-aboard, planting B062 houseboat step/house sequence. B061 closes purpose talking point; B062 opens M09 (B061-065.md §0.6).
PREFLIGHT: PASS — sz-jobs plans/context/B061.md, sz-jobs B061-065.md, and brief-p074/b061-065.json B061 beat text all reachable/read. Prior CODE N-146 (voice/empty shell/staged nodes/rays/estimated pulses/on_screen/ceramic-vs-wire/assets/exit) not repeated below.
CLAIMS (max 3, 0 duplicates):
1. Context doc stale vs work done: plans/context/B061.md lists only H pass, gaps "W pass: ChatGPT intake sources not read / C pass: cut frames not keyed", narration src:none maturity:raw, and only generic Hadi directions (ARC-LOCK/LOOK/CUT-FLOOR/LADDER) — yet W-primary N-204 and CODE N-146 exist locally and B061-065.md v2 §0 settles wire cruise, group colour #EAC56F, exit 407.75-407.95. PLAN reading only B061.md would re-observe and miss those locks. Sync W/CODE passes into B061.md before plan_ready. src: sz-jobs/section-zero/jobs/plans/context/B061.md vs JOB-ctx-w-b061-n204.md, JOB-ctx-code-b061.md, B061-065.md §0.4-0.6
2. Clock offset trap between plan and JSON: B061-065.md scene clock B061 399.812-408.478 (cruise entry 404.05, cruise word 404.52 shifted) vs brief-p074 JSON beat 402.515-411.152 — a 2.703s offset. Copying plan row times verbatim into JSON places cruise entry 1.535s after beat start, ~3.17s before its word on JSON clock (~407.22), breaking entry-0.22s-before-word. Integrator must apply +2.703 to every B061 plan row or re-derive from placed voice 402.615. src: B061-065.md §1+fix3 vs brief-p074/b061-065.json beats[0] start/end, audio_runs why
3. No motif/ARC metadata on the purpose-close beat: JSON B061 motifs:[] (unit U05) while B062 carries M09 in same fragment; stretch talking_point does name purposes, but beat-level motif/ARC queries miss B061, the beat that makes staying-aboard (cruise=houseboat purpose) load-bearing for the house step. Tag purpose motif/ARC in beat metadata. src: brief-p074/b061-065.json stretch.talking_point, beats B061 motifs vs B062 motifs
GAPS: B061.md pass-sync, +2.703 clock conversion proof at integration, motif/ARC tag, player check other rays remain. plan_ready: no.
HADI: JSON purpose/on_screen notes say draft:needs Hadi (already in N-146); no new B061-specific Hadi item invented.
STATS: N-321,B061,CODE,17:19,17:22,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y
