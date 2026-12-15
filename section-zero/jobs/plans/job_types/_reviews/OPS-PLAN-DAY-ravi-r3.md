# OPS-PLAN-DAY deep review r3 — Ravi, 2026-12-15
type: OPS-PLAN-DAY v3 (Noema) · method: whole type + r2 read, planted inputs run in /tmp/sz1251e, exit codes below; check_types 0 defects

## r2 vs v3
Landed: ready_when daily lead day start + previous day DONE + TIME_LEDGER at sha + catalog at sha + approved multi-day plan hadi_ref, lane restart before Hadi yes refused; hadi_verdict true; role/default_lane lead; standards_groups [structure]; ARC/transcript residue gone from Context; day_file/catalog_sha/capacity_minutes fills; note greps instance_id; consumers named in section 1; step 2 scripted plan-vs-actual, watermarks, story order, seal PROPOSED until Hadi yes. Not landed / new defects: line 19 output still contains "workforce" (grep exit 0, verified) while section 4 claims "r-782 grep workforce defect removed" — false in the same file; filter_tags [asset, builder] is shell residue on a lead ops type; side_chats [lead, reviewer] not [lead]; sizing estimated 15 / bucket 20 / kill 40 still breaks the <=10 instance norm and contradicts steps summing 1+8+1=10; day_file is a free fill, not plans/hq/plan/<instance_id>-day.json; no ISO day, role enum, catalog type-id or story-order check.

step 1: claim fresh-head first-commit-wins and resolve placeholders is right, but no one-plan-per-day refusal, so two leads can claim two day plans for the same day, and target_files only required to include hq note, not day_file.
step 2: script plan-vs-actual from TIME_LEDGER, watermarks per role, blocks in story order with catalog type ids within capacity, seal PROPOSED until Hadi yes — right shape, but no script is named, no hadi_ref/message-id field is filled or checked, and 8 minutes inside a 15-minute estimate shows the sizing is invented.
step 3: run checks, seal, readback, note — seal state PROPOSED vs SUBMITTED trailer in section 5 is unresolved, readback command unnamed.

deliverable 1: day_plan jq catalog_sha/blocks/capacity/owner/type/start<end/watermarks — planted-fail: {"catalog_sha":"abc","blocks":[{"owner":"","type_id":"NOT-A-TYPE","estimate_minutes":10,"start":"a","end":"b"}],"watermarks":0} exit 0 (run), good plan exit 0, over-capacity 999-min block exit 1, word-only "workforce" file exit 5 (non-JSON refused); capacity and non-empty now refuse, but empty owner, fake type id, non-time start/end and watermarks:0 all pass, and plan-vs-actual, ISO day, role enum and story order are unchecked.
deliverable 2: hq_note grep instance_id — planted-fail: note "x" lacking the instance id exit 1 (run, same check shape), note naming the instance exit 0; correct refusal, hole is target_files membership only.

standards: structure S1 (plan never schedules a video decision into code) and S3 (blocks follow units in story order) bind but neither reaches the check; keyed planning numbers (instance_max_min, kill_factor, unit_pdf_to_final_min) still not in standards, so capacity is a fill with no standard behind it.
deps: OPS-MANIFESTO produces ledger actuals, OPS-PLAN-HOUR, OPS-DISPATCH and OPS-INSTANCE-CREATE consume the sealed plan, previous OPS-PLAN-DAY is the plan-vs-actual input; consumers named in section 1, producer edge still only in ready_when prose.

## Four lenses
category: ops lead planning right shelf and role; 15/20/40 sizing and [asset, builder] filter_tags are wrong for it.
video-agnostic: no video names, but "workforce" in output (line 19) is the exact r2 keyword defect surviving inside a claim it was removed.
compartment: none correct; day_file free fill instead of a fixed plan home.
information flow: ops, actuals+catalog+approved plan in, consumers named out; consent (hadi_ref) flows in prose only, never into a fill or check, and fake type ids flow out unchecked to instance creation.

verdict: change
change: 1. remove "workforce" from line 19 output and correct section 4's false removal claim; day-plan checker refuses empty owner, type_id not in catalog (NOT-A-TYPE planted exit 0), non-ISO start/end/day, watermarks not per-role object, blocks out of story order; name the plan-vs-actual script
change: 2. sizing to est <=10 bucket 10 kill 20 matching step minutes; filter_tags and side_chats [lead] fixed; day_file fixed home plans/hq/plan/<instance_id>-day.json in target_files with note
change: 3. hadi_ref/message-id becomes an instance_fill checked before seal leaves PROPOSED; one-plan-per-day refusal in step 1; keyed planning standards added, missing = STOP
