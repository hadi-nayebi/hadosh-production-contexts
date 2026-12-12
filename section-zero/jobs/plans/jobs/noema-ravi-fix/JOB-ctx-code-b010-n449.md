---
id: N-449
beat: B010
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:41 EST"
attempts: 1
report: JOB-ctx-code-b010-n449.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:38"
end: "17:41"
branch: muse/sz-jobs
plan_ready: no
---

# N-449 B010 CODE observe — sz-jobs B010.md + b006-010.json vs intended/ARC, Ravi-only

PREFLIGHT PASS: primary reachable, plain-text read only, no code run: `sz-jobs/section-zero/jobs/plans/context/B010.md` (concepts-only shell, plan_ready no, sources_read 0) and sz-jobs JSON `jobs/J0118-values-merge/work128/sc/section-zero/b006-010.json` (beat B010 L257-293, voice-10 L5385-5402), cross-checked against live copy `integrated-v5/live-3f47149/b006-010.json` voice-10 L5401-5416. Deduped vs N-431 W (Hadi-reference recipe hazard, text-clean≠voice-clean, gaps_open dashboard — none restated; this job audits the JSON code state itself). ARC/intended: B010.md TEACHES C006-010-6 (number + list → look up word), RELIES ON C006-010-4/5, SETS UP B011 name tag; JSON title "Decode four", unit U02, narration/on-screen 4→yacht match that concept. No 13-arrow view expected at this pre-dimension list beat.

CLAIMS (3 load-bearing, 0 duplicates):
1. **sz-jobs JSON is stale on Ravi-only: `ravi: null` where live has `ravi-b010`.** In sz-jobs b006-010.json voice-10: `asset: voice-10-revised`, `voices: {hadi: voice-10-revised, ravi: null, previous: null}` (L5385-5402) — a Ravi-only render built from this copy has no Ravi clip to select and must fall back, mute, or fail; fallback = Hadi clip = hard FAIL under Ravi-only zero rule. Live 3f47149 copy has `ravi: ravi-b010` (L5411-5415), so the fix exists but has not propagated to sz-jobs. Anyone auditing/building from sz-jobs alone concludes B010 is unvoiced-for-Ravi. Sync sz-jobs from live (or mark copy superseded) before CODE verify counts it. src: sz-jobs b006-010.json L5385-5402 vs live-3f47149 b006-010.json L5401-5416
2. **Intended state in JSON is draft, so plan_ready=no is correct and B010.md cannot upgrade it.** Beat purpose = "Decode four — draft: needs Hadi", on_screen_text_note = "draft: needs Hadi - labels read from the cut frames", visual layer why ends "draft: needs Hadi", status = "built in system … awaiting Hadi review" (L261-293). Visual notes require "paired yacht plaque and vessel" plus "other two assignments visible", but layers[] names only one generic "teaching" layer — no plaque/vessel/list layers exist in the beat spec to build or verify against. B010.md adds concepts only ("missing: everything except concepts"), so neither source is plan-ready; Hadi ruling + layer decomposition needed, worker does not resolve. src: b006-010.json L261-293; B010.md body
3. **ARC traceability absent in code + voice starts before beat.** Beat object carries `motifs: []` and no ARC/concept field (L257-262), so the C006-010-6 → B011 setup chain in B010.md is unverifiable from JSON/dashboard — a beat serving an ARC step with no machine-readable tag. Timing: beat start 46.112 but voice-10 time starts 46.0567, 55 ms before the beat boundary (ends align: 50.812 vs 50.8117); either beat start or clip placement is off by that lead, which matters for caption/pulse sync at the B009→B010 cut. src: b006-010.json L260-262, L5387-5390

GAPS: sz-jobs↔live voice sync unfixed; draft status unruled by Hadi; plaque/vessel/list layers unnamed; ARC tag absent in JSON; 55 ms voice lead unexplained; Ravi-only selection not player-verified here. gaps_closed=0, decision_changed=0, plan_ready=no. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-449,B010,CODE,17:38,17:41,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,0003`
