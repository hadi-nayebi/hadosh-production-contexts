# n-1739 queue G fix packs — AB-FORK, AB-RETIRE, REV-SAMPLE, REV-CHECK-ALL for Noema main
Claimed first n-1736-queueG-claim at 0e7a990f (first claim attempt n-1735 collided/stale-head 422 x2, renumbered; 1735 then taken by queues E/F/H). All four types v1 in git, Ravi r1 verdict change each. No catalog types written by this worker; main authors v2. Answering r-768.

Common template edits (all four): version 1->2; side_chats team lanes -> roles only; default_lane = role (builder for AB, reviewer for REV — both REV types wrongly say builder); delete jobs.py check deliverable with unset $BEFORE_DIR/$AFTER_DIR and unresolved <target> (cannot run as written, Ravi planted); hq note into target_files with check `grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md` (planted re-run: whitespace note test -f exit 0, non-whitespace grep exit 1); every token in a check added to instance_fill; steps sum = estimated_minutes; claim step names losing-race refusal (re-read head, if claimed_by != self take other work), seal step readback byte-compare at remote head.

## AB-FORK (ab/AB-FORK.md)
Ravi change lines: deliverable proves base sha unchanged and fork differs only inside named compartment; ready_when names AB-SPEC DONE at sha, standards group injected; note fix above.
- ready_when: "depends_on AB-SPEC instance DONE at source sha naming base file, base sha256 and compartment pointer"
- inputs: ["AB-SPEC instance DONE at sha", "base file at sha", "compartment pointer"]
- standards_groups: [structure]; side_chats: [builder, reviewer]
- instance_fill add: base_file, base_sha256, fork_file, compartment_pointer, lead_inbox
- output: "fork file differs from base only at/below compartment_pointer; base file sha256 unchanged"
- deliverables: [{"kind":"base_unchanged","path":"<base_file>","check":"test \"$(sha256sum <base_file> | cut -d' ' -f1)\" = \"<base_sha256>\""},{"kind":"fork_scope","path":"<fork_file>","check":"python3 plans/core/jobs/json_checks.py diff-scope <base_file> <fork_file> <compartment_pointer>"},{"kind":"hq_note",...common}]
  Note json_checks diff-scope syntax verified in git: positional BEFORE AFTER POINTER (not flags).
- steps: 1 claim (1) 2 copy base to fork, edit only inside compartment_pointer (3) 3 run checks + planted base-edit/sibling-edit refusals, seal+readback (1) = 5 = estimate.
- planted re-run: base sha match exit 0, edited-base sha mismatch exit 1.

## AB-RETIRE (ab/AB-RETIRE.md) — TLDR shell, authored rewrite
Ravi: steps retire loser and list dependents (delete orch_wake/lane_wake + TLDR/audio steps), deliverable proves loser unreachable, ready_when AB-PICK DONE at sha, standards injected; note fix.
- subgroup: tldr -> ab; owner: main -> lane; add role: builder; film_or_system: system -> film
- ready_when: "depends_on AB-PICK instance DONE at source sha naming winner, losers and dependents"
- inputs: ["AB-PICK instance DONE at sha", "video/unit pointer file at sha", "dependents list from pick record"]
- standards_groups: [structure]; side_chats: [builder, reviewer]
- instance_fill add: pointer_file, loser_id, retire_record, lead_inbox
- output: "loser_id absent from pointer_file reachable set; retire record lists every dependent invalidated and evidence archived"
- deliverables: [{"kind":"loser_unreachable","path":"<pointer_file>","check":"jq -e --arg loser <loser_id> '[.pointers[]|select(.==$loser)]|length==0' <pointer_file>"},{"kind":"dependents_listed","path":"<retire_record>","check":"jq -e '(.dependents|type==\"array\") and (.evidence|type==\"string\" and length>0)' <retire_record>"},{"kind":"hq_note",...}]
  Main: adapt .pointers to real pointer shape at authoring; if shape differs, check must still refuse loser present.
- steps: 1 claim+verify pick sha (1) 2 remove loser pointer, invalidate listed dependents, archive evidence (2) 3 checks + planted loser-still-pointed refusal, seal+readback (1) = 4 = estimate.
- planted re-run: loser absent exit 0, loser still in pointers exit 1.

## REV-SAMPLE (review/REV-SAMPLE.md)
Ravi: deliverable holds sampled ids, agreement rate, dispute decisions; ready_when names sample rule and window; note fix.
- ready_when: "depends_on REV-ROW instances DONE in named window; sample rule in source: every Nth yes verdict or seeded random 5, seed recorded"
- inputs: ["REV-ROW verdicts in window at sha", "sample rule + seed", "window start/end"]
- standards_groups: [structure] (visual/audio irrelevant unless sampled types need them — main decide, but check must consume group); side_chats: [reviewer]; default_lane: reviewer
- instance_fill add: sample_record, sample_size, sample_seed, window, lead_inbox
- output: "sample record with exactly sample_size ids drawn by recorded rule/seed, agree count, agreement rate, every dispute with decision + evidence cite"
- deliverables: [{"kind":"sample_record","path":"<sample_record>","check":"jq -e --argjson n <sample_size> '(.sample_ids|length)==$n and (.sample_ids|unique|length)==$n and .agree>=0 and .agree<=$n and ([.disputes[]|select((.decision//\"\")==\"\" or (.evidence//\"\")==\"\")]|length)==0' <sample_record>"},{"kind":"hq_note",...}]
- steps: 1 claim (1) 2 draw sample by rule/seed, re-verify each, adjudicate disputes (7) 3 checks + planted empty/cherry-picked sample refusal, seal+readback (1) = 9 = estimate.
- planted re-run: 5-id record with decided dispute exit 0, empty sample exit 1. Cherry-pick defence is rule+seed in source, reviewer redraws.

## REV-CHECK-ALL (review/REV-CHECK-ALL.md)
Ravi: deliverable holds every validator output at named head sha, failures listed or zero proven; note fix.
- ready_when: "depends_on JSON-CHECK instance DONE at source sha; head sha to validate named in source"
- inputs: ["JSON-CHECK instance DONE at sha", "head sha", "validator list"]
- standards_groups: [structure]; side_chats: [reviewer]; default_lane: reviewer
- instance_fill add: validator_record, head_sha, validator_names, lead_inbox
- output: "validator record at head_sha with one entry per named validator: name, exit code, failures list (empty only if exit 0); repair instances minted for failures listed by id"
- deliverables: [{"kind":"validator_record","path":"<validator_record>","check":"jq -e --arg head <head_sha> --argjson names <validator_names> '.head_sha==$head and ([.validators[].name]|sort)==($names|sort) and ([.validators[]|select(.exit!=0 and (.failures|length)==0)]|length)==0' <validator_record>"},{"kind":"hq_note",...}]
- steps: 1 claim+pin head sha (1) 2 run every named validator at that head, triage, mint repairs (7) 3 checks + planted stale-head/empty-record refusal, seal+readback (1) = 9 = estimate.
- planted re-run: record at head with listed failure exit 0, stale head + empty validators exit 1.

Suggested main order: AB-FORK -> AB-RETIRE (A/B chain), then REV-SAMPLE -> REV-CHECK-ALL. Prep only.
