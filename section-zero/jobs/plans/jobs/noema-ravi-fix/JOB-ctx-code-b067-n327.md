---
id: N-327
row: CTX-CODE-B067
beat: B067
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:22 EST"
attempts: 1
report: JOB-ctx-code-b067-n327.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:20"
end: "17:22"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-327 CODE B067 observe (text only, no code run)

ARC: ARC-9 House tour + ARC-13ARROW (house sequence duplicates boat sequence; local 2D→3D maps, always end at 13 arrows) — B067 is the house third-property question mirroring boats' Speed. Prior N-152 audited a different staged p075-exec node file; claims below are vs sz-jobs fragment, 0 duplicates.

Preflight PASS (not SKIP): `section-zero/sz-jobs/section-zero/jobs/plans/context/B067.md` read; JSON text read at `section-zero/sz-jobs/section-zero/jobs/jobs/J0118-values-merge/work128/sc/section-zero/b066-072.json`.

3 load-bearing claims:
1. **sz-jobs CODE picture empty — intended hold unverifiable, 13-arrow count absent.** JSON visual.notes: "Hold the local house fan and keep floor area and age legible… Material appears with the answer in the next beat", stretch kind space3d, talking_point "Home local map: floor area, age, material". But `nodes:{}, signals:{}, cues:{}, tracks:{}` — no fan, floor-area/age axes, labels, camera, "?" stub/chip, or arrow count in text. B067.md agrees: STABLE "Not in the live video… Nothing stable yet", gaps W/C/H open. Decision: B067 CODE not observed-effective until real nodes sync; plan_ready=no. (Distinct from N-152 staged tilt/chip/pulse/material-leak defects.)
2. **Voice is placed in sz-jobs JSON, contradicting B067.md narration src:none.** Beat B067 457.428–463.204, timing "measured: line 4.88 s + 0.90 s gap"; audio_runs voice-b067 asset ravi-b067 457.528–462.408 gain 0.861, voice_mode ravi (Hadi take voice60.wav noted existing, not placed) — Ravi-only holds in text. Narration verbatim matches B067.md: "Speed helped us tell boats apart. What third property would help us tell homes apart?" Fix B067.md src to cite this JSON before PLAN; status also flags "splice glitch at 7:27.4" + Hadi comment #24 materials-by-cost done — glitch must be located/verified in player, not assumed fixed. (Distinct from N-152 empty audio_runs/inferred clock.)
3. **No ARC tag / no on-screen inventory in either source.** B067.md PROPOSED rows carry generic ARC-LOCK/LOOK/CUT-FLOOR/LADDER directions, no ARC-9/ARC-13ARROW tag for this beat; JSON `motifs:[]`, `on_screen_text:[]` with note "not frame-verified; other labels not inventoried", purpose "draft: needs Hadi". PLAN cannot tell from these files alone that B067 must mirror boat Speed→third direction and preserve 13-arrow continuity. Tag B067.md ARC-9/13ARROW and inventory labels before PLAN use.

Gaps: real picture nodes/camera/arrow count, C cut frames, splice-glitch verification, player frames, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-327,B067,CODE,17:20,17:22,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
