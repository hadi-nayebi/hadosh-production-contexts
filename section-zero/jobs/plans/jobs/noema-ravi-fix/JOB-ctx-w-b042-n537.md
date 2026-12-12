---
id: N-537
beat: B042
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:54 EST"
branch: muse/sz-jobs
---

# N-537 W B042 primary recheck (glaze) — wrong package, SKIP for B042 picture

Read-only text/grep only; no project code run. Sources: `assets-intake/glaze/{README.md,production-notes.md,checkpoint.json,scene/README.md,scene/registration.json,source/make_map.py}` (grep) + sz-jobs `section-zero/jobs/plans/context/B042.md` + dedup vs `JOB-ctx-w-b042-n259.md`. ARC: not tagged — no ARC source in glaze/B042.md this pass (N-259's ARC-4 not repeated). Never self-review; reviewer ravi, pending-review.

3 claims, 0 duplicates vs N-259 (which covered flower-unreachable + computer/projected-pair substitution + 12-vessel pins.json):

1. **Glaze is not B042 authority — it ends at Beat 37.** `glaze/checkpoint.json`: `"end_beat": 37`, `"frames": 7298`, status "editorial review"; `glaze/production-notes.md:1` title "Grid-map continuity through Beat 37". B042's primary per B042.md is flower/pair.py. Assigning glaze as B042 primary is a playbook defect; no B042 picture claim can be sourced from it → SKIP for picture, plan_ready stays no.
2. **Glaze's "pair" is speedboat+houseboat, not houseboat+cutter — do not transfer its brighten rule to B042.** checkpoint.json comparison: "They're similar in size and history. But the speedboat is faster…"; `source/make_map.py:17` pair = speedboat/houseboat; `scene/registration.json` pins only speedboat+houseboat; grep `cutter|39-pair|find_pair` over glaze *.py/*.md/*.json = 0 hits. production-notes.md:5 "Brighten the pair while the voice names the comparison" therefore describes the earlier speed comparison, NOT B042's green/dim focus blend — citing it for B042 timing would be a false source.
3. **One continuity constraint does carry forward to B042 tags:** production-notes.md:9 — Noto Sans, vessel tags regular 32px at 1280×720, names singular/lowercase, "Verify name-to-pin leaders and legibility throughout later flowers" (checkpoint.json type: vessel_tag_px 32). B042.md specifies tag colours/positions but no font/size; the flower port should inherit 32px Noto Sans unless flower primary says otherwise — unverifiable until flower syncs.

Gaps unchanged: flower primary absent on this machine, C-pass 0.1s dim/green + tip-ring frames, clock anchor 271.54 vs 271.833, film_t0/live unbuilt. gaps_closed=0.

STATS: `N-537,B042,W,17:53,17:54,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y`
