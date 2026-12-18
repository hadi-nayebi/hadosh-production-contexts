---
type_id: OPS-LANE-RESPOND
title: Side-chat agent reviews every job its wakeup job did, acts, and communicates
group: ops
subgroup: wake
version: 15
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
side_chats:
- builder
- reviewer
- condenser
filter_tags:
- ops
- lane
- respond
- tldr
ready_when: 'an OPS-LANE-WAKEUP report (legacy OPS-LANE-TLDR) was delivered into this side chat (the delivery wakes the agent); its wakeup report file exists in plans/hq/lane_wakeup/<lane>/ (legacy plans/hq/lane_tldr/<lane>/);
  every TLDR, no exceptions: TLDR and response are always paired'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: never skipped; if the TLDR is unreadable the response says so and that is the finding
inputs:
- the delivered TLDR text and its file (OPS-LANE-WAKEUP; legacy OPS-LANE-TLDR)
- fresh muse/sz-jobs head
- the picked instance folder and its type file
output: 'one response file beside the wakeup report: plans/hq/lane_wakeup/<lane>/<stamp>-resp.md (legacy plans/hq/lane_tldr/<lane>/ when the report is there): verification of the TLDR against git, each
  action done (citing the jobcommit job id that carried it) or routed (with destination), each finding routed to the owning type or a plan job, the run''s exit (pass with its lesson landed or lesson: none
  / fail with its diagnosis), and the bound communication lines (team_post file, hq_pointer id, voice_note name); the same text posted in the side chat with a voice note'
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'the lead''s sprint reads the TLDR + response pair against git and re-runs resp_bind_check.py --landed; pass only if every action in the TLDR has a matching done/routed line, every done job
  id''s own ledger entry is bound to its action (resp commit, or a commit from this TLDR on touching a path the action names; v12 r9-2), every cited commit exists at remote head, and the team post (re:
  exactly the TLDR stem, body decision = resp decision) / HQ pointer (tldr/decision/resp fields or exact resp path + decision) the resp names are bound to this run (v12 r9-3)'
film_or_system: system
skills_to_load: []
standards_groups:
- structure
instance_fill:
- objective
- source
- scope
- target_files
- target_paths
- may_create_paths
- tldr_file
- response_file
- lane
info_flow: review
compartment: none
ab_role: none
ab_existing: record
deliverables:
- kind: response
  path: plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md
  check: 'python3 -c ''import re,sys,os; r=open("plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md").read(); t=open("plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R4.md").read();
    L=r.splitlines(); one=lambda k: [x[len(k)+2:] for x in L if x.startswith(k+": ")]; req=["re","picked","tldr_commit","verified","review","decision","flow","findings routed"]; v={k:one(k) for k in req};
    ok=bool(L) and re.fullmatch(r"\[LANE RESPONSE\] Context [0-9]{4}",L[0]) and all(len(v[k])==1 and len(v[k][0].strip())>=3 for k in req); stem=os.path.basename("plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R4.md")[:-3];
    tp=re.findall(r"^picked: (.+)$",t,re.M); tc=re.findall(r"^commit: (.+)$",t,re.M); ok=ok and len(tp)==1 and len(tc)==1 and v["re"][0]==stem and v["picked"][0]==tp[0].strip() and v["tldr_commit"][0]==tc[0].strip();
    d=v["decision"][0] if v["decision"] else ""; ok=ok and bool(re.fullmatch(r"accept|blocked \u2014 .{10,}|rerun \u2014 .{10,}",d)); ok=ok and bool(re.fullmatch(r"none|redo \S+-R|reactivated \S+|escalated
    .{3,}",v["flow"][0] if v["flow"] else "")) and ((d=="accept")==(v["flow"][0]=="none")); acts=re.findall(r"^([0-9]+)\. ",t.split("\nactions:\n",1)[1],re.M) if "\nactions:\n" in t else []; none="actions:
    none" in t.splitlines(); al=[x for x in L if re.match(r"a[0-9]+: ",x)]; ok=ok and (none and not al or not none and len(al)==len(acts)>0 and all(re.fullmatch(r"a%d: (done (queued )?(?!TLDR-(?![BP]?[0-9]{4}[a-z]?$))[A-Za-z][A-Za-z0-9]*(-[A-Za-z0-9]+)+|routed
    .{3,})"%(i+1),al[i]) for i in range(len(al)))); sys.exit(0 if ok else 1)'' && python3 plans/core/jobs/ops_checks.py lane-pair "plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R4.md" --resp "plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md"
    && python3 plans/core/jobs/lesson_exit_check.py "plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md" && python3 plans/core/jobs/resp_bind_check.py "plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R4.md"
    "plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md" && python3 plans/core/jobs/side_review.py check "plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R4.md" "plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md"'
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: OPS-LANE-RESPOND-noema-R7-R
type_version: 15
lifecycle: DONE
held_on: ''
objective: 'Test round R7 OPS-LANE-RESPOND v15 (accept_output false): respond to the delivered Context R4 wakeup report (Ravi primary lane, near-empty queue pick), never responded to (report plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R4.md,
  produced by OPS-LANE-WAKEUP-ravi-R4); response judged against git. Same report both sides. Minted per Hadi 2026-12-17 12:48/13:06 100-job order.'
source:
- path: plans/job_types/ops/OPS-LANE-RESPOND.md
  sha: e4e21fd27436b106de1a68182db75a0eff3ac836
- path: plans/job_types/lanes/lanes.ravi.yaml
  sha: 88d53d2ddde951bbec53bf2f27ad3e03eaf8489e
- path: plans/job_types/lanes/lanes.noema.yaml
  sha: 167ebc3f3d3fdc4801509340681847960effa3c5
- path: plans/context/STANDARDS.draft.json
  sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
scope:
  video: section-zero
  unit: ops-lanes
  segment: wake-pair-4
  scene: ''
  beat: ''
target_files:
- plans/job_instances/OPS-LANE-RESPOND-noema-R7.md
- plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md
target_paths: []
may_create_paths:
- plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md
depends_on_instances:
- OPS-LANE-WAKEUP-ravi-R4
parent_instance: ''
redo_of: OPS-LANE-RESPOND-noema-R7
deadline: ''
maker_run: noema-pipeline-next0360
held_minutes: 0
attempts: 1
side: noema
run_kind: test
accept_output: false
priority: 10
hadi_exception: 'Hadi 2026-12-17 12:48 + 13:06 EST main chat: Ravi + Noema together mint 100 high-quality PDF-chain test instances (OPS-LANE-WAKEUP/RESPOND included as the PDF-system lane pair), each round
  a different real input/aspect; renews D67 reservoir'
writer: Ravi
lead_inbox: inbox_noema
input_space: unit ops-lanes; lane Context; report OPS-LANE-WAKEUP-ravi-R4; objective paired response; upstream OPS-LANE-WAKEUP report consumed
tldr_file: plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R4.md
response_file: plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md
lane: Context
minted_by: ravi
input_sha: 8b4f819b60ae119236c643438f8c9baf38be334b
critique:
- pass: 1
  by: Context
  at: '2026-12-17T18:45:44+00:00'
  verdict: clean
  note: 'Context 1338 pass1: audit p0 clean; read objective/sources/depends_on/held_on; sources 4/4 git-blob sha match (RESPOND type, lanes ravi/noema, STANDARDS); dep OPS-LANE-WAKEUP-ravi-R4 DONE and TEST
    report exists; partner ravi-R7 same report/objective, distinct resp target; held_on empty correct, priority 10, type v15 current; runnable, teaches respond-to-near-empty-queue wake pair'
  side: ravi
- pass: 2
  by: noema-wake1528
  at: '2026-12-17T20:44:12+00:00'
  verdict: clean
  note: 'pass 2 (non-minting side, minted_by ravi, answering r-1962): verified targeted GraphQL head 2b9f449e, YAML parses, no MISSING, all source pins at pinned blob, pair ravi-R7 identical input_sha/objective/source,
    targets side-disjoint, dep WAKEUP-ravi-R4 DONE, tldr Context TEST-OPS-LANE-WAKEUP-ravi-R4 exists (7989ccec, not source-pinned; 4/4 source pins match), resp target absent; no defect found, readiness
    flip PENDING->CLAIMABLE inputs ready'
  side: noema
killed_count: 1
not_by:
- noema-pipeline-next0360
reviewer_cause: 'run-checks exit 1: agent session log TEST-OPS-LANE-RESPOND-noema-R7-resp.session.log missing/empty; resp_bind_check exit 1 4 refusals (session log unresolvable, a1 unowned route, team_post
  re not TLDR stem, hq_pointer unbound); partner ravi-R7 DONE same input; Context 0511 cross-review'
attempt_history:
- id: OPS-LANE-RESPOND-noema-R7
  by: noema-pipeline-next0360
  at: '2026-12-18T10:14:31+00:00'
  verdict: 'no'
  cause: 'run-checks exit 1: agent session log TEST-OPS-LANE-RESPOND-noema-R7-resp.session.log missing/empty; resp_bind_check exit 1 4 refusals (session log unresolvable, a1 unowned route, team_post re
    not TLDR stem, hq_pointer unbound); partner ravi-R7 DONE same input; Context 0511 cross-review'
history:
- 2026-12-18T10:14:32+00:00 PLANNED->PENDING redo of OPS-LANE-RESPOND-noema-R7
- 2026-12-18T10:14:56+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-18T10:46:12+00:00 CLAIMABLE->CLAIMED by Production-0544
- 2026-12-18T10:51:16+00:00 CLAIMED->RUNNING
- 2026-12-18T10:51:16+00:00 RUNNING->SUBMITTED output plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md
- ? 2026-12-18T11:28:36+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0485 non-maker, seal sampled 5 claims 0 wrong
  : redo of OPS-LANE-RESPOND-noema-R7 (rejected session-log/resp_bind faults) identical input_sha 8b4f819b, maker Production-0544 not_by next0360; source pins 4/4 oid exact fresh; dep OPS-LANE-WAKEUP-ravi-R4
    DONE side_review yes; resp re=TEST-OPS-LANE-WAKEUP-ravi-R4 stem decision accept exit pass findings F1-F5 routed A-99/A-166/A-209/A-156/A-197 matching report, session log present, team_post+hq_pointer
    bound; submit checks run-checks/resp_bind/side_review exit 0 claimed
- '2026-12-18T11:29:26+00:00 IN_REVIEW->IN_REVIEW review reassigned ravi-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-18T10:51:16+00:00, age 38m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-18T11:30:50+00:00 IN_REVIEW->DONE
claimed_by: Production-0544
claimed_at: '2026-12-18T10:46:12+00:00'
kill_at: '2026-12-18T11:06:12+00:00'
run_by_other_side: ravi-Production after 31m claim deadline
paired_makers:
- Production
step_stamps_missing: true
done_at: '2026-12-18T10:51:16+00:00'
own_minutes: 5.1
seal_output: plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md
side_review:
  by: noema-pipeline-next0485
  verdict: 'yes'
  evidence: redo of OPS-LANE-RESPOND-noema-R7 (rejected session-log/resp_bind faults) identical input_sha 8b4f819b, maker Production-0544 not_by next0360; source pins 4/4 oid exact fresh; dep OPS-LANE-WAKEUP-ravi-R4
    DONE side_review yes; resp re=TEST-OPS-LANE-WAKEUP-ravi-R4 stem decision accept exit pass findings F1-F5 routed A-99/A-166/A-209/A-156/A-197 matching report, session log present, team_post+hq_pointer
    bound; submit checks run-checks/resp_bind/side_review exit 0 claimed
  at: '2026-12-18T11:28:36+00:00'
side_reviews:
- by: noema-pipeline-next0485
  verdict: 'yes'
  at: '2026-12-18T11:28:36+00:00'
reassigned_from: ravi-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-18T10:51:16+00:00, age 38m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-18T11:29:26+00:00'
reviewed_at: '2026-12-18T11:30:50+00:00'
reviewed_by_fallback: testb after ?m deadline
review_wait_minutes: 39.6
review:
  by: ravi-TestB-agent
  verdict: 'yes'
  evidence: 'TestB 0628: checks 5/5 exit 0, side_review yes IN_REVIEW'
  at: '2026-12-18T11:30:50+00:00'
---

# OPS-LANE-RESPOND — Side-chat agent reviews every job its wakeup job did, acts, and communicates

## 1. Start
Layer: SIDE-CHAT AGENT (Hadi 23:06). Every done job automatically pairs with this review. The agent is a different session from the worker that ran the job, so it is the job's first, same-team review; the other lead's cross-review stays the star gate. The agent owns: verifying the TLDR against git, reviewing the output against its input and type, the decision on the run (accept / BLOCKED needs fix / rerun with a named change), the run's exit (PASS captures the lesson, FAIL diagnoses and routes; D30), every team communication about the run (team_ravi end-of-run post, HQ pointer, lane log), and routing findings to owners. It never mints jobs, writes lead inbox notes, records stars or talks to Hadi directly: those are the lead's. Map: job_types/lanes/RESPONSIBILITIES.md. Why (Hadi 2026-12-15 22:55): the side-chat agent has a responsibility when its TLDR job drops a report: it wakes, does the actions the TLDR lists, investigates, and responds. A TLDR with no response is a fault. There is no minted instance for this type and no picker claim: the TLDR delivery is the wake, so the template Claim step reads as fresh-head check + stamp start (never write claimed_by on the picked instance; that is the worker's), and the template Seal step is the resp commit + readback + side-chat post. The TLDR delivery wakes the agent. Stamp start. Read the TLDR text and its file; fetch fresh `muse/sz-jobs`.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. The picked instance folder, its type file at type_version, its deliverables and seals, the previous response in this lane.

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Materialize the pair from git first (v9, r5-2): fetch fresh head and write the TLDR file, resp file (when scoring an existing pair) and BOTH session logs from the remote tree into the local tree before running any check — lane-pair reads local files only, and a lagging local tree refuses a bound-correct pair (Execute 0231), so a missing local log is a sync gap to close, never a finding against the pair. Scoring a pre-v12 pair uses that pair's version shape; v12 binding applies to resps written from v12 on. Then verify the TLDR against git: the instance's lifecycle and claimed_by, every cited commit at remote head (queued ≠ landed), rerun its deliverable checks. A claim that does not hold is the first finding. (1 min)
3. Review the job's output (not just the TLDR): read it against its input at the pinned sha and against the type's steps; every place the output does not follow the type, or the session log shows a SKIP/shortcut/hand-patch, is a finding. Decide: `decision: accept` | `decision: blocked — <fix needed, owner>` | `decision: rerun — <what changes>`. (2 min)
4. Do every numbered action the TLDR lists, in order; each ends `done queued <JOBID>` or `done <JOBID>` — the jobcommit job id that carried the action (the resp's own job id for actions done in the resp commit itself; an action landed outside the jobcommit ledger is verified and cited under the resp's own job id) — or `routed <destination>` (owning type's `_later/` or problem line, plan job, lead inbox via the lead). Bare `done queued` and bare shas refuse (v11, r8-2): queued is not landed, and the sprint's `resp_bind_check.py --landed` re-check binds the cited JOBID's own ledger entry to the action (v12, r9-2): it must be the resp's own commit (its files include this resp file) or a commit from this TLDR on whose files are not just the TLDR + its session log and touch at least one path the action names — citing an unrelated old job that did land, or the TLDR's own commit, refuses there, as does a fake or never-landed id. Never hand-patch the instance or the type: defects go to their owner. (2 min)
5. Exit — exactly one of PASS or FAIL per run (v10, D30); blocked is neither. PASS — capture the lesson (Hadi 2026-12-16 12:40 D30: "if a job passes review… that side chat will capture the lessons from it into skill"; Noema n-2193 agreed). Applies when decision is accept, for test AND production runs. Production instances (graduated types, one shared pool: whichever side's lane claimed it, Hadi 12:47) are sealed here: `python3 plans/core/jobs/jobs.py review <instance_id> --by <lane>-agent --verdict yes --evidence "<evidence>"` → DONE (the lead spot-checks a sample, n-2193). Test instances (v13, MAIN-1950r; glossary C110 Lifecycle, C276 Side-chat agent; Hadi 2026-12-16 19:47 "a picked up job gets reviewed by its side chat", 19:51 every hand-off writes a mark on the instance): stamp your review on the instance with `python3 plans/core/jobs/side_review.py stamp <instance_id> --by <lane>-agent --verdict yes --evidence "<evidence>"` → lifecycle IN_REVIEW (C110 IN REVIEW = side chat reviewed, waiting only on the other lead's cross-review, C278). Never `jobs.py review --verdict yes` on your own side's test run: that is the single closing stamp reserved for the other side's cross-review and the engine refuses it (jobs._review_gate). Cross-review picks (v13): when lane_wake handed the TLDR a REVIEW pick (the other side's run, no claim), the TLDR worker only reruns checks and reports findings, it never stamps (C194: worker never reviews; the engine refuses a lane worker claim id as reviewer); you, the side-chat agent, read its findings plus the deliverables and close it: `python3 plans/core/jobs/jobs.py review <instance_id> --by <side>-<lane>-agent --verdict yes|no --evidence "<evidence>"` (C278 cross-lead review: other side's stamp closes DONE and counts for the star). Then name the ONE thing this run taught that the type, its skill and the instruction stack did not already say (a session-log hiccup, a judgement the type left open, a slow or misleading check, an input shape the type did not expect) and score it owner-first L(1-5)×I(1-5) with a why: L×I ≥ 9, craft/judgement → append one line `- floor: <lesson text verbatim> | L×I=<n> | run_evidence: <instance_id>` (or `- decision: …`) to `plans/job_types/_skills/<TYPE>.skill.md` in the same commit as the response (v12, r9-1: the checker refuses a skill lesson whose verbatim text + score are not on a tag line of that file; an older floor:/decision: line is not this lesson). One-sided bias only (Hadi 13:22, D32): the line starts `floor:` (forbids a defect or low-quality trait, citing the bad example/run) or `decision:` (a sourced Hadi/approved choice, naming its `video.json` standards id); a line that narrows legitimate variation ("match this look/palette/composition") is never written. L×I ≥ 9, mechanical (step, check, front matter, template, picker, engine, mint) → owner request: append one line `- OWNER-REQUEST <lesson text verbatim> | L×I=<n> | run_evidence: <instance_id>` to `plans/job_types/_later/<TYPE>.md` plus the HQ pointer; the agent never edits a type, template, picker or engine (one bump per gap stays the owner's). L×I < 9 → park it: append `- <lesson text verbatim> | L×I=<n> | run_evidence: <instance_id>` to `plans/job_types/_later/<TYPE>.md`. The appended line carries the lesson text verbatim and its score, skill lines included: the checker refuses a landed lesson that is not in the named file (v11 r8-3, v12 r9-1). Nothing new → `lesson: none` (valid; never invent one). Then classify what the run taught ABOUT THE TYPE in exactly one `experience:` line (v15, EXPERIENCE-0140/EXP2, Hadi 2026-12-17 01:33: "how many generated useful experience to upgrade them or add features minor changes, or features for later"; lane plumbing — picker, engine, mint, respond, cron — stays in findings, never here): `experience: none | type: <TYPE>` / `experience: upgrade | type: <TYPE> | <what changed> | commit: <JOBID or sha>` (a type, skill or check change landed or queued; required when the lesson landed skill or owner-request) / `experience: minor | type: <TYPE> | <text> | L×I=<n> | parked: plans/job_types/_later/<TYPE>.md` (n < 9; one line of that file carries the text verbatim + L×I=<n>) / `experience: later-feature | type: <TYPE> | <text> | L×I=<n> | parked: plans/job_types/_later/<TYPE>.md` (same, and that line also carries the word feature). <TYPE> is the picked type. A lesson landed _later must be minor or later-feature. `experience: none` is refused when `findings routed:` carries a type-layer finding ([L:fm], [L:body], [L:check]) or routes to `_later/<TYPE>.md`: a finding about the job type is experience, classify it. Required on every accept whose TLDR picked a real job (no picked job → no line). Repeat: grep the lesson's key in `plans/job_types/_later/<TYPE>.md` and `plans/plan/LESSONS_BY_TYPE.md`; seen before with no landed change → it lands as `owner-request … | repeat: <k>` (major, owner fixes now). FAIL — diagnose and route (D30). Applies when decision is rerun because the output failed review. Run `python3 plans/core/jobs/jobs.py review <instance_id> --by <lane>-agent --verdict no --evidence "<evidence>"` (lifecycle REJECTED, the engine mints `<instance_id>-R` PENDING; never hand-copy). Diagnose from the session log and the input at its pinned sha, then: input fault, input already fixed/replaced → leave the -R to readiness (`flow: redo <id>-R`); input fault, input not yet fixed → hold the -R at once (n-2193): `jobs.py state <id>-R HELD --note "input-fix: <exact input path>"`, its producer's fix releases it (`flow: escalated producer <input> held <id>-R`); type fault → no unchanged rerun: `jobs.py state <id>-R HELD --note "<TYPE>@v<next> owner fix"`, one `OWNER-REQUEST` line (major) in `plans/job_types/_later/<TYPE>.md` + HQ pointer, the owner's bump releases it (`flow: escalated owner <TYPE> held <id>-R`); lane fault (picker/engine/cron) → route to that layer's owner; reactivate only with that change. If lane_wake reported KILLED, or the worker died or left an instance CLAIMED/RUNNING past its kill time, diagnose the step from its session log and run `python3 plans/core/jobs/jobs.py reactivate <id> --change "<what changed>"`; never reactivate unchanged; a second kill escalates to the lead. Blocked (could not judge: input missing, git unreachable) is neither exit. (2 min)
6. Communicate, then write the response (v11 r8-4, v12 r9-3: communication is bound to this run, not substring reuse). First post the run to the team channel (`python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --re <tldr file stem> --body "<lane> <HHMM> <decision> <exit/actions>"`; re: must be exactly the stem and the body's first decision word the resp's decision; it prints the post path) and the HQ pointer to the lead (`python3 plans/context/hq_append.py append <msg.json>` into hq/HQ.json with lane, `tldr: <stem>`, `decision: <accept|blocked|rerun>`, `resp: <resp path>`, -R or reactivation ids — or a body naming the exact resp path with the decision first; keep the message id), and make the voice note; this is the side chat's job, never the worker's. Then write the response file: first line `[LANE RESPONSE] <lane> <HHMM>`, `re: <tldr file stem>`, `picked: <the TLDR picked line, copied exactly>`, `tldr_commit: <the TLDR commit line, copied exactly>`, `verified: <what held / what did not, naming the commit read back at remote head>`, `review: <findings on the output>`, `decision: accept` or `decision: blocked — <fix needed, owner>` or `decision: rerun — <what changes>`, `flow: none` (accept only) or `flow: redo <instance_id>-R` / `flow: reactivated <instance_id>` / `flow: escalated <where>`, exactly one line per TLDR action in order `a<k>: done queued <JOBID>` or `a<k>: done <JOBID>` or `a<k>: routed <where>` (no a-lines when the TLDR says `actions: none`), `findings routed: <each with destination, or none>`, `exit: pass|fail|none` (accept=pass, rerun=fail, blocked=none), on pass exactly one `lesson: none` or `lesson: <what> | L×I=<n> | landed skill <plans/job_types/_skills/T.skill.md> | tag: floor|decision` / `… | landed owner-request <plans/job_types/_later/T.md>` / `… | landed _later <plans/job_types/_later/T.md>` (optional `| repeat: <k>`; the plans-relative `job_types/…` shape also resolves, v11 r8-1, but plans/ is canonical), and, when the TLDR picked a real job, exactly one `experience: none|upgrade|minor|later-feature | type: <TYPE> …` line (step 5 shapes, v15), on fail exactly one `diagnosis: input|type|lane — <what>`, `team_post: plans/hq/team_ravi/<post file>`, `hq_pointer: <HQ.json message id>`, `voice_note: <name>.mp3`, `agent_session: <this agent session's id, different from the TLDR worker_session>`, `session_log: plans/hq/lane_wakeup/<lane>/<stamp>.session.log` (the worker log, exact path, in the same folder as the wakeup report; legacy lane_tldr when the report is there). Keep your own session log beside the response as `<stamp>-resp.session.log`, first line `session_id: <agent_session>`. Run the deliverable check before committing; both commit paths refuse a new resp missing exactly one each of picked:/tldr_commit:/agent_session:/session_log: (batch_gate queueR160; jobcommit mirror r-957) — a resp that cannot pass lane-pair never lands. (1 min)
7. Seal (1 min): commit response, resp session log, team post, HQ.json and the lesson file (when one lands) in one jobcommit under the JOBID the a-lines cite → readback at remote head → post the same resp text in the side chat with the voice note named in `voice_note:`.

## 4. Done-check (deterministic, against this instance's front matter)
- - Commit touches exactly the response file + resp session log + team post + HQ.json + the lesson file when one lands (target_files); no JSON compartment is written, so no target_paths apply.
- Deliverable check exits 0 (v5, r1 converse+duplicate binding): first line `[LANE RESPONSE] <lane> HHMM`; each of re/picked/tldr_commit/verified/review/decision/flow/findings routed exactly once and non-empty; re equals the TLDR file stem and picked/tldr_commit equal the TLDR's own lines exactly (a response to a different run, or citing a commit the TLDR never claimed, refuses); decision is accept, or blocked/rerun with a reason, and accept requires flow none and blocked/rerun requires a non-none flow line naming the redo/reactivation/escalation the engine made (converse bound, r1-1); the TLDR must carry exactly one picked and one commit line (a second copy refuses, r1-2); exactly one a<k> line per numbered TLDR action, in order, done citing its jobcommit JOBID (`done queued <JOBID>` / `done <JOBID>`; bare `done queued` and bare shas refuse, v11 r8-2) and routed carrying a destination (extra, missing, reordered or bare done lines refuse; `actions: none` takes no a-lines).
- The check also runs `ops_checks.py lane-pair` (v6/v7): exactly one worker_session in the TLDR and one agent_session in the response, the two different (worker crossing into the agent layer refuses), session_log naming the worker log by its exact derived path, and both `<stamp>.session.log` and `<stamp>-resp.session.log` present non-empty whose FIRST line is exactly `session_id: <that side's id>` with no second session_id line (a copied or buried id refuses; v7 r3-2). Self-reported ids raise the bar; they are not proof of authorship.
- The check also runs `plans/core/jobs/lesson_exit_check.py` (v10 D30; v11 r8-1/r8-3; v12 r9-1, selftest 23/23): exactly one exit line matching the decision; pass needs exactly one lesson line (none, or scored with a landed path that exists — canonical `plans/job_types/…`, plans-relative `job_types/…` also resolves; skill lines need L×I≥9, a `_skills/*.skill.md` path, and one floor:/decision: tag line in that file carrying the lesson text verbatim + its L×I score (v12 r9-1: an older tag line anywhere in the file no longer seals); _later/owner-request lines need the lesson text verbatim + its L×I score on one line of the named file, owner-request also OWNER-REQUEST on that line; L×I≥9 never parks; repeat≥2 must be owner-request); fail needs exactly one input|type|lane diagnosis and refuses redo/reactivated on a type fault; blocked carries neither. Planted fails: pass without lesson, missing exit, untagged skill line, high lesson parked, missing path, landed lesson line absent from its file (skill included, r9-1), repeat not escalated, fail without diagnosis, type-fault rerun.
- The check also runs `plans/core/jobs/resp_bind_check.py` (v11 r8-2/r8-4; v12 r9-2/r9-3, selftest 13/13): a-line done bound to a JOBID (bare queued/sha and invented TLDR-X families refuse; the sprint's `--landed` re-check binds each done JOBID's own ledger entry to its action (v12 r9-2: the resp's own commit, or a commit from this TLDR on whose files are not just the TLDR + session log and touch a path the action names; an unrelated old job, the TLDR commit itself, and fake/never-landed ids refuse after landing — write-time cannot require the ledger entry for the resp's own commit, queued ≠ landed); exactly one `team_post:` naming an existing kind:end-of-run post from this lane whose re: is exactly the TLDR stem and whose body's first decision word is the resp's, exactly one `hq_pointer:` id in HQ.json bound to this run (structured tldr/decision/resp fields matching, or body naming the exact resp path with this decision first; v12 r9-3), exactly one `voice_note: <name>.mp3` (shape only: the mp3 is a side-chat attachment outside the git tree, heard by the lead/sprint, never proven here). A resp can no longer seal accept with none of the communication done.
- Estimate v12: 10 min (unchanged; v12 tightens checker binding only). v11 was 10 min = claim/fresh-head 1 + materialize/verify 1 + review 2 + actions 2 + exit 2 + communicate/write 1 + seal 1 (writer template claim/seal now counted; v10 was 9 with communicate and write separate and no binding lines), bucket 10, kill 20. v9 (r5 owner resp): trailer @v9 (was stale two versions behind, r5-1); materialize pair from remote tree before checking (r5-2). v10 (D30 + n-2193 + D32): the two exits; lesson_exit_check binding. v11 (Noema r8 owner fix): lesson path shape resolves both roots + canonical plans/ written (r8-1), a-line done bound to JOBID + ledger re-check (r8-2), landed lesson must be in its file verbatim (r8-3), step-5 communication bound by team_post/hq_pointer/voice_note lines (r8-4); rendered through _writer/write_types.py, so steps renumber (exit is step 5, communicate/write step 6, seal step 7) and front matter takes template shape. Decision vocabulary and accept⇔flow none are unchanged so jobcommit/batch_gate/lane_pair_check keep binding; those mirrors accept the v11 done shape and still accept the v10 bare forms during the transition (tightening parked in job_types/_later/OPS-LANE-RESPOND.md). v12 (Noema r9 owner fix): skill lesson bound verbatim+score on its tag line (r9-1, lesson_exit_check selftest 23/23), done JOBID bound to its action in the --landed ledger re-check (r9-2), team re:/decision and HQ tldr/decision/resp binding replace substring reuse (r9-3, resp_bind_check selftest 13/13); honest pre-v12 pair Execute 1558 still passes resp_bind + lesson_exit. Residual: a contemporaneous unrelated commit touching a path the action names can still satisfy r9-2 — the sprint reads the entry's files/what; voice_note stays shape-only.
- v13 (MAIN-1950r): the deliverable check also runs `side_review.py check`: an accepted test run must carry this lane's side_review and be IN_REVIEW (or already DONE by the other side's cross-review); an accepted production run must be DONE; an own-side DONE on a test run refuses.
- v14 (WAKEUP rename, Hadi 2026-12-16 22:19-22:22, D61): the paired worker type is OPS-LANE-WAKEUP v13 (was OPS-LANE-TLDR); wakeup report, response and session_log live in plans/hq/lane_wakeup/<lane>/, legacy plans/hq/lane_tldr/<lane>/ accepted for reports already there (resp_bind_check derives the expected folder from the report path).
- v15 (EXP2, Hadi 2026-12-17 01:33 experience census): lesson_exit_check also binds the experience line — exactly one on an accept with a picked job, type = picked type, upgrade cites a commit, minor/later-feature parked verbatim with score in `_later/<TYPE>.md` (feature tagged), minor never ≥9, lesson skill/owner-request ⇒ upgrade, lesson _later ⇒ minor|later-feature, and experience none refused when findings routed carry [L:fm|body|check] or `_later/<TYPE>.md`. Planted fails: missing line, wrong type, upgrade without commit, minor not in file, minor ≥9, feature untagged, wrong file, skill lesson with none, none with type-layer finding (selftest 41/41). Responses with re: stem before EXPERIENCE_FROM keep the v14 shape. Estimate unchanged 10 min (one line, same exit step).

## 5. Report + git stamp
Subject: `<instance_id> lane response <lane> <stamp> <decision>/<exit>`
Trailers: `Job-Type: OPS-LANE-RESPOND@v15` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: the resp file itself, posted in the side chat with its voice note

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Cannot verify (git unreachable) → response says which check could not run; never silent.
- A second kill of the same instance escalates to the lead instead of another reactivate.
