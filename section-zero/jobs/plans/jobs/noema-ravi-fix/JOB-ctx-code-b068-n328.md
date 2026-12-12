---
id: N-328
row: CTX-CODE-B068
beat: B068
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b068-n328.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:19"
end: "17:21"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-328 CODE B068 observe (text only, no code run)

ARC: ARC-9 House tour + ARC-13ARROW (house sequence duplicates boat sequence; local maps, always end at 13 arrows) — B068 answers B067's third-property question with material sorted by price/durability, the house analogue of choosing a new direction. Prior N-153 audited staged p075-exec nodes and N-212 the W primary; claims below are vs the sz-jobs fragment, 0 duplicates.

Preflight PASS (not SKIP): `section-zero/sz-jobs/section-zero/jobs/plans/context/B068.md` read; JSON text read at `section-zero/sz-jobs/section-zero/jobs/jobs/J0118-values-merge/work128/sc/section-zero/b066-072.json`; intended brief `hidden_files/brief-b066/B066-070_v2.1.md` B068 row read.

3 load-bearing claims:
1. **sz-jobs CODE picture empty — intended material/price visual absent, two copies diverge.** JSON visual.notes: "Material colors identify wood, brick and stone, then a single continuous cost axis rises on 'price.' The colors overlap in the plotted space", stretch kind space3d. But `nodes:{}, signals:{}, cues:{}, tracks:{}` — no recolour, labels, price axis/lift, pulses, camera, or 13-arrow count in text, unlike staged p075-exec nodes N-153 audited. B068.md agrees: STABLE "Not in the live video… Nothing stable yet", gaps W/C/H open. Decision: which copy is authoritative must be ruled before PLAN; sz-jobs B068 CODE is not plan-ready.
2. **Voice placed in sz-jobs JSON, contradicting B068.md narration src:none and N-153 empty audio.** Beat B068 463.204–469.182, timing "measured: line 5.08 s + 0.90 s gap (P068/J0107 beat clock)"; audio_runs voice-b068 asset ravi-b068 463.304–468.385 gain 0.861, voice_mode ravi, note "Ravi TTS placeholder (not Hadi's voice)", Hadi take `assets-intake/comment/cont-takes/68.wav` noted existing, not placed — Ravi-only holds in text but placeholder, not final. Clock warning: 463.204 vs brief scene 449.678 (~13.5 s offset) — never mix clocks; fix B068.md src to cite this JSON.
3. **Intended visual text self-contradicts; no ARC tag / no on-screen inventory.** visual.notes merges "Current cut… cost axis rises" with "Earlier cut… introduce the material colors in the legend", while brief B068 intends per-word material colours + continuous price axis opening on "price" (on-object labels per N-153, not legend). JSON `motifs:[]`, `on_screen_text:[]` ("not frame-verified; other labels not inventoried"), purpose "draft: needs Hadi", status "cut only… Doc verdict: Mixed". B068.md PROPOSED rows carry only generic ARC-LOCK/LOOK/CUT-FLOOR/LADDER. Tag ARC-9/13ARROW, delete earlier-cut legend text or rule it, inventory labels before PLAN use.

Gaps: authoritative copy ruling, real picture nodes/camera/arrow count, C cut frames, placeholder→final Ravi take + onset re-measure, player frames, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-328,B068,CODE,17:19,17:21,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
