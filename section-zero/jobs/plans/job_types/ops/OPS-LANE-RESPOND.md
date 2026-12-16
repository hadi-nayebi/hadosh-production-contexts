---
type_id: OPS-LANE-RESPOND
title: "Side-chat agent reviews every job its TLDR job did, acts, and communicates"
group: ops
subgroup: wake
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
ready_when: "an OPS-LANE-TLDR report was delivered into this side chat (the delivery wakes the agent); its TLDR file exists in plans/hq/lane_tldr/<lane>/"
pick_when: "every TLDR, no exceptions: TLDR and response are always paired"
do_not_pick_when: "never skipped; if the TLDR is unreadable the response says so and that is the finding"
filter_tags: [ops, lane, respond, tldr]
side_chats: [builder, reviewer, condenser]
inputs: ["the delivered TLDR text and its file (OPS-LANE-TLDR)", "fresh muse/sz-jobs head", "the picked instance folder and its type file"]
output: "one response file plans/hq/lane_tldr/<lane>/<stamp>-resp.md: verification of the TLDR against git, each action done (with commit) or routed (with destination), each finding routed to the owning type or a plan job; the same text posted in the side chat with a voice note"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "the lead's sprint reads the TLDR + response pair against git; pass only if every action in the TLDR has a matching done/routed line and every cited commit exists at remote head"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
ab_role: none
ab_existing: record
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, tldr_file, response_file, lane]
compartment: none
info_flow: "review"
deliverables: [{"kind": "response", "path": "<response_file>", "check": "python3 -c 'import re,sys,os; r=open(\"<response_file>\").read(); t=open(\"<tldr_file>\").read(); L=r.splitlines(); one=lambda k: [x[len(k)+2:] for x in L if x.startswith(k+\": \")]; req=[\"re\",\"picked\",\"tldr_commit\",\"verified\",\"review\",\"decision\",\"flow\",\"findings routed\"]; v={k:one(k) for k in req}; ok=bool(L) and re.fullmatch(r\"\\[LANE RESPONSE\\] <lane> [0-9]{4}\",L[0]) and all(len(v[k])==1 and len(v[k][0].strip())>=3 for k in req); stem=os.path.basename(\"<tldr_file>\")[:-3]; tp=re.findall(r\"^picked: (.+)$\",t,re.M); tc=re.findall(r\"^commit: (.+)$\",t,re.M); ok=ok and len(tp)==1 and len(tc)==1 and v[\"re\"][0]==stem and v[\"picked\"][0]==tp[0].strip() and v[\"tldr_commit\"][0]==tc[0].strip(); d=v[\"decision\"][0] if v[\"decision\"] else \"\"; ok=ok and bool(re.fullmatch(r\"accept|blocked \\u2014 .{10,}|rerun \\u2014 .{10,}\",d)); ok=ok and bool(re.fullmatch(r\"none|redo \\S+-R|reactivated \\S+|escalated .{3,}\",v[\"flow\"][0] if v[\"flow\"] else \"\")) and ((d==\"accept\")==(v[\"flow\"][0]==\"none\")); acts=re.findall(r\"^([0-9]+)\\. \",t.split(\"\\nactions:\\n\",1)[1],re.M) if \"\\nactions:\\n\" in t else []; none=\"actions: none\" in t.splitlines(); al=[x for x in L if re.match(r\"a[0-9]+: \",x)]; ok=ok and (none and not al or not none and len(al)==len(acts)>0 and all(re.fullmatch(r\"a%d: (done (queued|TLDR-[0-9]{4}|[0-9a-f]{12,40})|routed .{3,})\"%(i+1),al[i]) for i in range(len(al)))); sys.exit(0 if ok else 1)' && python3 plans/core/jobs/ops_checks.py lane-pair \"<tldr_file>\" --resp \"<response_file>\""}]
git_schema: {}
written_by: Ravi
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
done_at: ""
own_minutes: ""
attempts: 0
writer: Ravi
reviewer_writer: Noema
---
# OPS-LANE-RESPOND — Side-chat agent reviews, decides, communicates
Layer: SIDE-CHAT AGENT (Hadi 23:06). Every done job automatically pairs with this review. The agent is a different session from the worker that ran the job, so it is the job's first, same-team review; the other lead's cross-review stays the star gate. The agent owns: verifying the TLDR against git, reviewing the output against its input and type, the decision on the run (accept / BLOCKED needs fix / rerun with a named change), every team communication about the run (team_ravi end-of-run post, HQ pointer, lane log), and routing findings to owners. It never mints jobs, writes lead inbox notes, records stars or talks to Hadi directly: those are the lead's. Map: job_types/lanes/RESPONSIBILITIES.md.
Why (Hadi 2026-12-15 22:55): the side-chat agent has a responsibility when its TLDR job drops a report: it wakes, does the actions the TLDR lists, investigates, and responds. A TLDR with no response is a fault.
## 1. Start
The TLDR delivery wakes the agent. Stamp start. Read the TLDR text and its file; fetch fresh `muse/sz-jobs`.
## 2. Context
The picked instance folder, its type file at type_version, its deliverables and seals, the previous response in this lane.
## 3. Steps
1. Materialize the pair from git first (v9, r5-2): fetch fresh head and write the TLDR file, resp file (when scoring an existing pair) and BOTH session logs from the remote tree into the local tree before running any check — lane-pair reads local files only, and a lagging local tree refuses a bound-correct pair (Execute 0231), so a missing local log is a sync gap to close, never a finding against the pair. Then verify the TLDR against git: the instance's lifecycle and claimed_by, every cited commit at remote head (queued ≠ landed), rerun its deliverable checks. A claim that does not hold is the first finding. (~1 min)
2. Review the job's output (not just the TLDR): read it against its input at the pinned sha and against the type's steps; every place the output does not follow the type, or the session log shows a SKIP/shortcut/hand-patch, is a finding. Decide: `decision: accept` | `decision: blocked — <fix needed, owner>` | `decision: rerun — <what changes>`. (~2 min)
3. Do every numbered action the TLDR lists, in order; each ends `done <commit>` or `routed <destination>` (owning type's `_later/` or problem line, plan job, lead inbox via the lead). Never hand-patch the instance or the type: defects go to their owner. (~2 min)
3b. Manage the flow (Hadi 23:26): if decision is blocked/rerun because the output failed review, run `python3 plans/core/jobs/jobs.py review <instance_id> --by <lane>-agent --verdict no --evidence "<evidence>"` so the engine mints `<instance_id>-R` back into the pending list (never hand-copy). If lane_wake reported KILLED, or the worker died or left an instance CLAIMED/RUNNING past its kill time, diagnose the step from its session log and run `python3 plans/core/jobs/jobs.py reactivate <id> --change "<what changed>"`; never reactivate unchanged; a second kill escalates to the lead. (~2 min)
4. Communicate: post the run to the team channel (`python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run ...`) and the HQ pointer to the lead (`python3 plans/context/hq_append.py append <msg.json>` into hq/HQ.json: lane, tldr stem, decision, -R or reactivation ids); this is the side chat's job, never the worker's. (~1 min)
5. Write the response file and post the same text in the side chat: first line `[LANE RESPONSE] <lane> <HHMM>`, `re: <tldr file stem>`, `picked: <the TLDR picked line, copied exactly>`, `tldr_commit: <the TLDR commit line, copied exactly>`, `verified: <what held / what did not, naming the commit read back at remote head>`, `review: <findings on the output>`, `decision: accept` or `decision: blocked — <fix needed, owner>` or `decision: rerun — <what changes>`, `flow: none` (accept only) or `flow: redo <instance_id>-R` / `flow: reactivated <instance_id>` / `flow: escalated <where>`, exactly one line per TLDR action in order `a<k>: done <commit sha, queued id or TLDR-HHMM>` or `a<k>: routed <where>` (no a-lines when the TLDR says `actions: none`), `findings routed: <each with destination, or none>`, `agent_session: <this agent session's id, different from the TLDR worker_session>`, `session_log: plans/hq/lane_tldr/<lane>/<stamp>.session.log` (the worker log, exact path), plus a voice note. Keep your own session log beside the response as `<stamp>-resp.session.log`, first line `session_id: <agent_session>`. Commit response and log with jobcommit (v8, D16): both commit paths refuse a new resp missing exactly one each of picked:/tldr_commit:/agent_session:/session_log: (batch_gate queueR160; jobcommit mirror r-957) — a resp that cannot pass lane-pair never lands. (~1 min)
## 4. Done-check (deterministic)
Deliverable check exits 0 (v5, r1 converse+duplicate binding): first line `[LANE RESPONSE] <lane> HHMM`; each of re/picked/tldr_commit/verified/review/decision/flow/findings routed exactly once and non-empty; re equals the TLDR file stem and picked/tldr_commit equal the TLDR's own lines exactly (a response to a different run, or citing a commit the TLDR never claimed, refuses); decision is accept, or blocked/rerun with a reason, and accept requires flow none and blocked/rerun requires a non-none flow line naming the redo/reactivation/escalation the engine made (converse bound, r1-1); the TLDR must carry exactly one picked and one commit line (a second copy refuses, r1-2); exactly one a<k> line per numbered TLDR action, in order, done carrying a sha/queued/TLDR id and routed carrying a destination (extra, missing, reordered or bare done lines refuse; `actions: none` takes no a-lines). Estimate v4: 7 min = step sum 1+2+2+1+1, bucket 10, kill 20 (v3 said 4 against a 7-min step sum, the standing W-EST). v6 (D16, queueR150), v7 (queueR153, r3 owner resp): step 3b engine commands in the flag form jobs.py actually takes (--by/--verdict/--evidence, --change; positional forms exited 2 at the failure moment), and lane-pair binds session_id as the first log line only. v6: the check also runs `ops_checks.py lane-pair` — exactly one worker_session in the TLDR and one agent_session in the response, the two different (worker crossing into the agent layer refuses), session_log naming the worker log by its exact derived path, and both `<stamp>.session.log` and `<stamp>-resp.session.log` present non-empty whose FIRST line is exactly `session_id: <that side's id>` and which carries no second session_id line (a copied or buried id refuses; v7 r3-2). Self-reported ids raise the bar; they are not proof of authorship. v9 (r5 owner resp): section 5 trailer @v9 (was stale two versions behind, r5-1); step 1 materializes TLDR/resp/both session logs from the remote tree before checking (r5-2).
## 5. Report + git stamp
Trailers Job-Type:OPS-LANE-RESPOND@v9 Lifecycle:SUBMITTED Own-Minutes Schema-Version:1.
## 6. Failure
Cannot verify (git unreachable) → response says which check could not run; never silent. Kill at 20 min.
