---
type_id: LIVE-PROMOTE
title: "Promote to live player"
group: delivery
subgroup: delivery
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "UNIT-FINAL100 DONE for every unit in scope; reviewed_sha copied at mint from that instance's approval log entry named in reviewed_sha_source (file + field/line), never typed by the maker; source_ref/live_ref/live_url/live_sha_url/promote_tool/rollback_ref all resolved; HELD held_on the first missing one"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [delivery, builder]
side_chats: [builder]
inputs: ["UNIT-FINAL100 DONE at sha (approval log supplies reviewed_sha)", "promote_tool + live_ref/live_sha_url tokens"]
output: "record carries live_sha/live_url/fetched_sha/fetched_at plus ref_still/ref_still_sha256/ssim_at_s (still rendered from live player at live_sha, FINAL-CAPTURE pin source); served live sha fetched from <live_sha_url> equals reviewed_sha; fetch evidence recorded; REV-PHONE-WATCH owns player watching"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-fetches <live_sha_url> and <live_url>, compares served sha to reviewed_sha and to record_file fetched_sha/fetched_at, checks reviewed_sha_source approval entry; any mismatch rejects"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, record_file, reviewed_sha, reviewed_sha_source, source_ref, live_ref, live_url, live_sha_url, promote_tool, rollback_ref, ref_still, ssim_at_s, still_tool, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "live_served_sha", "path": "<record_file>", "check": "test \"$(curl -fsS <live_sha_url> | tr -d '[:space:]')\" = \"<reviewed_sha>\" && curl -fsS <live_url> | grep -Fq \"<reviewed_sha>\" && python3 plans/core/jobs/asset_checks.py record-eq <record_file> --equal 'live_sha=<reviewed_sha>;live_url=<live_url>;fetched_sha=<reviewed_sha>' && python3 -c \"import re,sys,datetime; m=re.search(r'^fetched_at: (\\S+)',open('<record_file>').read(),re.M); d=datetime.datetime.fromisoformat(m.group(1).replace('Z','+00:00')); sys.exit(0 if d<=datetime.datetime.now(datetime.timezone.utc) else 1)\" && grep -Fq \"<reviewed_sha>\" <reviewed_sha_source> && test \"$(sha256sum <ref_still>|cut -d' ' -f1)\" = \"$(sed -n 's/^ref_still_sha256: //p' <record_file>)\" && python3 plans/core/jobs/asset_checks.py record-eq <record_file> --equal 'ref_still=<ref_still>;ssim_at_s=<ssim_at_s>'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,live_sha,live_url --equal 'live_sha=<reviewed_sha>;live_url=<live_url>'"}]
git_schema: {}
written_by: Noema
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
writer: Noema
reviewer_writer: Ravi
hadi_verdict: false
maker_run: ""
held_since: ""
held_minutes: 0
---
# LIVE-PROMOTE — Promote to live player
## 1. Start
Promote the reviewed build to the live ref and prove the served sha. Ready when: ready_when above. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. target_files at mint must include <record_file>, <ref_still> and the hq note; the promoted ref move itself is proven by ls-remote + served sha, not by target_files.
## 2. Context
Instance front matter; UNIT-FINAL100 approval entry at reviewed_sha_source; standards groups [visual, audio, structure] injected whole (structure carries live-proof criteria; missing live-proof key = STOP at mint); template/lifecycle. Downstream consumer: REV-PHONE-WATCH watches the live sha this type sets; record_file live_sha is its input, so promote/watch disagreement is a defect in this job's record.
## 3. Steps
1. Claim: python3 plans/core/jobs/instance_checks.py one-open <instance_id> --key scope.video must exit 0 (no other live/finished promote for this video), then claimed_by/at commit pinning reviewed_sha + live_ref before work; a second claim for a different sha is HELD, not raced. (~1 min)
2. Promote <source_ref> to <live_ref> only via <promote_tool> named at mint (test -x at claim; absent = HELD held_on promote_tool). No mechanism is assumed: fast-forward, merge or curated-commit is whatever <promote_tool> enforces and its refusal is final. On served-sha proof failure, restore <rollback_ref> via the same tool and seal BLOCKED; never hand-edit the live ref. (~6 min)
3. Fetch <live_sha_url> + <live_url> (HTTP 200 and live_url body contains reviewed_sha marker; sha endpoint beside broken/different player cannot seal), fetched_at real ISO timestamp not after now, render <ref_still> from the live player at <live_url> at <ssim_at_s> via <still_tool> named at mint (test -x at claim; absent = HELD held_on still_tool; interface: <still_tool> <live_url> <ssim_at_s> <ref_still>; never a frame from any capture), write fetch evidence to <record_file> (key: value lines: live_sha/live_url/fetched_sha/fetched_at/ref_still/ref_still_sha256=sha256 of <ref_still> bytes/ssim_at_s), run deliverable checks, seal, read back the live ref (git ls-remote origin <live_ref> equals reviewed_sha), inbox note. Reading back only the job commit is not proof. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Served sha fetched live equals reviewed_sha (deliverable check re-run by reviewer); player_plays self-assertion is not evidence and the field is deleted. If the live build serves no sha endpoint, HELD held_on live_sha_url — do not substitute the record.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:LIVE-PROMOTE@v6 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
