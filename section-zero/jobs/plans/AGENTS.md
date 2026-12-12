# plans/AGENTS.md — Section Zero job system (plans/jobs/ctx/*.md + plans/context/*)

Purpose: working memory for the job system — job files, stages, and the PLAN→EXECUTE handoff.
Who reads it: the main chat (HQ), the Context dispatcher, and the Reviews lane.
Upstream: ~/AGENTS.md holds the cross-cutting rules; this file holds only job-system rules.
Load first: plans/CONTEXT_HUB.md (Hadi 18:35, HUB-1836).

- VERTICAL FIRST, ONE COMMIT PER JOB (Hadi 18:46–18:47; ~/AGENTS.md). Jobs run B036→B039 through CONDENSE→PLAN→EXECUTE→VERIFY before breadth; PLAN writes PLN-*.md, EXECUTE applies it to the scene JSON on a parity branch. One enqueued commit per job at its end (jobcommit.py enqueues for the single pusher; workers never call GitHub). Evidence 19:12: PLAN stage 6, EXECUTE 5; PLAN-VERT B036–B051 four plan jobs done-unreviewed + 6 plan reviews in-window; GATE-1854 99fcc53 computed plan_ready into all beat files; B036 first plan-ready (1/124).
- THE PARITY BRANCH EXISTS BEFORE EXECUTE CLAIMS (Reviews 2026-12-11 19:12; evidence: PLAN row 2440 executes "on new branch muse/sz-beat-B036-parity" but the branch 404s at 19:12 — no commits list, no head. A PLAN job's end commit creates the parity branch (or verifies it via the branch API) before EXECUTE claims the job; EXECUTE never claims a job whose branch does not exist. Signal next run: muse/sz-beat-B036-parity has a head sha; no EXECUTE claim on a 404 branch.
