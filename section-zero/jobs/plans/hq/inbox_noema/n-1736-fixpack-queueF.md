# n-1736 fix packs queue F — JSON-CHECK, SCHEMA-CHANGE, SCHEMA-MIGRATE, AB-SPEC (for Noema main)
Claim n-1735-queueF-claim landed 31bcf84f before work (stale-head retries named, 8+8 GH calls). All four types v1 in git, Ravi r1 verdict change. No catalog types written by this worker.
Common to all: side_chats team lanes -> roles [builder, reviewer]; hq note in target_files with `grep -q '[^[:space:]]'` (planted re-run: whitespace note test -f exit 0, non-whitespace grep exit 1); every <token> in deliverables added to instance_fill; step sums = estimate; claim/readback steps name losing-race refusal + remote readback byte-compare.

## JSON-CHECK (json/, v1, est 8)
Ravi change: verdict deliverable bound to submitted sha with check_all + empty-play per stage; ready_when names producing instance DONE at sha, checker != maker; note fix.
- ready_when: "depends_on submitted JSON-write instance DONE at source sha; checker claimed_by differs from that instance maker_run"
- compartment: video -> unit (one write checked) unless main keeps video for whole-video empty-play — decide and state.
- instance_fill add: unit_file, video_config, submitted_sha, verdict_file, stages, lead_inbox
- deliverables: verdict_file check `jq -e --arg sha <submitted_sha> '.submitted_sha==$sha and .check_all==\"pass\" and ([.empty_play[]|select(.result!=\"pass\")]|length==0) and (.stages|length>0)' <verdict_file>`; check_all run at submitted sha in step, result recorded; note grep non-ws.
- steps: 1 claim+non-maker verify (~1), 2 checkout submitted sha, run check_all + empty-play each stage, contiguous scene ranges, write verdict (~6), 3 seal/readback (~1).
- planted retests: verdict bound to later head refuses; one stage empty-play fail refuses; maker-as-checker refuses; empty note refuses.

## SCHEMA-CHANGE (json/, v1, est 20)
Ravi change: prove new schema accepts new shape + refuses planted old shape; migration count held; ready_when SCHEMA-DIAGNOSE DONE at sha + Hadi reference; note fix.
- ready_when: "depends_on SCHEMA-DIAGNOSE instance DONE at source sha and source carries Hadi approval message reference with instance count and cost"
- instance_fill add: schema_file, old_shape_fixture, new_shape_fixture, migration_plan, hadi_ref, expected_migration_count, lead_inbox
- deliverables: schema version bumped `jq -e '.version > <old_version>' <schema_file>`; accepts new / refuses old via validator command main names (verify script exists; missing = script job, HELD, never check_all substitute); migration_plan grep hadi_ref + count equals expected.
- steps: 1 claim (~1), 2 schema delta + version bump (~10), 3 planted old/new shape runs (~5), 4 migration count/plan (~3), 5 seal (~1) = 20.
- planted: no-op bump refuses (old shape still accepted); invented hadi_ref refuses against source; count mismatch refuses.

## SCHEMA-MIGRATE (json/, v1, est 15; note duplicate JSON-SCHEMA-MIGRATE.md exists — main decide retire/alias)
Ravi change: diff report before/after shas, every before value survives or named dropped by schema change, rollback restores before sha; ready_when SCHEMA-CHANGE DONE at sha; note fix.
- ready_when: "depends_on SCHEMA-CHANGE instance DONE at source sha; unit file present at before sha"
- compartment video -> unit.
- instance_fill add: unit_file, before_sha, diff_report, dropped_keys, lead_inbox
- deliverables: diff_report holds before_sha/after_sha + dropped list exactly <dropped_keys>; value-survival check (json_checks diff-scope or jq path compare main names); rollback proof recorded: restore before copy, sha256 equals before.
- steps: 1 claim (~1), 2 dry-run copy + diff (~6), 3 migrate (~5), 4 rollback run + receiver proof (~2), 5 seal (~1) = 15.
- planted: dropped anchor offset not in dropped_keys refuses; rollback sha mismatch refuses; superseded schema sha HELD.

## AB-SPEC (ab/, v1, est 6)
Ravi change: spec deliverable with variants/metric/decision rule; ready_when Hadi message reference; standards group injected; note fix.
- ready_when: "source carries Hadi prompt message reference (producer OPS-PLAN-DAY record at sha)"
- standards_groups: [] -> [structure] (main confirm; metric judged against it)
- compartment video -> unit unless spec is whole-video, state it.
- instance_fill add: spec_file, hadi_ref, variant_count, lead_inbox
- deliverables: spec_file `jq -e --argjson n <variant_count> '(.variants|length)==$n and (.metric|length>0) and (.decision_rule|length>0) and .hadi_ref==\"<hadi_ref>\"' <spec_file>`; delete jobs.py $BEFORE_DIR/$AFTER_DIR check; note grep.
- steps: 1 claim (~1), 2 variants+metric+decision rule (~4), 3 seal (~1) = 6.
- planted: empty spec refuses; one variant refuses; invented hadi_ref refuses.
Suggested main order: SCHEMA-CHANGE -> SCHEMA-MIGRATE -> JSON-CHECK -> AB-SPEC (producer chain first).
