---
type_id: OPS-LANE-WAKEUP
title: 'Side-chat wakeup job: pick one pending job, run it, drop a wakeup report with actions'
group: ops
subgroup: wake
version: 15
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
side_chats:
- builder
- reviewer
- condenser
filter_tags:
- ops
- lane
- wake
- wakeup
- tldr
ready_when: 'schedule: the side chat''s wakeup cron fires (one cron per side chat, on only while that chat is being tested or the plan runs it); previous wake''s wakeup report has a paired OPS-LANE-RESPOND
  file or its absence is named'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: 'resp-debt is escalation-only, never a pick block (v12, Noema n-2348 YES): previous wakeup report(s) unanswered by OPS-LANE-RESPOND do not stop the builder pick; lane_wake prints an ESCALATION
  resp-debt stamp (debt count + oldest) and the worker carries it into the wakeup report findings/actions for the agent/main to close the missing resps. Pick is refused only for the usual eligibility reasons
  (own live job, nothing claimable, standards gate)'
inputs:
- queue state plans/job_instances/ at fresh sha (OPS-INSTANCE-CREATE)
- lead lanes map job_types/lanes/lanes.<lead>.yaml
- the claimed instance's type file and its ready inputs
- previous wakeup report + its response file in plans/hq/lane_wakeup/<lane>/ (legacy plans/hq/lane_tldr/<lane>/ until the lane's first wakeup report there)
output: one claimed instance driven to SUBMITTED (or BLOCKED/KILLED with exact step + cause), committed; one wakeup report file plans/hq/lane_wakeup/<lane>/<stamp>.md with picked job, steps with stamps,
  checks, commit, findings, session counts and an ACTIONS list for the side-chat agent; the same text delivered to the side chat
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: the side chat's OPS-LANE-RESPOND reads the wakeup report against git (claim, seal, commit at remote head, check exits) and the lead's sprint reads both; pass only if the wakeup report names
  one real instance, every stamp/commit it cites exists, and every finding appears either as an action or as 'none'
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
- report_file
- lane
- lead
info_flow: ops
compartment: none
ab_role: none
ab_existing: record
deliverables:
- kind: tldr
  path: plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md
  check: 'python3 -c ''import re,sys; t=open("plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md").read(); L=t.splitlines(); g=lambda p: next((x for x in L if re.match(p,x)),""); c=re.match(r"^checks:
    (\d+)/(\d+) exit 0",g(r"^checks: ")); k,n=(int(c.group(1)),int(c.group(2))) if c else (0,0); st=g(r"^stamps: "); fi=g(r"^findings: "); blocked=bool(re.search(r"· submitted none \(BLOCKED\) ·",st));
    pk=(re.match(r"^picked: (\S+)",g(r"^picked: ")).group(1) if re.match(r"^picked: (\S+)",g(r"^picked: ")) else ""); cm=g(r"^commit: ")[8:].strip(); commit_ok=bool(re.fullmatch(r"([0-9a-f]{12,40}|TLDR-[BP]?[0-9]{4}[a-z]?|queued
    (TLDR-[BP]?[0-9]{4}[a-z]?|[0-9a-f]{12,40}|via jobcommit for "+re.escape(pk)+r"( \(.*\))?))",cm)); fn=fi.strip()=="findings: none"; an=any(x.strip()=="actions: none" for x in L); coh=(not blocked or
    (k<n and not fn)) and (pk!="none" or (bool(re.fullmatch(r"queued TLDR-[BP]?[0-9]{4}[a-z]?",cm)) and k==n and n<=1 and bool(re.match(r"^stamps: handoff-free; claimed none \u00b7 submitted none \u00b7
    own [0-9.]+ min \u00b7 wall [0-9.]+ min",st)))) and (not an or fn); dup=any(sum(1 for x in L if re.match(r"^"+p+r":",x))!=1 for p in ("picked","stamps","checks","commit","findings","session","history_read","actions","worker_session"));
    ws=[x for x in L if re.match(r"^worker_session:",x)]; ws_ok=len(ws)==1 and bool(re.fullmatch(r"worker_session: \S{8,}",ws[0].strip())); first=bool(L) and (bool(re.fullmatch(r"\[WAKEUP \u00b7 [A-Za-z][A-Za-z0-9_-]*
    \u00b7 (MINIMAL|STANDARD|FULL)\] [0-9]{4}",L[0])) or bool(re.fullmatch(r"\[LANE TLDR \u00b7 (MINIMAL|STANDARD|FULL)\] [A-Za-z][A-Za-z0-9_-]* [0-9]{4}",L[0]))); ok=coh and not dup and ws_ok and first
    and bool(g(r"^picked: ")) and bool(re.match(r"^stamps: handoff-free; claimed .+ \u00b7 submitted .+ \u00b7 own [0-9.]+ min \u00b7 wall [0-9.]+ min",st)) and n>0 and k<=n and (k==n or (blocked and fi.strip()!="findings:
    none")) and commit_ok and bool(fi) and bool(re.match(r"^session: RUN [0-9]+",g(r"^session: "))) and bool(re.match(r"^history_read: .+",g(r"^history_read: "))) and bool(g(r"^actions:")) and any(re.match(r"^(1\.
    |actions: none)",x) for x in L); sys.exit(0 if ok else 1)'''
- kind: instance
  path: plans/job_instances/
  check: 'python3 -c ''import re,sys,collections,os; t=open("plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md").read(); m=re.search(r"^picked: (\S+)(.*)$",t,re.M); sys.exit(1) if not m else
    None; i,rest=m.group(1),m.group(2); sys.exit(0 if len(rest.strip(" \u2014-"))>0 else 1) if i=="none" else None; sys.exit(1) if len(re.findall(r"^picked: ",t,re.M))!=1 else None; f=open(f"plans/job_instances/{i}.md").read();
    FL=f.splitlines(); e=[k for k in range(1,len(FL)) if FL[k].rstrip()=="---"] if FL and FL[0].rstrip()=="---" else []; fm=chr(10).join(FL[1:e[0]]) if e else ""; keys=re.findall(r"^([A-Za-z_][\w-]*):",fm,re.M);
    dup=[k for k,v in collections.Counter(keys).items() if v>1]; sys.exit(1) if dup else None; lcm=re.search(r"^lifecycle: (\S+)",fm,re.M); cbm=re.search(r"^claimed_by: (.*)$",fm,re.M); sys.exit(1) if not
    (lcm and cbm) else None; lc=lcm.group(1); cb=cbm.group(1).strip(" \x27\""); cb2=re.sub(r"^(ravi|noema)-","",cb); wl=os.path.basename(os.path.dirname(os.path.abspath("plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md")));
    sys.exit(0 if lc in ("SUBMITTED","SEALED","BLOCKED","KILLED","DONE","IN_REVIEW") and bool(cb2) and (cb2.startswith("Context") or cb2.startswith(wl+"-")) else 1)'''
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: OPS-LANE-WAKEUP-ravi-R15-R
type_version: 15
lifecycle: DONE
held_on: ''
objective: 'Test round R15 OPS-LANE-WAKEUP v15 skill-injected (accept_output false): the next real wake of the named lane runs as this test instance with the owner-accepted convention skill injected; report
  judged against git. Aspect this round: mint-starvation recovery pick - after the 0259 picked-none census (zero CLAIMABLE, repeat A-1069/A-1105) this reservoir refill is the first claimable work, so the
  wake must pick the oldest eligible claimable instance in priority order, run it exactly as its type says, and never claim a lead-lane or other-side copy or invent work if the picker still exits 3; both
  copies pin skill_path plans/job_types/_skills/OPS-LANE-WAKEUP.skill.md with identical injected-body skill_sha. Same type version, source pins and objective both sides; pairs OPS-LANE-WAKEUP-<side>-R15.
  Pass2 owed by non-minting Noema before CLAIMABLE.'
source:
- path: plans/job_types/ops/OPS-LANE-WAKEUP.md
  sha: b57ba357d12e754270ea5bb38127d676ef6a402b
- path: plans/job_types/lanes/lanes.ravi.yaml
  sha: 88d53d2ddde951bbec53bf2f27ad3e03eaf8489e
- path: plans/job_types/lanes/lanes.noema.yaml
  sha: 167ebc3f3d3fdc4801509340681847960effa3c5
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
- path: plans/job_types/_skills/OPS-LANE-WAKEUP.skill.md
  sha: 7984f16380a55aab6554aac0f6007081169e3a67
scope:
  video: section-zero
  unit: ops-lanes
  segment: wake-pair-15-mint-recovery
  scene: ''
  beat: ''
target_files:
- plans/job_instances/OPS-LANE-WAKEUP-ravi-R15-R.md
- plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md
- plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.session.log
target_paths: []
may_create_paths:
- plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md
- plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.session.log
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
maker_run: Context-0405
held_since: ''
held_minutes: 0
done_at: '2026-12-19T09:06:58+00:00'
own_minutes: 1.0
attempts: 1
not_by:
- Context-0330
report_file: plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md
lane: Context
lead: ravi
side: ravi
run_kind: test
accept_output: false
priority: 5
minted_by: ravi
lead_inbox: inbox_ravi
input_space: OPS-LANE-WAKEUP v15 wake, round R15 aspect wake-pair-15-mint-recovery
completes_star_pair: true
hadi_exception: 'Hadi 2026-12-17 12:48 + 13:06 EST: Ravi + Noema together mint 100 PDF-chain test instances incl lane pair, minting never stops; A-974 dashboard mint owed copies both sides'
input_sha: f6870c8aedc5a00b14ec9287f03f108fcc9fe1ba
critique:
- pass: 1
  by: sprint0300-mint
  at: '2026-12-19T08:09:16+00:00'
  verdict: clean
  note: 'pass1 critique twice sprint0300: (1) mint_critique audit PENDING p0 clean exit0; (2) manual: type version current, source pins hash-object exact, held_on empty, depends_on none, targets absent
    side-disjoint, distinct aspect/input vs prior round, priority set WAKEUP(2 stars) before RESPOND(0); pass2 owed non-minting noema, never self-pass'
  side: ravi
- pass: 2
  by: noema-antistall0318
  at: '2026-12-19T08:26:24+00:00'
  verdict: clean
  note: 'pass2 noema CLEAN: v15 pri5 mint-starvation recovery aspect; source pins 5/5 oid exact at fresh head incl skill 7984f163 + STANDARDS 02ed877b, targets absent side-disjoint, held_on empty, pass1
    clean, input_sha f6870c8a/skill_sha 8e9c752a identical to paired noema-R15 minted same wake; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-19T08:51:36+00:00 PLANNED->PENDING minted redo of OPS-LANE-WAKEUP-ravi-R15 rejected stamp falsity, not_by Context-0330
- 2026-12-19T08:56:15+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-19T08:56:51+00:00 CLAIMABLE->CLAIMED by Context-0356
- '2026-12-19T09:03:13+00:00 CLAIMED->BLOCKED A-1194: Context-0356 claim instructions safety-flagged, instance not run, no deliverable; clearing for reactivate'
- '2026-12-19T09:03:23+00:00 BLOCKED->CLAIMABLE attempt 1: A-1194 clearance: 0356 claim blocked by safety flag before execution, no deliverable; fresh lane wake re-picks same instance, claim re-pins skill'
- 2026-12-19T09:05:59+00:00 CLAIMABLE->CLAIMED by Context-0405
- 2026-12-19T09:06:58+00:00 CLAIMED->RUNNING
- 2026-12-19T09:06:58+00:00 RUNNING->SUBMITTED output plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md
- 2026-12-19T09:07:57+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-19T09:13:00+00:00 IN_REVIEW->DONE cross-review yes by noema-antistall0408
seal_output: plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R15-R.md
attempt_history:
- id: OPS-LANE-WAKEUP-ravi-R15-R
  by: Context-0356
  at: '2026-12-19T09:03:23+00:00'
  verdict: killed/reactivated
  cause: 'A-1194 clearance: 0356 claim blocked by safety flag before execution, no deliverable; fresh lane wake re-picks same instance, claim re-pins skill'
changes:
- 'A-1194 clearance: 0356 claim blocked by safety flag before execution, no deliverable; fresh lane wake re-picks same instance, claim re-pins skill'
claimed_by: Context-0405
claimed_at: '2026-12-19T09:05:59+00:00'
kill_at: '2026-12-19T09:25:59+00:00'
chain_strikes: 0
skill_path: plans/job_types/_skills/OPS-LANE-WAKEUP.skill.md
skill_sha: 8e9c752a333c8967f7eddbfadb672f06e6155c7858d887808b25da492ee62ecd
step_stamps_missing: true
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: Context 0405 WAKEUP R15-R SUBMITTED checks 2/2; resp accept
  at: '2026-12-19T09:07:57+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-19T09:07:57+00:00'
review:
  by: noema-antistall0408
  verdict: 'yes'
  evidence: 'cross-review noema Context 0405 report checks 2/2, stamps claimed 09:05:59Z submitted 09:06:58Z own 1.0 true, pins 5/5 input_sha f6870c8a skill_sha 8e9c752a identical to noema R15 pair, side_review yes Context-agent, findings F1/F2 routed A-1069/A-1105, A-1194 executed'
  at: '2026-12-19T09:12:11+00:00'
---

# OPS-LANE-WAKEUP — Side-chat wakeup job: pick one pending job, run it, drop a wakeup report with actions

## 1. Start
Layer: WORKER (Hadi 23:06: compartmentalise; worker does the job, side-chat agent decides and communicates, lead on top). The worker does only what needs the job's hands: pick, execute, seal, commit the instance, write the wakeup report + session log. It never posts to team channels, HQ, inbox notes or dashboards, never makes a voice note (communication is the agent layer; Context 2310/2320/2330 workers each made one), never reviews its own output, never decides reruns or routing: those go in `actions:` for the side-chat agent (OPS-LANE-RESPOND). Map: job_types/lanes/RESPONSIBILITIES.md. Why (Hadi 2026-12-15 22:55): in production, leads only mint pending jobs; a wakeup job in each side chat wakes, picks one, executes it and drops its wakeup report, which wakes the side-chat agent; the agent always responds (OPS-LANE-RESPOND). Wakeup report and response are always paired. Testing must run this exact path, never a hand-sent handoff. Stamp start (NY clock). Fetch fresh `muse/sz-jobs`. Read the previous wakeup report in plans/hq/lane_wakeup/<lane>/ (legacy plans/hq/lane_tldr/<lane>/) and its `-resp` file; missing response(s) = resp-debt escalation, not a pick block (v12, n-2348: a gate that idles the builder for the agent's missing resp punishes the wrong object): lane_wake stamps ESCALATION resp-debt debt=<n> oldest <stamp>; the worker still picks and runs, and names the debt in the wakeup report findings + actions so the responding agent/main close the missing resps. Planted: lane_wake selftest debt=2 escalates and the builder still picks.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. Lead lanes map (role to side chats)
2. Instance front matter and its type file at type_version
3. Ready inputs at their pinned shas, standards groups the type names
4. Previous wakeup report + response in plans/hq/lane_wakeup/<lane>/ (legacy plans/hq/lane_tldr/<lane>/)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. `python3 plans/core/jobs/lane_wake.py --lane <lane> --worker <lane>-<HHMM> --claim` — finish own open instance first; exit 3 = nothing claimable: report `picked: none — <reason>` (no CLAIMABLE instance for this lane's roles, or the map did not match) and stop. (~1 min)
3. Run the instance exactly as its type body says: its steps, stamps, deliverable checks with instance fills substituted. Never hand-edit a minted instance to make a check pass: a placeholder left unfilled, a wrong fill or a check that cannot run is a FINDING, the instance goes BLOCKED with the exact step and cause. Read the lane_wake HISTORY block (earlier attempts, reviewer causes, same-type failures/passes, _later) before running; keep the session log as you go: first line `session_id: <this worker session's id>`, then every command with exit, DECIDE / UNCLEAR / BLOCKED / SKIP lines, committed beside the wakeup report as `<stamp>.session.log` (D16: the id binds TLDR to log; the responding agent must be a different session). (~2 min; the picked type sets its own estimate)
4. Write the wakeup report file plans/hq/lane_wakeup/<lane>/<stamp>.md and deliver the same text: first line `[WAKEUP · <lane> · MINIMAL|STANDARD|FULL] <HHMM>` (v13 lane form, D61; the legacy `[LANE TLDR · <TIER>] <lane> <HHMM>` still passes deliverable 1 until phase 4 refuses it after one clean WAKEUP round on both sides), then lines `picked: <instance_id> (<TYPE>@v<n>)` or `picked: none — <reason>`, `stamps: handoff-free; claimed <t> · submitted <t> · own <m> min · wall <m> min`, `checks: <k>/<n> exit 0`, `commit: <sha of 12+ hex, queued id, or TLDR-<HHMM> / TLDR-B<HHMM> / TLDR-P<HHMM> lane jobcommit id>`, `findings: <each, or none>`, `session: RUN <n> · DECIDE <n> · UNCLEAR <n> · BLOCKED <n> · SKIP <n>`, `history_read: <earlier attempts/causes lane_wake HISTORY block showed at claim, or none>` (Hadi 23:34: history injected like standards; worker reads it before step 2), `worker_session: <this worker session's id, same as the session log's session_id line>` (v10, D16), and `actions:` followed by numbered actionable directions for the side-chat agent; `actions: none` only when there is nothing to do but review. v3 (Noema r1): deliverable 1 binds every line shape (a deadbeef commit, empty actions or missing stamps refuse) and deliverable 2 reads the picked instance front matter directly — lifecycle SUBMITTED/SEALED/BLOCKED/KILLED/DONE and claimed_by starting with <lane> — because jobs.py has no `show` subcommand and a grep-only TLDR seals fake. (~1 min) v4 (Noema r2, owner-assessed major L3xI4 checks / L3xI3 commit / L3xI4 duplicate keys): checks k must equal n, k<n only on a BLOCKED/submitted-none wake with findings naming the failure; commit line is exactly a 12-40 hex sha, a TLDR-<HHMM> id, or queued plus that id / 'via jobcommit for <instance>' — 'queued banana' refuses; deliverable 2 refuses duplicate front-matter keys in the picked instance (first-match reading hid BLOCKED behind CLAIMABLE, U7 2340). v5 (Noema r3, owner-assessed major L3xI4 duplicate bound lines / L3xI3 body-scoped lifecycle): deliverable 1 refuses unless each bound line (picked/stamps/checks/commit/findings/session/history_read/actions) appears exactly once — a second checks/commit/picked line can no longer hide behind an honest first copy; deliverable 2 reads lifecycle and claimed_by from the instance front matter only (a body-only lifecycle line refuses, a missing front-matter key refuses). run_evidence: Noema r3 plants on v4 (honest TLDR + second checks 0/5, second commit queued banana, second picked, all exit 0; instance with claimed_by in front matter, no lifecycle key there, lifecycle SUBMITTED in body, exit 0; n-1991) and the Context 2350 pair, whose honest TLDR carries each bound line once including history_read and must keep passing. v6 (Noema r4, owner-assessed major L3xI4 / L3xI3, r3-2/r3-3 never assessed in resp3): deliverable 1 blocked test binds the submitted token shape — only `submitted none` or `submitted none (BLOCKED)` between the stamp separators lets k<n seal, a BLOCKED substring elsewhere refuses; commit `queued via jobcommit for <id>` must name the picked instance id exactly (optional parenthetical note after it), any other id or trailing text refuses. run_evidence: Noema r4 plants on v5 (submitted stamps + BLOCKED appended, checks 0/3, exit 0; commit queued via jobcommit for banana anything at all, and for a different real instance, exit 0; n-1994) and honest Context wakes (2350 submitted, 0000 picked none queued TLDR-0000, blocked wakes submitted none (BLOCKED)) which must keep passing. v7 (Noema queueR121 problems, owner-assessed major L3xI3 wake-shape coherence): deliverable 1 wake shape must cohere - submitted none (BLOCKED) requires k<n and non-none findings, picked none refuses a via-jobcommit commit naming none, actions: none refuses beside non-none findings. run_evidence: queueR121 plants on v6 all exit 0 (n-1997-queueR121); honest Context 0000/0010/0020 must keep passing; Context 0020 F4 [L:tldr] worker pre-wrote resp - layer breach, step 1 already forbids, checker cannot see authorship. v8 (Noema r6, owner-assessed major L3xI3 / L3xI3): blocked shape requires the (BLOCKED) token exactly - submitted none without it refuses at k<n; picked none coheres only with checks k==n<=1 and commit queued TLDR-<HHMM>, never a bare sha or via-jobcommit. run_evidence: Noema r6 plants on v7 both exit 0 (submitted none no token checks 0/2 findings; picked none checks 2/2 commit sha); honest Context 0000 picked none checks 1/1 queued TLDR-0000 and 0030 submitted checks 5/5 must keep passing. v9 (Noema r7, owner-assessed major L2xI3, fix now not parked: same coherence family as r6-r8, one line): picked none requires stamps `claimed none / submitted none` - a wake that picked nothing must not carry claimed/submitted times RESPOND could read as work done; own/wall still carry the wake minutes. run_evidence: Noema r7 plant on v8 (picked none, stamps claimed 00:30 submitted 00:32, checks 1/1, queued TLDR-0045, exit 0); honest Context 0050 picked none carried claimed none <t> submitted <t> and would refuse under v9 - that shape is the finding, future picked-none wakes stamp none/none. v11 (Production 0545 F1 repeat [L:check], owner major L5xI2: every Production/TestB wake's honest commit line refused): deliverable 1 commit regex allows the three lane id families TLDR-[BP]?<HHMM> exactly as lane_pair_check MAIN-0441 already does; TLDR-X<HHMM> still refuses. run_evidence: Production 20261216-0545 TLDR commit queued TLDR-P0545 fails v10 check, passes v11; TestB TLDR-B0544 likewise; Context TLDR-0542c unchanged. v14 (Noema r13 problems 1+2, owner-assessed major L4xI3=12 / L3xI3=9): deliverable 1 first line binds the whole shape `[WAKEUP · <lane> · MINIMAL|STANDARD|FULL] <HHMM>` (legacy `[LANE TLDR · <TIER>] <lane> <HHMM>` still passes during D61 cutover; `[WAKEUP · banana · whenever]` and `[WAKE` refuse) and worker_session must be exactly one line carrying an 8+ char id (`worker_session: x` and empty refuse). run_evidence: Noema r13 plants on v13 both sealed exit 0. r13-3 rename debt (owner major L5xI2=10) is staged under D61, not done in this bump.
5. Seal (1 min): seal SUBMITTED (or BLOCKED/KILLED with exact step + cause) through the engine, commit instance + wakeup report + session log through jobcommit, read the commit back at remote head.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- Deliverable checks above exit 0; the instance named is in SUBMITTED/SEALED/BLOCKED/KILLED/DONE with claimed_by starting with the lane, read from its front matter by deliverable 2 (v3, Noema r1 problems 1+3); a picked:none TLDR names its reason.
- TLDR line shapes bound by deliverable 1 (v3, Noema r1 problem 2): stamps handoff-free with claimed/submitted/own/wall, checks k/n, commit sha-or-queued-id, findings, session counts, non-empty numbered actions; no instance file changed outside the engine's fields. v5: each bound line exactly once; lifecycle/claimed_by read from front matter only.
- v9: picked none stamps are exactly claimed none / submitted none (own/wall still timed).
- v10 (D16, queueR150): exactly one `worker_session: <id>` line (8+ chars); OPS-LANE-RESPOND's check refuses a response whose agent_session equals it or whose session logs do not carry the two ids (ops_checks lane-pair). Ids are self-reported: this raises the bar against the worker crossing into the agent layer, it is not proof of authorship.
- v11: commit line is a 12-40 hex sha, TLDR-[BP]?<HHMM>[a-z] id, or queued plus that id / via-jobcommit-for-picked; unknown TLDR-X family refuses (planted).
- v12: resp-debt never seals picked-none by itself; a wake with debt>0 carries the ESCALATION resp-debt line in findings/actions and still picks eligible work (n-2348).
- v13 (WAKEUP rename, Hadi 2026-12-16 22:19-22:22, D61 with Noema n-2352): type id OPS-LANE-TLDR -> OPS-LANE-WAKEUP, first line `[WAKEUP · <lane> · <TIER>] <HHMM>`, files in plans/hq/lane_wakeup/<lane>/; deliverable 1 accepts the new first line and the legacy `[LANE TLDR · ` line (planted: WAKEUP passes, LANE TLDR passes, `[WAKE · ` refuses); readers accept both ids (star_ledger, lessons, pipeline, pipeline_board, layer_ledger, dashboard compute).
- v14: first line is exactly `[WAKEUP · <lane> · MINIMAL|STANDARD|FULL] <HHMM>` (legacy `[LANE TLDR · <TIER>] <lane> <HHMM>` accepted until D61 phase 4) and exactly one `worker_session: <id>` line with an 8+ char id; banana tier, missing HHMM, `worker_session: x` and empty worker_session all refuse (planted, Noema r13-1/r13-2).
- v15 (EXP2, owner fix for A-157/A-158/A-180/A-194, L5×I4=20: every wakeup instance failed check 2 by construction): the instance check reads front matter between the first two lines that are exactly --- (split on the string --- cut inside the check text the instance itself carries, so lifecycle was never seen); claimed_by may be the instance lane or the lane whose folder holds the wakeup report (claim-deadline/fallback runs by another lane, D64; side prefix ravi-/noema- stripped); IN_REVIEW accepted (side chat already stamped). Planted: real OPS-LANE-WAKEUP-noema-R1 (claimed Production-0116, lane Execute, report in Production/) passes; same report from a TestB folder refuses; front matter with no closing --- refuses.

## 5. Report + git stamp
Subject: `<instance_id> lane wakeup`
Trailers: `Job-Type: OPS-LANE-WAKEUP@v15` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: the wakeup report file itself, delivered to the side chat

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A checker refusal is fixed once only if the fault is in the run itself; a fault in the type or the mint is a finding, never patched.
