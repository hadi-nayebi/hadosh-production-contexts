---
id: N-324
row: CTX-CODE-B064
beat: B064
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b064-n324.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:19"
end: "17:21"
branch: muse/sz-jobs
---

# N-324 CODE B064 observe (text only, no code run)

ARC: house-duplicates-boat / delta step -> house direction (concept space: boat->houseboat difference gives house), src: `plans/context/B064.md` hadi_direction[3] LADDER + hadi_direction[0] ARC-LOCK. Intended picture per JSON visual.notes: copied step grows only after reaching origin, resolves into direction labeled house, houseboat+short step held in view for "live on", then approach to house cluster resumes.

Preflight PASS (not SKIP): `section-zero/sz-jobs/section-zero/jobs/plans/context/B064.md` read; JSON text read at `jobs/jobs/J0118-values-merge/work128/sc/section-zero/b061-065.json` (stretch b061-065, build P074, kind space3d). No code run, json_writes=0.

3 load-bearing claims, 0 duplicates vs N-149 (staged p074-exec audit):
1. **sz-jobs JSON has no picture code for B064 — intended move is prose only.** `nodes:{}, signals:{}, cues:{}, tracks:{}` for the whole b061-065 fragment, despite kind `space3d` and visual.notes requiring step-grow, house label resolution, houseboat hold, and cluster approach. B064.md agrees: STABLE "Not in the live video… Nothing stable yet", narration PROPOSED/raw src:none, gaps W unread / C unkeyed / H memory-only. Decision: do not count B064 CODE as built from this tree; picture nodes/pulses/camera must be synced or authored before PLAN/integrate, plan_ready=no.
2. **Clock/base diverges +10.490s from the staged fragment N-149 audited — merging without shift misplaces everything.** Here B064 start 435.945 end 442.481, voice-b064 ravi-b064 436.045-441.685 gain 0.861 (5.640s take + ~0.90s gap, internally consistent); N-149 staged B064 was 425.455-431.991. Any staged nodes/pulses/labels imported into this base need +10.490s, and vice versa. Also `audio.voice` notes a Hadi take exists (`assets-intake/grounded/takes/voice57.wav`) and voice_mode is prose "ravi (hadi take exists…; P063 adds the hadi variant)" — Ravi-only rests on prose, not a voices{} lock; integrator must not enable the Hadi variant in Ravi-only mode.
3. **Text aligns with ARC, metadata does not close it.** Narration verbatim B064.md ("That step points toward the idea of a house. It is part of what makes the houseboat a boat you can live on."), title "Toward house", unit U05, motifs [M09], talking_point "houseboat step copied to origin points toward house; house cluster" — correct ARC step. But purpose/on_screen_text are "draft: needs Hadi", on_screen_text [] despite intended house/houseboat labels, status "cut only (polish scope). Doc verdict: Strong. Open for review.. Open: Hadi comment #23 (see B063)". No ARC tag in B064.md rows. Fix purpose/label inventory + ARC tag and resolve #23 before PLAN treats B064 as ready.

Gaps: picture nodes/signals/cues/tracks absent in sz-jobs JSON, clock-base reconciliation, Ravi-only voice lock, purpose/labels Hadi, comment #23, W/C passes, player verification, plan_ready=no. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-324,B064,CODE,17:19,17:21,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
