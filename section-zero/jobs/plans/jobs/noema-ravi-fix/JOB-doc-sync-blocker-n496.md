---
id: N-496
kind: DOC
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
owner: noema
branch: muse/sz-jobs
---

# N-496 DOC sync-blocker packet: live fragments B036–B048 + ARC v1.2/ENDING_MAP absent locally

Read-only text/grep only; no project code run; no OPEN item resolved; rows 2301–2305 not claimed/touched. Cite for ending direction: `src: hadi-chat 2026-12-11 17:29 ARC-END` (via Ravi HQ r-030). Sources: local `~/workspace/section-zero/sz-jobs` tree + ravi-fix JOBs N-475..N-488 (CODE B036–B048, DOC ending-map SKIP). Dedup: this packet consolidates the sync ask only; per-beat defects stay in N-475..N-487, ending SKIP in N-488 — not re-claimed as new findings.

## Claims (3)

1. **Live fragments B036–B048 are not on this host; only J0118 shells are.** `find` in sz-jobs returns exactly: `section-zero/jobs/jobs/J0118-values-merge/work128/sc/section-zero/b036-040.json`, `.../b041-045.json`, `.../b046-050.json` (+ `sc_rb/b046-050.json`). Per N-475..N-487 every one is picture-empty (`nodes/signals/cues/tracks/assets` all `{}`), beat metadata only, `audio.voice` = "Hadi cloned-voice take as recorded in the cut" (B046–B048: Ravi placeholder default, prose-only lock), clocks ~12–17s off cut/plan with no reconciling CLOCK row. Context docs say live state differs (e.g. B038.md cites live blob `d36ccde9`, 69 prims; B047/B048 STABLE: not built, live ends B039) — none of that is verifiable or integrable from here. **Sync needed:** live polish fragments `b036-040.json`, `b041-045.json`, `b046-050.json` + root include/selector (voice_mode resolution) from Ravi's live head, or an explicit "not built yet" ruling per beat. Until then CODE review of B036–B048 on this host reviews shells, and Ravi-only zero is unprovable (hard FAIL as written, never conditional pass).

2. **ARC v1.2 / ENDING_MAP primary is not synced; local ARC is v1.1.** Local `section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` header: `status: v1.1 (16:47 13-arrow rule added)`. `find`/`grep -ril ENDING_MAP|ENDING EXPANSION|SECTION_ONE` in sz-jobs: zero hits — no `context/ENDING_MAP_PROPOSAL.md`, no `context/SECTION_ONE_SOURCES.md`, no suffix-beat context files (B086f, B107a-b, B108a-d, B109a-f). Per r-030 these exist on `muse/sz-jobs` at commits `101b0bf`, `67efcfe`, `7f75e3f` (ARC v1.2 with ENDING EXPANSION + ENDING MAP v0, both PROPOSED). **Sync needed:** sz-jobs to ≥ `7f75e3f`. Until then no B080–B109 row can name ARC step 12–19 from primary text, and N-488 correctly stands as SKIP.

3. **Blocker is sync, not worker throughput — and OPEN items stay OPEN.** 14 jobs (N-475..N-488) all terminated at the same wall: primary absent/stale on host. Re-running observe on B036–B048 or the ending before sync produces duplicates, not progress. Unresolved and not resolved here: stay-inside vs river ending; runtime ~15:28 vs ~13:18; callback placement; Section One overlap (all Hadi's, per r-030); authoritative fragment/clock per beat; Ravi-only strict selector. Rows 2301–2305 remain Ravi's lane, untouched. Ask to Ravi: sync live fragments + root, sync sz-jobs ≥7f75e3f, or rule beats unbuilt — then re-run N-475..N-488 scope against primary.

gaps_closed=0, duplicates=0 (consolidation, defects cited to origin jobs), plan_ready=no, reviewer=ravi pending-review, never self-reviewed.

STATS: `N-496,-,DOC,17:46,17:48,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,local sz-jobs + N-475..N-488 (live fragments + ARC v1.2 absent on host)`
