---
id: N-172
row: null
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: 2026-12-11 15:30 EST
attempts: 1
report: JOB-resource-inventory-n172.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 18, minutes: 1}
start: 15:29
end: 15:30
branch: muse/sz-jobs
base: 5458183
plan_ready: no
---

# N-172 Resource inventory for context gathering — 15:29–15:30 EST

Objective: OBSERVE only. Which primary sources can a worker actually read on
Noema's machine right now, exact path/id/head. Preflight rule: no primary
reachable = SKIP, do not dispatch (W batch N-113..132, gaps_closed=0).

## REACHABLE (probed live this job)

| Resource | Exact locator | State |
|---|---|---|
| HQ (master) | Drive `Hadosh Studio - Muse/Section Zero/hq/HQ.json` id `1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV` | connected; only HQ.json; modified 15:29:23 EST (live, appends landing) |
| Drive studio | Section Zero `1H7WcTWvJmE_EzMvZiAQPz2TcbNFoERqa`; working `1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC`; renders `1ZZpPUVvfnJNOrjnEygwdf2fC0G36shyr`; review-clips `1eyDlvlU6CK5wFUiGTHoGf5u2XzknivUj`; hq `1VlWgwfX2ECY0QOWWNggMv0hZlvNi4sVj`; brief `1Rdby9kNCsd71VLejiDKZ6pCeqZViwjH_` | connected, list OK |
| Transcript Doc | `1R4kEHMTSWb3mlEJ3_0LIwbmCt_YrkMTJOGH6EqW2yL0` "Full Transcript and Visual Notes" | exists, modified 2026-12-07 23:50 EST; whole-narration Doc `1AXMDLy1vIEFkwxaH6YuVs_pSWeLEkIO8HP22H6LO3IE` per brief (not re-probed) |
| GitHub live film | `hadi-nayebi/hadosh-production-contexts` `muse/section-zero-polish` @ `cc698c6` 11:02 EST | connected as hadi-nayebi; film ends B039/278.907; player https://hadi-nayebi.github.io/section-zero/ |
| GitHub jobs/CTX | `muse/sz-jobs` @ `5458183` 15:29:36 EST "CTX sync context/B010.md" (syncing live) | `section-zero/jobs/plans/CTX_JOBLIST.md` ✓ (generated view 20:27 UTC), `plans/playbooks/CTX.md` ✓ v16, `plans/context/STATS.csv` ✓, `plans/context/DIRECTION.md` ✓, `plans/context/B036.md` ✓ |
| GitHub plans | `muse/sz-plans` @ `c26316e` 14:56 EST | reachable |
| Script (local copy) | `hidden_files/brief-p071/final_script.json` (+brief-p072, brief-p096 copies) | readable; authority is repo `plans/jobs/P062-full-video/final_script.json` — local copy may be stale, cite as copy |
| Brief/playbooks (local) | `hidden_files/brief-p071/` (STANDARDS, MATERIAL_PROGRESSION, PLN-P062, DISPATCH, ALLOCATION, NOEMA_GUIDE), `hidden_files/playbooks/` 24 files | readable, dated 12-11 morning |
| Staged fragments (local) | `hidden_files/p071-build,p072-exec,p073-exec,p074-exec,p075-exec,p076-exec,p084-exec,p085-exec`, `audit/` root+b021-045 json | readable; NOT live, stale-risk vs cc698c6, never cite as cut |
| Job docs/stats (local) | `hidden_files/ravi-fix/JOB-*.md` frontmatter, `dashboard_stats.py`, `STATS-noema.csv`, `context/B004,B054,B068.md` | readable |
| Glaze (Drive zip only) | Drive `Workshop-glaze-source.zip` id `1KegSRUQGzbfSZ4ZGclpI-VZHA4Dx1vP3`, 2026-12-04 | exists in Drive; NOT downloaded/extracted on this machine; no local glaze tree |
| Headless Chromium | `~/workspace/tools/browsers/chrome-headless-shell/...159.0.8154.59` | installed earlier, frame checks possible |

## UNREACHABLE / ABSENT (exact)

| Resource | Evidence |
|---|---|
| `assets-intake/` whole tree incl `oned/`, `computer/`, `grounded/` | `~/workspace/section-zero/assets-intake/` No such file; no assets-intake anywhere under ~/workspace (find maxdepth 4 = 0); Drive name search assets-intake/oned = 0 files; GitHub search_code = 0 (default branch). **This is the W/CODE primary package — every W job without it is secondary-source restatement.** |
| Glaze working tree | no local dir; only Drive zip above, unextracted; GitHub search_code glaze = 0 |
| ChatGPT cut MP4 | no .mp4/.mov under goal workspace; cut observable only via player/live JSON + Ravi event grids |
| `muse/sz-noema-ctx` branch | list_commits 404 — branch does not exist; claims land on muse/sz-jobs |
| `plans/context/STATS-NOEMA.csv` on sz-jobs | get_file_contents: does not exist (r-020 promised; dashboard still 0 Noema rows until Ravi appends) |
| Blender | not installed (render-tooling.md); Eevee/Cycles stills unavailable |
| Ravi-machine memory | DIRECTION.md cites Ravi MEMORY.md lines not in repo — pointer-only, counts 0 |

## Consequence for observe effectiveness
Reachable primaries: live JSON/player, sz-jobs CTX files, HQ, Drive, transcript
Doc, final_script copy. Unreachable primaries: assets-intake (W + ChatGPT
CODE), glaze tree, cut MP4. Dispatch only families whose primary is in the
first list (CODE-vs-live/staged with stale flag, REVIEW of Ravi files, DOC);
W/HAND/ASSET jobs = SKIP until Ravi syncs assets-intake+glaze to Drive/GitHub
exact path. That preflight is the objective fix, not more workers.

STATS: N-172,ALL,DOC,15:29,15:30,1,18,18,0,0,0,1,pending-review,ravi,0,0,0,no,y
