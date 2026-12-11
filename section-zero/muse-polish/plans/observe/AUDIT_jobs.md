# AUDIT — fakery + effectiveness, finished jobs J0001–J0015 (run 1)

Job J0022 · REVIEW/AUDIT · agent 388195e3 · 2026-12-10 23:18–23:27 EST · per DISPATCH §8 · next run ≈ 23:50

## One screen
- **Audited:** 10 finished jobs (J0001–J0007, J0009, J0011, J0015). Running/queued jobs (J0008, J0010, J0012–J0014, J0016–J0019) not audited yet.
- **Faked: 0.** Every commit exists on its branch, every Drive link opens, every commit/Drive time lies inside the logged window, and the four numbers re-run below reproduce exactly.
- **Effectiveness:** 1 effective (J0001), 0 no effect, 0 faked. J0005 is "pending VERIFY" (diff + validator reproduce; the before/after verdict belongs to J0008, still running). The other 8 are observe/plan jobs, so their effect is measured when their EXECUTE job is verified (n.a.).
- **Defects found (organisation, not fakery):**
  1. **J0003 files misfiled on GitHub:** commit edf7f23 put `OBS_motion-meaning_B001-035.md` + `motion-meaning/` under `section-zero/muse-polish/section-zero/muse-polish/plans/observe/` (path doubled) on `muse/sz-plans`. Fix job: move to `section-zero/muse-polish/plans/observe/` (new commit, no force).
  2. **J0004 plan and J0005 execution log not on GitHub:** `plans/plan/PLN-b016-020.md` and `plans/execute/EXE-J0005.md` exist only locally + Drive; `muse/sz-plans` has only `PLN-values-vs-directions.md` in `plans/plan/`. Fix: commit both (sz_job.py `commit` now being taught to include `plans/` by J0018).
  3. **Ledger "took" is registration time for J0001 and J0002** (53:45 vs real 21:44:04 start = 63:19; 0:25 vs real 11:05). The note column says so, but the `took` column misleads stats. Fix: STATS/TLDR must use the TIMINGS rows, not the ledger `took`, for these two.
  4. J0011's Drive copy predates its final header edit (disclosed by the agent; body identical).

## Table

| job | agent | evidence exists | checks reproduce | clock real | diff = instruction | verdict | effective |
|---|---|---|---|---|---|---|---|
| J0001 pipeline + v19 split | 718cb489 | 9c49d79 on muse/section-zero-polish (35 files); Drive DISPATCH ok | **yes**: identity frames 105 new vs old 100/105 equal, vs old2 105/105 (md5, `pipeline/proof/id_*`) = exactly as reported | commit 22:42:00, Drive 22:04:55/22:46:36 inside 21:44–22:47 | files = player/live/capture/scene_include + root + fragments, as briefed | OK | **effective** — split identity-proved; warm review clip 30–48 s vs ~85 s cold (two-minute rule met) |
| J0002 pipeline lessons | 112132f5 | 0b7cf67 on sz-plans; Drive ok | doc 13.5 KB present | commit 22:05:29, Drive 22:05:01, inside real 21:54:36–22:05:41 | 1 file, as briefed | OK (ledger took = registration, see 3) | n.a. (research) |
| J0003 motion meaning | 4a84922b | edf7f23 on sz-plans; Drive ok | counts add up (50+12+7+5 = 74 motions, doc §2) | commit 22:13:14, Drive 22:13:31, inside 22:00:58–22:13:45 | doc + 4 evidence images; **path doubled** (see 1) | OK (misfiled) | n.a. (observe) |
| J0004 PLN B016–020 | c1639f51 | Drive ok, local 29 KB; **not on GitHub** (see 2) | step 15 clock keys found verbatim in J0005 result | Drive 22:43:07, end 22:43:16 | — | OK (not committed) | n.a. until J0008 VERIFY |
| J0005 EXE B016–020 | a81cfa16 | cde2be9 = head of muse/sz-b016-020; review clip Drive 22:52:42 | **yes**: fragment md5 c9704482… equals cde2be9 blob; validator `SUMMARY 0 errors, 0 warnings; 107 beats…; smoothness hits 0` and `SMOOTHNESS {} total 0` (80–232 s) reproduced exactly; step 1 folding-rule opacity [[80.953,1],[81.203,0]] and step 15 teaching clock present as written | commit 22:51:59 inside 22:45:27–22:52:47 | 4 files: root (step 15 teaching clock, owner root), b011-015 (step 1 folding-rule), b016-020, b031-035 (speedboat-ring-pulse owner) = exactly the plan's owner map | OK | **pending VERIFY** (J0008 running) |
| J0006 defect hunt | 40045842 | 04f9675 on sz-plans; Drive ok; evidence jpg/json present | **yes**: houseboat pulse peak 220.653 − onset 220.408 = 245 ms (pulse_align.json) and `pulse-houseboat-b034` exists in live b031-035 | commit 22:46:10, Drive 22:45:39 inside 22:38:30–22:46:23 | 5 files, as briefed | OK | n.a. (observe) — fed P001–P005 |
| J0007 values vs directions | 4674eaa5 | c58a579; Drive ok | doc present | commit 22:55:14, Drive 22:54:51 inside 22:52:13–22:55:21 | 1 file | OK | n.a. (observe) |
| J0009 concept ladder | ac57510b | 46e622b; Drive doc + infographic ok | infographic viewed (Ravi, 23:01) | commit 22:59:13, Drive 22:58:12/14 inside 22:55:18–22:59:22 | 3 files | OK | n.a. (observe) |
| J0011 PLN values + HQ | 8f802110 | a82e042 on sz-plans, 2bd5997 = head of muse/section-zero-polish (HQ.json only); Drive ok | doc present | commits 23:01:39/23:02:13, Drive 23:01:57 inside 22:56:35–23:02:26 | HQ.json only on live branch, as briefed | OK (see 4) | n.a. until P015 VERIFY |
| J0015 language transition | 4a9d8f55 | e04c1fb = head of sz-plans; Drive ok | infographic viewed (Ravi, 23:16) | commit 23:13:21, Drive 23:12:11 inside 23:00:47–23:13:34 | 5 files | OK (frame-by-frame pass not run, disclosed) | n.a. (observe) |

## Effectiveness rate for the TLDR
Measurable jobs finished: 1 → effective 1/1 (100 %), no effect 0, faked 0. Pending verify: J0005. Observe/plan: 8 (n.a.).

## Method / evidence
- Commits, branch ancestry (compare API: every sha is on its claimed branch, ahead/identical, behind 0) and file lists: `plans/observe/audit/gh_audit.py`, `anc.py`, `commits.json`.
- Drive: `hatch_gws_cli drive files get` on all 11 links (created/modified times above).
- Re-runs: validator + scene_motion on `pipeline/jobs/b016-020-exe` (nice 19, no renders); md5 of identity frames in `pipeline/proof/`.
- Not done: no renders (none needed); diffs for doc-only jobs checked by file list, not content.
