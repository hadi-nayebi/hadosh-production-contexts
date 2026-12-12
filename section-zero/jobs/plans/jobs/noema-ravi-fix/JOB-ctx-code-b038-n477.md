---
id: N-477
beat: B038
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
arc: ARC-4
---

# N-477 CODE B038 observe

ARC: ARC-4 (perpendicular independence proof; src: JOB-arc-tag-b036-048-n235.md B038 row, B038.md CONCEPTS C038-1). 13-arrow rule n/a pre-B039 pair.

Preflight PARTIAL PASS, not SKIP: read as text only, no code run — sz-jobs `plans/context/B038.md` (sources_read:12, gaps_open:23, plan_ready:no, updated 2026-12-11 16:34), local fragment `jobs/J0118-values-merge/work128/sc/section-zero/b036-040.json` B038 block (only b036-040.json on host), prior W JOB N-255 for dedup. Live polish fragment/root absent on host; B038.md cites live blob d36ccde9 — Ravi must confirm on live head. json_writes=0.

3 load-bearing claims, 0 duplicates vs N-255/B038.md, gaps_closed=0, plan_ready=no:

1. **Local CODE copy is picture-empty and stale — integrating it ships voice over nothing.** Local b036-040.json ends `nodes:{} signals:{} cues:{} tracks:{} assets:{}`; B038 block is metadata only (motifs/on_screen_text empty, purpose/on-screen "draft: needs Hadi", status "cut only (polish scope)"). Yet B038.md STABLE describes a built live beat (b036-world 69 prims, lift, chip swap, 3 pulses). The local copy cannot reproduce or verify any of that; CODE review from this host is review of a shell, not the film.
2. **Clock/voice conflict between local copy and live record.** Local B038 = 265.005–274.205, audio.voice="Hadi cloned-voice take as recorded in the cut", timing "estimate 9.2s; P068 replaces with measured Ravi take", no voice_mode. B038.md live = 264.205–273.217 (start −0.800s, end −0.988s vs local), voice-b038=`ravi-b038` Ravi *placeholder*, hadi null. So (a) no single clock can be taken from local CODE, and (b) Ravi-only zero is unprovable from local text and, per B038.md, rests on a placeholder take — clip-level player audit required, no conditional pass.
3. **B038.md gate state is internally inconsistent.** Header says plan_ready:no missing "## CONCEPTS C### ids (CPT-B036-B039 not done)" and gaps_open:23, but body records CPT-B036-B039 done 16:00 (C038-1 assigned) and GAPS list shows most items [x] closed with only ~2 open. A dashboard/gate reading frontmatter will keep B038 blocked for a reason the body says is resolved, and gaps_open:23 overstates open work — frontmatter must be reconciled by owner/reviewer before plan_ready can move.

Gaps: live fragment not on host, player/frame check not done, Hadi chat wording still unverified in transcript (B038.md open gap), chip [6,2,3] source not in glaze. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-477,B038,CODE,17:44,17:46,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,local J0118 b036-040.json shell (live fragment absent on host)`
