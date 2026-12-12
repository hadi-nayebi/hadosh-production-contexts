---
id: N-460
row: CTX-CODE-B021
beat: B021
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:41 EST"
attempts: 1
report: JOB-ctx-code-b021-n460.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:39"
end: "17:41"
branch: muse/sz-jobs
---

# N-460 CODE B021 observe — SKIP primary (live JSON + CODE scripts not reachable locally; read-only text, no code run)

ARC intended: ARC-3 hinge 1D→2D — "one more number to every word… two numbers… a point on a plane", tag `[8]`→`[8, −5]`, stickers rise with camera into 3D, grid lands (sz-jobs B021-025.md §1/F10). Distinct from N-237 (W primary wording/glaze); this is the CODE B021.md + scene-JSON check. Row: CTX_JOBLIST.md:2119 `2125 | B021 | CODE | pending (scripts twodrev/fabrication/remap/build.py, twodrev/export.py)`.

Preflight: FAIL/SKIP — primary CODE sources not reachable on this machine, so no node/cue/pulse/voice audit vs intended is possible; not faked from plan text.

3 load-bearing claims, 0 duplicates:
1. **Live scene JSON and CODE scripts are absent locally.** No `twodrev/**/*.py` and no `b021-025.json` exist under `~/workspace/section-zero` (only `assets-intake/`, `sz-jobs/`); the sole local copy, `hidden_files/audit/b021-025.json`, is a pointer stub ("too large to display (1137650 bytes)", raw URL + SHA b9dc36a8), containing zero B021/pulse text. Decision: CODE verdict is SKIP, not PASS/FAIL on `two-numbers/vessels/*`, `pulse-numbers-b021`, cues, or 13-arrow/local-space count; sync live fragment + twodrev scripts, then re-run.
2. **Context B021.md cannot substitute for the JSON.** `sz-jobs/section-zero/jobs/plans/context/B021.md`: plan_ready no, sources_read 0, gaps_open 4 — CLOCK.md has no B021 row (cut unmeasured, final_script start 125.21 est>cut), STABLE unsynced ("live fragment b021-025.json not opened; gh.py GET errored"), EVENTS empty, HADI unread. Decision: intended timings in B021-025.md (123.578–131.512 scene, pulse cue 127.640→peak 127.790) stay proposal-only (plan header: "v2.1 proposal, not approved", scene f9f36ea at render time) — never copy them as live CODE truth.
3. **Plan-time defects are stale until re-verified in live JSON.** B021-025.md §2/§6 record swap double-image 128.0–128.3, "numbers" pulse +95 ms late on a moving tag, static motor-yacht through the lift, label cap ≈16–22 px / contrast 4.72–5.53:1 — all measured against f9f36ea, with F1/F3/F6/F7/F9/F10 fixes planned since. Decision: do not re-report these as current CODE findings (duplicate + possibly fixed); CODE re-run must check each against synced live fragment and frames before any gap closes. gaps_closed=0, plan_ready=no, json_writes=0.

Gaps: live b021-025.json sync, twodrev scripts, B021 clock row, event table, placed-voice onsets, player frames. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-460,B021,CODE,17:39,17:41,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,2125`
