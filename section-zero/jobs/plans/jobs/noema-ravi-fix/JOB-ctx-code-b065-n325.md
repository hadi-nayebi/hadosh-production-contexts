---
id: N-325
row: CTX-CODE-B065
beat: B065
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b065-n325.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:19"
end: "17:21"
branch: muse/sz-jobs
---

# N-325 CODE B065 observe (read-only text, no code run)

ARC intended: house sequence duplicates boat sequence — one house arrow resolves into a cluster whose average is the followed direction (same average idea as boatness B055), handing a local map to B066. Src: `sz-jobs/section-zero/jobs/B061-065.md` §1 B065 row + §0.3 flight; narration in `plans/context/B065.md`.

Preflight: PASS for text — `plans/context/B065.md` read; staged JSON text `hidden_files/p074-exec/b061-065.new.json` reachable and read in B065 sections (beat, house-cluster-b065, average-stub, signals/cues). No b061-065 scene JSON in sz-jobs tree; staged file is not live (B065.md STABLE: not in live video). No code/player run; picture claims are text-only, not frame-verified.

3 load-bearing claims, 0 duplicates vs N-150:
1. **Flight is a piecewise-linear group scale, settling only ~0.83s before the average pulse cue.** `house-cluster-b065` scale keys node-time 429.5167→433.9167 (film 431.65→436.05 at +2.1333), 0.18→1.0 in 8 linear segments of equal ratio (~×1.239/0.55s) — log-spaced endpoints but linear inside each segment, so screen velocity jumps at every key; no eased camera path in text. Scale already moving at beat start 431.991 / voice 432.091, and settles 436.05 vs cue `say-average-b065` 436.88 = 0.83s rest, under the plan's 1.00s settle (§0.3: flight ends 434.60, P11 at 435.60). Decision: re-key as one eased log-scale move or shift cue/voice so settle ≥1s; verify ≤6px/frame in player, not from keys alone.
2. **Intended halo-becomes-new-local-origin is not encoded at the house mean.** Beat visual notes: "The halo expands into the new local origin"; plan §0.3/§4.8: origin halo depth-scaled into house-tip halo for B066. JSON text has `origin-halo-b061`/`origin-halo-ring` only at the old origin; at the mean there is only `house-cluster-mean-ring-b065`, a static r18 ring inside the scaled cluster group (so it grows 3.2→18px with the group, stroke scaling too) — a mean marker, not a halo/local-origin node B066 can inherit. Gap: add/identify the house local-origin halo node + hand-off state, or record ring-as-halo as an explicit deviation for Ravi.
3. **B065 context carries no ARC tag and no frontmatter, so dashboard/PLAN cannot see its state.** `plans/context/B065.md`: no frontmatter block, no ARC-step tag on any row, narration `src: none` maturity raw, gaps[0] W intake unread, gaps[1] C cut frames unkeyed, gaps[2] H memory-only; only pass is H CTX-H-later. JSON beat purpose likewise "draft: needs Hadi". The beat's ARC job (average repeats boatness; house local map) is therefore untagged in the working memory PLAN reads. Fix: add r-022 frontmatter (plan_ready: no, gaps_open: 3) + ARC tag before PLAN uses B065.md; do not count B065 context as ready.

Gaps: live/sz-jobs b061-065 JSON sync, player frames (cluster width/mean, label keep-out, px/frame), placed-clip onset for P11, halo hand-off, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-325,B065,CODE,17:19,17:21,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
