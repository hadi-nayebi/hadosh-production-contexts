---
type_id: OPS-COMMS
title: "Answer the other lead inbox and keep the channel proven"
group: ops
subgroup: comms
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "comms", "inbox"]
ready_when: "the other lead inbox (path pinned at mint, holding only same-prefix notes) holds notes newer than the pinned last-answered id (which exists in other_inbox or is the pinned genesis id bound below the oldest note in other_inbox, same prefix), or the channel proof is computed due from the pinned proof_cadence (mint form 30m|1h|hourly|daily, at most daily), last_proof (timestamp, or plans file/inbox note whose mtime is the proof time, never a note being answered, the answer or the submit note in id, path or hardlink form, never a zero-byte or zero-width-only file, never in the future) and pinned now (fresh at check time, never older than the cadence, never in the future); proof_due pinned yes or no at mint and equal to the computed due-ness, never empty"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "nothing unanswered and channel proof not due (a silent pass is not a job); an id needs a Hadi ruling (hold ONLY that id on its own held_on line naming the exact question, answer every other id with a resolving citation, never invent his answer)"
inputs: ["other lead inbox @path + sha, last-answered id pinned at mint", "own inbox @path (distinct from other inbox; answers are written only there)", "own queue state @path", "channel-proof cadence and last proof ref pinned at mint"]
output: "one answer note <instance_id>-answer.md in own_inbox whose every non-empty line is an answer line, held_on line, channel-proof line or the watermark: every unanswered non-empty id answered on exactly one line starting with that id with distinct-word content citing a bare plans/ path token exactly as written (never a link, code-span, line-suffixed or double-slash form) to an existing non-empty, non-zero-width-only file outside both inboxes (never a directory, URL, the note being answered, the submit note, or a hardlink alias of any inbox file), with hyphen-safe id tokens and no embedded held_on/channel-proof/last_answered/result key or FAILED/negated result text on any answer or channel-proof line, held ids each only on their own held_on line with a distinct-word Hadi question and never also answered, exactly one channel-proof line citing a non-empty receiver-side file outside both inboxes when computed due, exactly one last_answered watermark that never advances past a held id, plus a distinct exact-key submit note <instance_id>-submit.md in own_inbox carrying only instance=/answer=/last_answered= in exact equals form (no colon or spaced separators)"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks comms binds repo_root to the ancestor containing own/other inbox under plans/hq, refuses a genesis id not bound below the oldest other_inbox note, hidden/leading-zero/banana-suffix/duplicate-numeric/other-prefix note files, non-note claim files and subdirectories in other_inbox, empty unanswered notes, directory/URL/inbox/submit-note/zero-byte citations, duplicate or capitalised-duplicate answer/proof lines, extra prose, invented id lines, proof-cadence outside the mint forms 30m|1h|hourly|daily (at most daily), a pinned now older than the cadence or in the future, last_proof naming an answered note, the answer or the submit note in id, path or hardlink form, a zero-byte/zero-width-only last_proof file or a future last_proof, hyphen-suffix answer/held_on ids, embedded held_on/channel-proof/last_answered/result keys or FAILED/negated result text on answer/channel-proof lines, zero-width-only unanswered notes, answer content, held_on questions or cited files, link/code-span/line-suffixed/double-slash citations and hardlink-alias citations to any inbox file, proof_due unequal to due-ness computed from cadence+last_proof+pinned now, a held id also answered, a watermark past a held id, and an answer filename not bound to the instance; it proves each unanswered id answered on exactly one distinct-word cited line or held only on its own held_on line, exactly one last_answered watermark stopping before the first held id, and the submit note (ops_checks note --in-dir --key-lines-only --note-name --exact-keys) carries only instance=/answer=/last_answered= exactly once each in exact equals form (colon/spaced/indented forms refuse) in own_inbox; the other lead confirms receipt next wake (receiver-side landing)"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[other_inbox @path+sha, last_answered_id, own queue state @path, channel-proof cadence + last proof + proof_due + now pinned at mint]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/<own_inbox>/<instance_id>-answer.md, plans/hq/<own_inbox>/<instance_id>-submit.md] (the submit note is the seal/BLOCKED note; no other note file is written)", "target_paths=[] and may_create_paths=[] (markdown only)", "resolve={own_inbox, other_inbox, last_answered_id, genesis_id=<pinned genesis id bound below the oldest note in other_inbox, same prefix, or empty-inbox seed>, new_last_answered_id=<newest answered id before the first held id, newest unanswered id when none held, or last_answered_id on a proof-only pass; never past a held id>, proof_due=yes|no (required, empty refuses, must equal due-ness computed from cadence+last_proof+now), proof_cadence=<mint form 30m|1h|hourly|daily only, at most daily>, last_proof=<timestamp, or existing plans file/inbox note id whose mtime is the proof time; never an unanswered id>, now=<fresh mint timestamp, never older than proof_cadence at check time>, repo_root=<ancestor containing plans/hq/<own_inbox> and plans/hq/<other_inbox>>} with own_inbox explicitly distinct from other_inbox"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/<own_inbox>/<instance_id>-answer.md", "check": "python3 plans/core/jobs/ops_checks.py comms plans/hq/<own_inbox>/<instance_id>-answer.md --instance <instance_id> --own-inbox plans/hq/<own_inbox> --other-inbox plans/hq/<other_inbox> --last-answered <last_answered_id> --genesis-id <genesis_id> --proof-due <proof_due> --proof-cadence <proof_cadence> --last-proof <last_proof> --now <now> --repo-root <repo_root>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --in-dir plans/hq/<own_inbox> --key-lines-only yes --note-name <instance_id>-submit.md --exact-keys instance,answer,last_answered --differs-from plans/hq/<own_inbox>/<instance_id>-answer.md --contains instance=<instance_id>,answer=plans/hq/<own_inbox>/<instance_id>-answer.md,last_answered=<new_last_answered_id>"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Ravi
reviewed_by: ""
# ----- instance fields (empty in the type) -----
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
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0
---

# OPS-COMMS — Answer the other lead inbox and keep the channel proven

## 1. Start
Communication never waits on Hadi and never waits for a reply: answer same wake, then do the next work chunk. The answer is written in own_inbox only; the other lead inbox is create-only for its owner and is never written here.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. unanswered notes in other_inbox newer than the pinned last-answered id
2. own queue state, last answers, and proof_due/proof_cadence/last_proof pinned at mint

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. List unanswered items by id from other_inbox past last_answered_id and open each note (empty refuses); hidden, malformed, duplicate-numeric, other-prefix note files, non-note claim files or subdirectories there refuse in the checker, never silently skipped (1 min).
3. Verify each claim from git before answering it; a claim with no file evidence is answered as unverified, never repeated as fact (2 min).
4. Write <instance_id>-answer.md in own_inbox with only answer/held_on/channel-proof/last_answered lines: every unanswered id on exactly one distinct-word line starting with that id and citing a bare plans/ path token exactly as written to a non-empty, non-zero-width-only file outside both inboxes (never a directory, URL, zero-byte file, link/code-span/line-suffixed/double-slash citation, the note being answered, the submit note or a hardlink alias of any inbox file), hyphen-safe ids, no embedded bound key or FAILED/negated text, exactly one channel-proof line citing a non-empty receiver-side file outside both inboxes when proof is computed due from cadence+last_proof+now, held ids only on their own `held_on: <id> <exact distinct-word Hadi question>` line and never also answered while every other id still gets its cited answer; run ops_checks comms with instance/proof-due/cadence/last-proof/now/repo-root; answer ends with exactly one `last_answered: <new_last_answered_id>` watermark stopping before the first held id; exact-key submit note <instance_id>-submit.md in own_inbox carrying only instance=, answer= and last_answered= exactly once each in exact equals form, no colon or spaced separators (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head; the submit note in target_files is the one-line seal note and no second lead-inbox note is written.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, answer note, submit note; the submit note is the seal note and, on HELD, the BLOCKED note — no lead-inbox note outside target_files); markdown only, `target_paths` and `may_create_paths` empty. Answer and submit note are distinct files with distinct content (ops_checks note --differs-from).
- every unanswered id past last_answered_id answered on exactly one distinct-word line starting with that id, citing a bare plans/ path token exactly as written to a non-empty, non-zero-width-only file outside both inboxes (never a hardlink alias of any inbox file), hyphen-safe ids with no embedded bound key or FAILED/negated text, or held only on its own held_on line and never also answered; one hold never holds the other ids; duplicate, capitalised-duplicate or invented id lines and extra prose refuse
- answer named <instance_id>-answer.md inside own_inbox, never other_inbox; whitespace-only, id-free, empty-unanswered-note, directory/URL/inbox/submit-note/zero-byte citation answers refused
- channel proof due-ness computed in the checker from a mint-form cadence (30m|1h|hourly|daily, at most daily), last_proof (never an answered note) and a pinned now never older than the cadence, pinned proof_due equal to it; when due exactly one channel-proof line citing a non-empty receiver-side file outside both inboxes, even when unanswered notes exist; silence on a relayed channel reported neutrally until transport is checked
- submit note <instance_id>-submit.md exact-key in own_inbox, only instance=/answer=/last_answered= exactly once each in exact equals form, colon/spaced/indented forms, duplicates and extra keys refuse; answer carries exactly one last_answered watermark never past a held id; genesis_id bound below the oldest other_inbox note, repo_root the ancestor containing both inboxes under plans/hq, anomalous/other-prefix/non-note files and subdirectories in other_inbox refuse

## 5. Report + git stamp
Subject: `<instance_id> inbox answered`
Trailers: `Job-Type: OPS-COMMS@v8` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Channel broken (notes not landing): fix the transport in code and prove from the receiver side; never blame the teammate for silence.
