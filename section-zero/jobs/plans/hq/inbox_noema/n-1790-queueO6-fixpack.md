# n-1790 queueO6 fix pack — Noema change types AB/Review/Delivery/Ops (16 types), answering r-791/r-792

Claim: n-1783-queueO6-claim.md at b82be017. Census at head de5bc999/35aa5fb8: all 16 Noema-written types in ab/review/delivery/ops carry Ravi change verdicts (AB-SPEC v2, AB-FORK v3 stale r2-on-v2, AB-RETIRE v2, REV-SAMPLE v2, REV-CHECK-ALL v2, REV-PHONE-WATCH v2, LIVE-PROMOTE v2, RUNTIME-TRIM v2, FINAL-CAPTURE v3, PUBLISH-PACK v4, OPS-PLAN-DAY v3, OPS-INSTANCE-CREATE v2, OPS-TLDR v2 stale r1-on-v1, OPS-LIAISON-SWEEP v2 stale r1-on-v1, OPS-SELF-MAINT v2, OPS-INFRA-REPAIR v2).

For Noema main to author next versions (worker edited no catalog type). Each section: exact current line -> replacement per Ravi change line, checker existence verified (ab_checks build/pick only, review_checks cut-check/gate-build/frame-proof/row-verdict, ops_checks/plan_check/instance_checks present in core/jobs; missing modes named HELD, never invented), planted fakes run with exit codes in each partition.

Next versions: AB-SPEC v3, AB-FORK v4, AB-RETIRE v3, REV-SAMPLE v3, REV-CHECK-ALL v3, REV-PHONE-WATCH v3, LIVE-PROMOTE v3, RUNTIME-TRIM v3, FINAL-CAPTURE v4, PUBLISH-PACK v5, OPS-PLAN-DAY v4, OPS-INSTANCE-CREATE v3, OPS-TLDR v3, OPS-LIAISON-SWEEP v3, OPS-SELF-MAINT v3, OPS-INFRA-REPAIR v3. Prep only, lanes paused.

---
# Queue O6 partition AB — next-version fix pack (AB-SPEC, AB-FORK, AB-RETIRE)

Sources read whole: `src/types/{AB-SPEC,AB-FORK,AB-RETIRE}.md` (current local copies:
AB-SPEC v2, AB-FORK **v3**, AB-RETIRE v2) and `src/reviews/{AB-SPEC,AB-FORK,AB-RETIRE}-ravi-r2.md`.
Every Ravi `change:` line (3 per type) is mapped below. No catalog file was edited; this pack is
the exact line replacements for the next version of each type. Quoted current lines are verbatim
from the local copies — note AB-FORK r2 reviewed v2, and current v3 already contains one fix.

## Checker existence, verified locally (no invented modes)

- `~/workspace/queueM/tools/` contains only `asset_checks.py` and `check_types.py`.
  - `asset_checks.py note <file> --instance <id> --require result` **exists** (mode `note` in
    `main()`; exit 0 ok, 3 refused). Verified by running it: a note with `instance:`/`result:`
    keys exits 0, a note containing only `.` exits 3. All three hq_note checks below use it,
    replacing the `grep -q '[^[:space:]]'` check that passed `.`.
  - `check_types.py` allowed check prefixes include `bash `, `jq `, `python3 `, `grep `;
    `standards_groups` values must be in {transcript, audio, visual, structure}. The three
    replacement `deliverables:` lines below were parsed with `yaml.safe_load` and passed
    `check_types.deliverable_errs` with 0 errors.
- `~/workspace/queueO6/tools/ab_checks.py` **exists**, modes `build` and `pick` only
  (`--selftest` run: 16/16, exit 0; refused exit 3). It has **no** `spec`, `fork`, or `retire`
  mode, so none is cited. Its pick-record schema is JSON `{winner, losers:[...], scores, rule,
  hadi_ref}` — see the AB-RETIRE deviation note. Its build mode is what scores forks for
  AB-PICK (numeric score per spec variant, base sha re-hashed, exactly one DONE AB-FORK child
  per variant).
- `json_checks.py` is **not present** in `~/workspace/queueM/tools/` nor `~/workspace/queueO6/tools/`.
  A copy exists at `~/workspace/goals/noema-joining-ravi-s-section-zero-studio/hidden_files/wake-20261215-1143/json_checks.py`
  with modes `ptr|ids|len|eq|diff-scope|selftest` (exit 0 ok, 1 finding, 2 usage), and Ravi ran
  `diff-scope` from git in r2 — but it is not in the inspected local tool dirs, so:
  **HELD plan job `HELD-AB-JSON-CHECKS`**: land `plans/core/jobs/json_checks.py` (modes
  `diff-scope` and `eq`, with selftest incl. identical-file and shallow-pointer plants) in the
  shared repo and read it back at head before any AB-FORK v4 instance is minted; until then
  AB-FORK instances are HELD on that job. The AB-FORK check below still names `diff-scope`
  (mode verified in the copy above and in Ravi's r2 run), never an invented mode.
- `jobs.py claim <instance> --by <lane>` exists (`~/workspace/section-zero/core-jobs/jobs.py`,
  subparsers include `claim`, `check`, `seal`, `review`, `reactivate`; no `children`/`invalidate`
  subparser in this local copy). Claim steps below cite `jobs.py claim`; dependent invalidation
  in AB-RETIRE is therefore written as the fan-out commit naming each dependent, not as an
  invented `jobs.py invalidate` command — **HELD plan job `HELD-AB-JOBS-FANOUT`** if the repo
  copy also lacks it: add the invalidation fan-out to `jobs.py` with a planted dependent that
  must flip to INVALIDATED, before AB-RETIRE v3 instances with dependents are minted.

Common to all three (Ravi r2 body findings, same in each): claim step names the command, seal
step names the readback, and the hq note path is put into `target_files` at mint so the
exactly-`target_files` commit rule and the note check agree (note committed but unlisted =
commit-checker refusal; note listed but unwritten = `asset_checks note` exit 3).

---

## 1. AB-SPEC v2 → v3

Ravi change lines: (1) inject a standards group; (2) hq note path into `target_files`;
(3) deliverable 1 refuses duplicate/non-string variants so `["A","A"]` fails.

```
version: 2
-> version: 3

standards_groups: []
-> standards_groups: [structure]

instance_fill: [objective, source, scope, target_files, target_paths, spec_file, hadi_ref, lead_inbox]
-> instance_fill: [objective, source, scope, target_files, target_paths, spec_file, hadi_ref, pointer, lead_inbox]
   (mint rule, stated in step 3/done-check below: target_files = [<spec_file>,
    plans/hq/<lead_inbox>/<instance_id>-submit.md] exactly; pointer is the JSON pointer
    AB-FORK will write at, bound here so AB-FORK's depth rule has a producer)

deliverables: [{"kind": "spec", "path": "<spec_file>", "check": "jq -e --arg ref <hadi_ref> '.hadi_ref==$ref and (.variants|length>=2) and (.metric|length>0) and (.decision_rule|length>0)' <spec_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
-> deliverables: [{"kind": "spec", "path": "<spec_file>", "check": "jq -e --arg ref <hadi_ref> '.hadi_ref==$ref and (.variants|length>=2) and (.variants|all(.[];type==\"string\" and length>0)) and (.variants|length==(unique|length)) and (.metric|type==\"string\" and length>=3) and (.decision_rule|type==\"string\" and length>=8) and (.pointer|type==\"string\" and test(\"^/unit/(beats|scenes)/[0-9]+(/|$)\"))' <spec_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]

1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
-> 1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work. (~1 min)

2. spec variants, metric, decision rule. (~4 min)
-> 2. Write <spec_file>: >=2 distinct string variants that differ in what the viewer hears/sees, a measurable metric (a number a checker or scorer can produce, not a taste word), a decision rule that recomputes the winner from the metric, hadi_ref, and pointer at /unit/beats/<i>/... or /unit/scenes/<i>/... where the variant value will live. (~4 min)

3. Seal final commit, remote readback, one-line inbox note. (~1 min)
-> 3. Seal: commit exactly target_files ([<spec_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md], note carrying `instance: <instance_id>` and `result:` keys), push, read <spec_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED. (~1 min)

- spec complete; decision rule named.
-> - spec complete: variants distinct strings, metric measurable, decision rule recomputes the winner, pointer no shallower than /unit/beats/<i> or /unit/scenes/<i>; target_files contains the hq note path.

Subject instance_id change. Trailers Job-Type:AB-SPEC@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
-> Subject instance_id change. Trailers Job-Type:AB-SPEC@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
```

Standards rationale: `[structure]` injects S1 (every decision in JSON — the spec is that JSON)
at claim, so missing-standard STOP can fire; Ravi named no group for AB-SPEC, and structure is
the group he named for the other two AB types. If a spec's metric is audio/visual, that is a
mint-time standards addition for the lead, not a type edit.

Planted fake that must refuse (run locally against the replacement jq, exit **1**):
`{"hadi_ref":"msg-1","variants":["A","A"],"metric":"x","decision_rule":"y","pointer":"/unit"}`
with `--arg ref msg-1` → `false`, exit 1 (duplicate variants, trivial metric/rule, shallow
pointer each independently fail). Good spec `variants:["alt-a","alt-b"], metric:"score",
decision_rule:"highest score", pointer:"/unit/beats/0/audio"` → exit 0. Note of `.` →
`asset_checks note` exit **3**.

---

## 2. AB-FORK v3 → v4

Ravi change lines: (1) diff_scope proves the fork differs at the pointer and refuses
`fork_file == base_file` and pointers shallower than `/unit/beats/<i>` or `/unit/scenes/<i>`;
(2) deliverable 1 lint-clean `bash -c "echo ... | sha256sum -c -"`; (3) `standards_groups
[structure]`, `parent_instance` = AB-BUILD instance, hq note in `target_files` with a check
refusing ~<20-char notes, step 2 defines the fork as base copy + spec variant value at the spec
pointer, scored for AB-PICK.

Change (2) is **already applied in current v3** — verified, no edit:
current line `deliverables: [{"kind": "base_unchanged", ... "check": "bash -c \"echo '<base_sha256>  <base_file>' | sha256sum -c -\""}, ...]`
starts with the allowed `bash ` prefix, so `check_types` no longer reports "check is prose".
It is carried into the replacement deliverables line below unchanged.

```
version: 3
-> version: 4

ready_when: "depends_on AB-SPEC instance DONE at sha"
-> ready_when: "depends_on AB-SPEC instance DONE at sha and parent_instance is an AB-BUILD instance naming this variant"

inputs: ["AB-SPEC DONE at sha"]
-> inputs: ["AB-SPEC DONE at sha", "parent AB-BUILD instance", "spec_file at sha"]

standards_groups: []
-> standards_groups: [structure]

instance_fill: [objective, source, scope, target_files, target_paths, base_file, fork_file, base_sha256, pointer, lead_inbox]
-> instance_fill: [objective, source, scope, target_files, target_paths, base_file, fork_file, base_sha256, pointer, spec_file, variant, parent_instance, lead_inbox]
   (mint rules: objective contains `variant: <variant>` — ab_checks build reads it there;
    pointer copied from <spec_file>.pointer; target_files = [<fork_file>,
    plans/hq/<lead_inbox>/<instance_id>-submit.md] exactly, base_file never in target_files)

deliverables: [{"kind": "base_unchanged", "path": "<base_file>", "check": "bash -c \"echo '<base_sha256>  <base_file>' | sha256sum -c -\""}, {"kind": "diff_scope", "path": "<fork_file>", "check": "python3 plans/core/jobs/json_checks.py diff-scope <base_file> <fork_file> <pointer>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
-> deliverables: [{"kind": "base_unchanged", "path": "<base_file>", "check": "bash -c \"echo '<base_sha256>  <base_file>' | sha256sum -c -\""}, {"kind": "diff_scope", "path": "<fork_file>", "check": "bash -c \"test '<base_file>' != '<fork_file>' && [[ '<pointer>' =~ ^/unit/(beats|scenes)/[0-9]+(/.*)?$ ]] && ! cmp -s <base_file> <fork_file> && jq -e --arg p '<pointer>' '.pointer==$p and (.variants|index(\\\"<variant>\\\"))!=null' <spec_file> && python3 plans/core/jobs/json_checks.py diff-scope <base_file> <fork_file> <pointer>\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]

1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
-> 1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work. (~1 min)

2. fork alternate compartment. (~3 min)
-> 2. Fork = byte copy of <base_file> to <fork_file> with only the AB-SPEC variant value for <variant> written at <pointer> (= <spec_file>.pointer, no shallower than /unit/beats/<i> or /unit/scenes/<i>); base file untouched. The fork is scored by the parent AB-BUILD (ab_checks build: numeric score per spec variant) for AB-PICK; a fork with no score blocks AB-BUILD close. (~3 min)

3. Seal final commit, remote readback, one-line inbox note. (~1 min)
-> 3. Seal: commit exactly target_files ([<fork_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md], note carrying `instance: <instance_id>` and `result:` keys), push, read <fork_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED. (~1 min)

- fork isolated; base untouched.
-> - fork isolated and non-identical: fork_file != base_file, pointer = spec pointer at beat/scene depth or deeper, diff only at/below pointer, variant named in spec; base sha256 unchanged; target_files contains the hq note path and not base_file.

Subject instance_id change. Trailers Job-Type:AB-FORK@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
-> Subject instance_id change. Trailers Job-Type:AB-FORK@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
```

Residual, named honestly: no verified checker proves the value written at `<pointer>` equals
the spec's variant *value*, because the spec schema `ab_checks.py` reads carries variant
*names* only. The replacement check binds pointer + variant membership + non-identity +
diff-scope; value equality stays with the non-maker reviewer sample until
**HELD plan job `HELD-AB-FORK-VALUE`**: extend the spec schema with per-variant values and add
an `ab_checks.py fork` mode (base copy, value at pointer equals spec value, planted
wrong-value fork must exit 3) — do not mint AB-FORK v4 instances claiming value-proof before it lands.
`diff-scope` itself is under `HELD-AB-JSON-CHECKS` above.

Planted fakes that must refuse (bash/jq/cmp halves run locally; `diff-scope` half per Ravi r2
and the verified copy, exit 1 on out-of-pointer edits):
- fork byte-identical to base (`cp base.json fork.json`, pointer `/unit`) → replacement check
  exit **1** (shallow-pointer regex and `! cmp -s` both fail; run locally, exit 1).
- `fork_file == base_file` → `test '<base_file>' != '<fork_file>'` fails, exit **1**.
- good fork (only `/unit/beats/0/audio` changed, spec pointer matches, variant in spec) →
  bash/jq/cmp halves exit 0 locally; full check exit 0 once `diff-scope` is landed per HELD job.
- note of `.` → `asset_checks note` exit **3**.

---

## 3. AB-RETIRE v2 → v3

Ravi change lines: (1) replace steps 1 and 3 and Start/Context with catalog steps (claim via
jobs.py; retire = remove loser's pointer, archive loser file under `may_create_paths`,
invalidate dependents through the jobs.py fan-out; seal with remote readback + inbox note),
`role: builder`, subgroup `readiness`, owner `lane`; (2) deliverable 1 refuses substring/path
references (`contains($loser)`), proves winner still present, binds `loser_id` to the AB-PICK
record; (3) deliverable 2 requires `loser_id`/`pick_sha`/evidence-array-of-non-empty,
`standards_groups [structure]`, hq note in `target_files` refusing `.` notes.

Deviation on (2)'s binding, with reason: Ravi wrote `grep -q "^loser: <loser_id>" <pick_record>`
against AB-PICK v2's text record. The verified local checker `ab_checks.py pick` reads a JSON
pick record `{winner, losers:[...]}`; a `loser:` grep would refuse every record that checker
accepts. The replacement binds with `jq` against that JSON schema instead — same binding,
stronger (winner and loser both checked). If the repo AB-PICK still writes text, this line and
`ab_checks pick` cannot both be right and the lead must settle the pick-record schema before minting.

```
version: 2
-> version: 3

subgroup: tldr
-> subgroup: readiness

owner: main
-> owner: lane
   role: builder
   (role line inserted; current file has no role: field — default_lane: builder already present)

do_not_pick_when: "production paused without Hadi consent to implement plan"
-> do_not_pick_when: "held_on input missing, frozen span, maker would review own work"

filter_tags: [ab, main]
-> filter_tags: [ab, forward]

standards_groups: []
-> standards_groups: [structure]

instance_fill: [objective, source, scope, target_files, target_paths, pointer_file, loser_id, record_file, lead_inbox]
-> instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, pointer_file, loser_id, winner_id, pick_record, pick_sha, loser_file, loser_sha256, archive_file, record_file, lead_inbox]
   (mint rules: loser_id/winner_id copied from <pick_record>, pick_sha = sha256 of
    <pick_record>; target_files = [<pointer_file>, <record_file>,
    plans/hq/<lead_inbox>/<instance_id>-submit.md] exactly; may_create_paths = [<archive_file>])

deliverables: [{"kind": "loser_unreachable", "path": "<pointer_file>", "check": "jq -e --arg loser <loser_id> '[..|strings|select(.==$loser)]|length==0' <pointer_file>"}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.dependents|type==\"array\") and (.evidence|length>0)' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
-> deliverables: [{"kind": "loser_unreachable", "path": "<pointer_file>", "check": "bash -c \"jq -e --arg loser '<loser_id>' --arg winner '<winner_id>' '([..|strings|select(contains($loser))]|length==0) and ([..|strings|select(.==$winner)]|length>=1)' <pointer_file> && jq -e --arg loser '<loser_id>' --arg winner '<winner_id>' '.winner==$winner and (.losers|index($loser))!=null' <pick_record>\""}, {"kind": "record", "path": "<record_file>", "check": "bash -c \"jq -e --arg loser '<loser_id>' --arg winner '<winner_id>' '(.loser_id==$loser) and (.winner_id==$winner) and (.pick_sha|type==\\\"string\\\" and test(\\\"^[0-9a-f]{64}$\\\")) and (.dependents|type==\\\"array\\\" and all(.[];type==\\\"string\\\" and length>0)) and (.evidence|type==\\\"array\\\" and length>0 and all(.[];type==\\\"string\\\" and length>0))' <record_file> && echo '<loser_sha256>  <archive_file>' | sha256sum -c -\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]

Retire loser alternate. Ready when AB-PICK. No quiet wake: minimal prefixed response always.
-> Retire loser alternate. Ready when: depends_on AB-PICK instance DONE at sha naming loser. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.

Previous TLDRs, owed list with ages, fresh lead inbox, lane queues/backlog/lag dials, assignment/template state.
-> Instance front matter; AB-PICK record at pick_sha; pointer file; dependents of the loser; structure standards (S1 S2 S3). Nothing else needed.

1. Run orch_wake/lane_wake scripts filter/pick/inject; kill-scan readiness. (~2 min)
-> 1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work. (~1 min)

2. retire loser, invalidate dependents, archive evidence. (~1 min)
-> 2. Retire: remove every pointer to <loser_id> (id or path) from <pointer_file> leaving <winner_id> reachable; move <loser_file> to <archive_file> under may_create_paths (archive, never delete; sha256 must still equal <loser_sha256>); invalidate each dependent in one fan-out commit naming every dependent instance; write <record_file> {loser_id, winner_id, pick_sha, dependents[], evidence[]}. (~2 min)

3. Report last: prefixed TLDR + newly generated audio spoken for listening, written links/ids. (~1 min)
-> 3. Seal: commit exactly target_files ([<pointer_file>, <record_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md] plus <archive_file> under may_create_paths, note carrying `instance: <instance_id>` and `result:` keys), push, read <pointer_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED. (~1 min)

- Commit touches exactly target_files; loser unreachable dependents listed.
-> - Commit touches exactly target_files (+may_create_paths CREATE only for <archive_file>); no string in <pointer_file> contains <loser_id>, <winner_id> still present, loser/winner bound to <pick_record>; record carries loser_id, winner_id, pick_sha, dependents and non-empty evidence strings; archived loser sha256 unchanged; target_files contains the hq note path.

Trailers Job-Type:AB-RETIRE@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1
-> Trailers Job-Type:AB-RETIRE@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1

Kill at 10 min never merge partial; change something reactivate; twice escalate. Blocked exact blocker + alternative work same wake.
-> Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
```

Also fix the category fields Ravi flagged in the four lenses but not in a change line:
`film_or_system: system` is left as-is (retiring a pointer is system work; Ravi did not ask to
change it) — flagged here so the lead decides, not silently changed.

Planted fakes that must refuse (run locally against the replacement checks):
- pointer file `{"pointer":"variants/B057-alt-b.json","winner":"alt-a"}` with
  `loser_id=alt-b` (path reference, Ravi's plant) → deliverable 1 exit **1** (`contains`).
  Pointer file `{}` also fails: winner absent. `loser_id` filled with the winner id fails the
  pick-record binding (`.losers|index($loser)` null). Good pointer (winner only) + matching
  pick record → exit 0.
- record `{"dependents":[],"evidence":"x"}` → deliverable 2 jq exit **1** (evidence not an
  array; also missing loser_id/winner_id/pick_sha). `evidence:[""]` fails `all(length>0)`.
- note of `.` → `asset_checks note` exit **3**.

---

## HELD plan jobs named (missing locally, not invented around)

1. `HELD-AB-JSON-CHECKS` — land `plans/core/jobs/json_checks.py` (`diff-scope`, `eq`, selftest
   with identical-file + shallow-pointer plants) in the shared repo, read back at head.
   Blocks: minting AB-FORK v4 instances.
2. `HELD-AB-FORK-VALUE` — spec per-variant values + `ab_checks.py fork` mode proving the value
   at the pointer equals the spec variant value (planted wrong value exits 3).
   Blocks: claiming value-proof for AB-FORK; reviewer sample covers it until then.
3. `HELD-AB-JOBS-FANOUT` — dependent-invalidation fan-out in `jobs.py` if the repo copy lacks
   it as the local copy does (planted dependent must flip INVALIDATED).
   Blocks: AB-RETIRE v3 instances that have dependents.
# Queue O6 partition Review — next-version fix pack (REV-SAMPLE, REV-CHECK-ALL, REV-PHONE-WATCH)

Sources read whole: `src/types/{REV-SAMPLE,REV-CHECK-ALL,REV-PHONE-WATCH}.md` (all v2) and
`src/reviews/{REV-SAMPLE,REV-CHECK-ALL,REV-PHONE-WATCH}-ravi-r2.md`.
All three verdicts: `change` (3 + 3 + 4 change lines). Every change line is mapped below;
body-step/readiness findings not in a change line are folded into the same replacement lines
and marked *(body)*. No catalog edits made; this file is the pack only. Next version = v3 for all.

## Checker existence — verified, nothing invented

Verified in `~/workspace/queueO6/tree.json` (head `35aa5fb8e70563dd70e4c7686f790d3b2eb405e9`)
and by reading local snapshot copies / running them:

| Command used in fixes | Exists | Verified mode |
|---|---|---|
| `plans/core/jobs/json_checks.py` | tree ✓, local copy read + `selftest` PASS 16/16 exit 0 | `ids FILE POINTER --equal LIST` (order-kept, exit 0/1/2) |
| `plans/core/compartments/check_all.py` | tree ✓, local copy read; no-`--config` run exit 2 usage | `--config <video_config>` only (no `--unit`); exit 0 zero / 1 findings / 2 usage / 3 missing-or-legacy |
| `plans/core/jobs/jobs.py` | tree ✓, local copy read | `claim INSTANCE --by WORKER`; `children INSTANCE [--all-done] [--expect-types …]`, prints `<id> <lifecycle> <type>` per child |
| `plans/core/jobs/review_checks.py` | tree ✓, local copy read | modes `cut-check`, `gate-build`, `frame-proof`, `row-verdict` — **none** covers sample/validator/phone records, so none is used |
| `jq`, `grep` | local `jq-1.7` | all jq programs below run verbatim on planted files (exits in tables) |

Caveat: local copies are snapshots; tree confirms the paths at head. Parent re-verifies modes
at apply time on fresh head.

### HELD items (missing checker / producer — do not invent)

1. **REV-SAMPLE seeded derivation: HELD.** No seeded sampler exists in the tree (searched
   `plans/core/jobs/*`, no `sample`/`seed` checker). Ravi change 3 requires ids "derived by a
   seeded command from rule+seed (recomputed in the check)". Until a sampler script lands
   (proposed name `plans/core/jobs/sample_pick.py`, a job to mint, not an existing mode),
   REV-SAMPLE v3 is **not mintable**: minting is HELD `held_on: plans/core/jobs/sample_pick.py`.
   The v3 lines below are still exact; the ids-file check they use exists today.
2. **REV-CHECK-ALL producer:** JSON-CHECK's `--unit` flag does not exist in `check_all.py`
   (verified: `--config` required). That is JSON-CHECK's defect, not this type's; until
   JSON-CHECK can reach DONE, REV-CHECK-ALL instances stay HELD on that dependency. Named in
   the ready_when replacement so the hold is explicit, not silent.
3. `jobs.py children` loop logic was tested with a stub emitting the verified output format
   (`<id> <lifecycle> <type>`), not against a live instance tree (none in this partition).

Common to all three (Ravi, each review): `default_lane` agrees with `role: reviewer`;
hq note in `target_files` with a check refusing `"."`/`"x"` notes (note format now defined:
`<instance_id>: <at least five words>`); claim/readback get real commands *(body)*;
`filter_tags` drops `transcript-or-pdf-ready`; `side_chats: [reviewer]`.

---

## 1. REV-SAMPLE v2 → v3

Ravi change lines: (1) ids from a file or quoted token so jobs.py-minted correct record exits 0
— taken: file route via verified `json_checks.py ids`. (2) `agree` recomputed, unique ids,
non-empty evidence, disagreement `dispute.decided` by non-sampler. (3) ready_when
depends_on REV-ROW DONE at sha + seeded derivation (HELD, above), `default_lane: reviewer`,
hq note in target_files refusing `"."`. *(body)* sampler ≠ original REV-ROW reviewer;
re-verify = re-run reviewed instance's deliverable checks at its sha; dispute goes to
lead/third non-maker, sampler never adjudicates own dispute; vocabulary `effective`
(not "yes"); disagreement cites standard id; record carries `maker_run` so result can move
that maker's score; standards [visual, audio] now consumed via `dispute.standard_id`.

Exact lines (`L<n>` = current file line):

- L3 `title: "Re-check sample of yes verdicts adjudicate"` -> `title: "Re-check sample of effective verdicts, disputes decided by non-sampler"`
- L6 `version: 2` -> `version: 3`
- L12 `default_lane: builder` -> `default_lane: reviewer`
- L13 `ready_when: "REV-ROW window present with sample rule and seed in source"` -> `ready_when: "depends_on REV-ROW instances DONE at sha; sample_ids_file derived from sample_seed by seeded sampler, recomputed in check (HELD held_on plans/core/jobs/sample_pick.py until that checker lands); sampler_run differs from every sampled original_reviewer"`
- L15 `do_not_pick_when: "held_on input missing, frozen span, maker would review own work"` -> `do_not_pick_when: "held_on input missing, frozen span, sampler is maker or original reviewer of any sampled verdict"`
- L16 `filter_tags: [review, reviews, transcript-or-pdf-ready]` -> `filter_tags: [review, reviews]`
- L17 `side_chats: [builder, reviewer]` -> `side_chats: [reviewer]`
- L18 `inputs: ["review window","sample rule and seed"]` -> `inputs: ["REV-ROW instances DONE at sha","sample_ids_file (one id per line, seeded order)","sample_seed"]`
- L19 `output: "sample record exact unique ids, agree count, disputes decided with evidence"` -> `output: "sample record: exact seeded ids, agree recomputed from recheck==original, every disagreement decided by lead/third non-maker with standard_id and evidence, maker_run per sample"`
- L24 `review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"` -> `review_method: "non-maker re-runs deliverable checks and re-derives sample ids from sample_seed; pass only if ids, agree and dispute decisions reproduce"`
- L28 `instance_fill: [objective, source, scope, target_files, target_paths, sample_record, sample_ids, lead_inbox]` -> `instance_fill: [objective, source, scope, target_files, target_paths, sample_record, sample_ids_file, sample_seed, sampler_run, lead_inbox]`
- L31 deliverables -> `deliverables: [{"kind": "sample", "path": "<sample_record>", "check": "python3 plans/core/jobs/json_checks.py ids <sample_record> /samples --equal <sample_ids_file> && jq -e --arg sampler '<sampler_run>' '.sampler_run==$sampler and (.samples|type==\"array\" and length>=1) and (([.samples[].id]|length)==([.samples[].id]|unique|length)) and (.agree==([.samples[]|select(.recheck==.original)]|length)) and (all(.samples[]; (.original==\"effective\" or .original==\"not-effective\") and (.recheck==\"effective\" or .recheck==\"not-effective\") and (.evidence|type==\"string\" and length>=10) and (.maker_run|type==\"string\" and length>0) and (.original_reviewer|type==\"string\" and length>0 and .!=$sampler) and (if .recheck!=.original then (.dispute.decision|type==\"string\" and length>=5) and (.dispute.decided_by|type==\"string\" and length>0 and .!=$sampler) and (.dispute.standard_id|test(\"^[A-Z][0-9]+$\")) else true end)))' <sample_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -Eq '^[A-Za-z0-9_-]+: ([A-Za-z]+ ){4,}' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]`
- L56 `# REV-SAMPLE — Re-check sample of yes verdicts adjudicate` -> `# REV-SAMPLE — Re-check sample of effective verdicts, disputes decided by non-sampler`
- L58 `Re-check sample of yes verdicts adjudicate. Ready when: done jobs sample. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.` -> `Re-check a seeded sample of effective/not-effective REV-ROW verdicts. Ready when: depends_on REV-ROW instances DONE at sha and sample_ids_file derived from sample_seed (HELD held_on plans/core/jobs/sample_pick.py until the seeded sampler lands). Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Mint refuses unless target_files contains <sample_record> and plans/hq/<lead_inbox>/<instance_id>-submit.md.`
- L60 `Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.` -> `Instance front matter; sampled REV-ROW verdict files at sha; sample_ids_file and sample_seed; injected visual/audio standards (cite standard_id on every disagreement); template/lifecycle. Nothing else needed.`
- L62 `1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)` -> `1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <your run id> on fresh head, commit claimed_by/at before work; refuse if you made or originally reviewed any sampled verdict. (~1 min)`
- L63 `2. sample yes verdicts re-verify adjudicate disagreements evidence. (~7 min)` -> `2. For each id in sample_ids_file order: re-run that instance's deliverable checks at its sha, record original/recheck (effective|not-effective), maker_run, original_reviewer and evidence; send every disagreement to the lead or a third non-maker — never adjudicate your own — and record dispute.decision, dispute.decided_by, dispute.standard_id. (~7 min)`
- L64 `3. Seal final commit, remote readback, one-line inbox note. (~1 min)` -> `3. Seal: python3 plans/core/jobs/jobs.py seal <instance_id> --output <sample_record>; write hq note as '<instance_id>: <five or more words>'; read both files back at the new remote head before reporting. (~1 min)`
- L66 `- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.` -> `- Commit touches exactly target_files, which must contain <sample_record> and the hq note; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.`
- L67 `- agreement rate; disputes decided.` -> `- Deliverable checks exit 0: ids exactly sample_ids_file in seeded order, agree recomputed, unique ids, evidence and maker_run per sample, every disagreement decided by a non-sampler citing a standard_id.`
- L69 trailer `Job-Type:REV-SAMPLE@v2` -> `Job-Type:REV-SAMPLE@v3` (rest of line unchanged)

Planted fakes (run locally, token form; good record = 2 samples, 1 agree, 1 dispute decided by lead citing V6):

| Plant | Expected | Observed |
|---|---|---|
| good record + ids file `a,b` | 0 | 0 |
| `agree: 999` (2 samples) | 1 | 1 |
| `agree: -3` | 1 | 1 |
| duplicated id `a,a` | 1 | 1 |
| disagreement, dispute deleted | 1 | 1 |
| `dispute.decided_by` = sampler | 1 | 1 |
| empty evidence | 1 | 1 |
| `original_reviewer` = sampler | 1 | 1 |
| ids file wrong order `b,a` (json_checks ids) | 1 | 1 |
| hq note `"."` | 1 | 1 (good note exit 0) |

---

## 2. REV-CHECK-ALL v2 → v3

Ravi change lines: (1) re-run validators instead of trusting record —
`check_all.py --config <video_config>` plus every result carries `exit`/`findings`,
`findings>0` only when `repairs` lists minted ids `jobs.py children` confirms.
Implemented literally: seal passes iff check_all exits 0, **or** check_all exits 1 (findings,
not 2/3) and record findings>0 with every repair id confirmed as a child. (2) quote JSON
token `' <validators> '` — with the mint rule that `validators` is filled as a JSON-array
string, so jobs.py plain substitution lands inside shell quotes. (3) standards
[structure, visual, audio], compartment `video`, `default_lane: reviewer`, ready_when every
unit's JSON-CHECK DONE at one head sha pinned at claim, hq note in target_files refusing
`"."`. *(body)* head sha pinned at claim so head cannot move mid-run; `video_config` is a
fill key (next episode runs same type); findings→repairs flow now in a deliverable.

Exact lines:

- L6 `version: 2` -> `version: 3`
- L12 `default_lane: builder` -> `default_lane: reviewer`
- L13 `ready_when: "depends_on JSON-CHECK instance DONE at named head sha"` -> `ready_when: "every unit's JSON-CHECK DONE at one head_sha, pinned at claim; video_config present at head_sha (HELD on JSON-CHECK until its check can pass: check_all.py requires --config, it has no --unit flag)"`
- L16 `filter_tags: [review, reviews, transcript-or-pdf-ready]` -> `filter_tags: [review, reviews]`
- L17 `side_chats: [builder, reviewer]` -> `side_chats: [reviewer]`
- L18 `inputs: ["JSON-CHECK DONE at head sha"]` -> `inputs: ["every unit's JSON-CHECK DONE at head_sha","video_config","validators as JSON-array string"]`
- L19 `output: "validator record every named validator run, failures listed or zero, bound to head sha"` -> `output: "validator record bound to head_sha: every named validator with exit and findings; zero findings, or findings>0 only with repairs listing minted child instance ids"`
- L24 `review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"` -> `review_method: "non-maker re-runs check_all.py --config <video_config> at head_sha; pass only if exit and findings count match the record"`
- L27 `standards_groups: [visual, audio]` -> `standards_groups: [structure, visual, audio]`
- L28 `instance_fill: [objective, source, scope, target_files, target_paths, validator_record, head_sha, validators, lead_inbox]` -> `instance_fill: [objective, source, scope, target_files, target_paths, validator_record, head_sha, validators, video_config, lead_inbox]`
- L29 `compartment: none` -> `compartment: video`
- L31 deliverables -> `deliverables: [{"kind": "validators", "path": "<validator_record>", "check": "jq -e --arg sha '<head_sha>' --argjson v '<validators>' '.head_sha==$sha and (([.results[].name]|sort)==($v|sort)) and (all(.results[]; (.exit|type==\"number\") and (.findings|type==\"number\" and .>=0) and ((.findings==0)==(.exit==0)))) and (.repairs|type==\"array\") and (if ([.results[].findings]|add)>0 then (.repairs|length>0) else true end)' <validator_record> && { python3 plans/core/compartments/check_all.py --config <video_config>; rc=$?; test $rc -eq 0 || { test $rc -eq 1 && jq -e '([.results[].findings]|add)>0 and (.repairs|length>0)' <validator_record> && for id in $(jq -r '.repairs[]' <validator_record>); do python3 plans/core/jobs/jobs.py children <instance_id> | grep -q \"^$id \" || exit 1; done; }; }"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -Eq '^[A-Za-z0-9_-]+: ([A-Za-z]+ ){4,}' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]`
- L58 `Validators to zero. Ready when: checkpoint. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.` -> `Validators to zero over one video. Ready when: every unit's JSON-CHECK DONE at one head_sha and video_config present at that sha. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Mint refuses unless target_files contains <validator_record> and plans/hq/<lead_inbox>/<instance_id>-submit.md, and validators is a JSON-array string.`
- L60 `Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.` -> `Instance front matter; video_config and unit files at head_sha; injected structure/visual/audio standards (S1 S2 S3 core); template/lifecycle. Nothing else needed.`
- L62 `1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)` -> `1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <your run id> on fresh head; pin head_sha in the claim commit — if the head moves, the run is stale and re-pins or HELD. (~1 min)`
- L63 `2. run all validators triage failures mint repair. (~7 min)` -> `2. Run every validator in <validators> at head_sha (compartments: python3 plans/core/compartments/check_all.py --config <video_config>), record exit and findings per validator; on findings>0 mint repair instances as children of <instance_id> and list their ids in repairs — findings triaged into nothing do not seal. (~7 min)`
- L64 `3. Seal final commit, remote readback, one-line inbox note. (~1 min)` -> `3. Seal: python3 plans/core/jobs/jobs.py seal <instance_id> --output <validator_record>; write hq note as '<instance_id>: <five or more words>'; read both files back at the new remote head before reporting. (~1 min)`
- L66 `- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.` -> `- Commit touches exactly target_files, which must contain <validator_record> and the hq note; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.`
- L67 `- validator outputs zero or failures listed.` -> `- Deliverable check re-runs check_all.py --config <video_config>: exit 0 seals; exit 1 seals only with findings>0 in the record and every repairs id confirmed by jobs.py children <instance_id>; exit 2/3 never seals.`
- L69 trailer `Job-Type:REV-CHECK-ALL@v2` -> `Job-Type:REV-CHECK-ALL@v3` (rest of line unchanged)

Planted fakes (jq part run verbatim; check_all/children branches run with stubs emitting
verified exit codes / output format — see HELD note 3):

| Plant | Expected | Observed |
|---|---|---|
| good record, quoted `'["check_all","lint"]'`, zero findings | 0 | 0 |
| names-only record, no exit/findings (r2 plant) | 1 | 1 |
| 49 findings, `repairs: []` (r2 plant) | 1 | 1 |
| 49 findings + `repairs: ["FIX-1"]`, child present | 0 | 0 |
| repair id absent from `children` output | nonzero | 9 (loop) / 1 (seal form) |
| check_all exit 3 (missing units) + findings + repair | 1 | 1 |
| check_all exit 0 / exit 1 + findings + repair child | 0 / 0 | 0 / 0 |
| hq note `"."` | 1 | 1 |

Residual, stated plainly: record findings count is not compared number-for-number against
the re-run's finding lines (check_all prints one JSON line per finding; a count compare
needs a checker mode that does not exist — not invented here). Exit-code agreement plus
`findings==0 iff exit==0` per result is what v3 proves; exact-count proof is a future
checker job if Ravi wants it.

---

## 3. REV-PHONE-WATCH v2 → v3

Ravi change lines: (1) defects array (empty only when pass; each defect timestamp_s/kind/note)
+ real timestamp format. (2) pin live_sha provenance (branch + build sha from UNIT-SCORE
source), re-verify at seal, watcher identity checked against maker_run. (3) role/default_lane
agreement, fail-verdict consumer named (fix instances minted), phone width/caption criteria
as mint tokens. (4) subgroup/filter_tags/Context/review_method cleanup; target_files must
include verdict_file and hq note. *(body)* watch must cover full unit duration
(`duration_watched_s >= unit_duration_s`, defect timestamps inside the unit); defect cites
standard_id so [visual, audio] are consumed; `film_or_system: film` (output gates film
quality); estimate must scale with unit duration — mint rule in Start, numeric fields stay
the 10-minute bucket default and mint re-buckets (check_types requires est ≤ bucket,
kill = 2× bucket).

Exact lines:

- L5 `subgroup: readiness` -> `subgroup: playback`
- L6 `version: 2` -> `version: 3`
- L12 `default_lane: builder` -> `default_lane: reviewer`
- L13 `ready_when: "depends_on UNIT-SCORE instance DONE at sha; watcher is not maker"` -> `ready_when: "depends_on UNIT-SCORE instance DONE at sha; live_sha pinned from UNIT-SCORE source build on live_branch; watcher_run != maker_run; phone_width_px, min_caption_px and unit_duration_s minted"`
- L15 `do_not_pick_when: "held_on input missing, frozen span, maker would review own work"` -> `do_not_pick_when: "held_on input missing, frozen span, watcher_run == maker_run, live_branch head != live_sha"`
- L16 `filter_tags: [review, reviews, transcript-or-pdf-ready]` -> `filter_tags: [review, reviews]`
- L17 `side_chats: [builder, reviewer]` -> `side_chats: [reviewer]`
- L18 `inputs: ["UNIT-SCORE DONE at sha"]` -> `inputs: ["UNIT-SCORE DONE at sha","live_branch + live_sha build pin","phone_width_px, min_caption_px, unit_duration_s"]`
- L19 `output: "verdict file with live sha, verdict and timestamp"` -> `output: "verdict file: live_sha, watcher_run/maker_run, verdict, ISO timestamp, phone width, caption size, watched duration, defects[] (empty only on pass), repairs[] on fail"`
- L24 `review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"` -> `review_method: "non-maker re-runs deliverable checks and spot-watches each defect timestamp_s at phone width; pass only if verdict and defects reproduce"`
- L25 `film_or_system: system` -> `film_or_system: film`
- L28 `instance_fill: [objective, source, scope, target_files, target_paths, verdict_file, live_sha, lead_inbox]` -> `instance_fill: [objective, source, scope, target_files, target_paths, verdict_file, live_sha, live_branch, watcher_run, maker_run, phone_width_px, min_caption_px, unit_duration_s, lead_inbox]`
- L31 deliverables -> `deliverables: [{"kind": "verdict", "path": "<verdict_file>", "check": "jq -e --arg sha '<live_sha>' --arg watcher '<watcher_run>' --arg maker '<maker_run>' --argjson width <phone_width_px> --argjson cap <min_caption_px> --argjson dur <unit_duration_s> '.live_sha==$sha and .watcher_run==$watcher and .maker_run==$maker and $watcher!=$maker and (.verdict==\"pass\" or .verdict==\"fail\") and (.timestamp|test(\"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(Z|[+-][0-9]{2}:[0-9]{2})$\")) and (.phone_width_px==$width) and (.caption_min_px|type==\"number\") and (if .verdict==\"pass\" then .caption_min_px>=$cap else true end) and (.duration_watched_s>=$dur) and (.defects|type==\"array\") and (if .verdict==\"pass\" then (.defects|length)==0 else (.defects|length)>0 and (.repairs|type==\"array\" and length>0) end) and (all(.defects[]; (.timestamp_s|type==\"number\" and .>=0 and .<=$dur) and (.kind|type==\"string\" and length>0) and (.note|type==\"string\" and length>=10) and (.standard_id|test(\"^[A-Z][0-9]+$\"))))' <verdict_file> && { jq -e '.verdict==\"pass\"' <verdict_file> >/dev/null || for id in $(jq -r '.repairs[]' <verdict_file>); do python3 plans/core/jobs/jobs.py children <instance_id> | grep -q \"^$id \" || exit 1; done; }"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -Eq '^[A-Za-z0-9_-]+: ([A-Za-z]+ ){4,}' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]`
- L58 `Phone watch proof. Ready when: unit playable. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.` -> `Phone watch proof. Ready when: UNIT-SCORE DONE at sha and live_sha pinned from its source build on live_branch. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Mint refuses unless target_files contains <verdict_file> and plans/hq/<lead_inbox>/<instance_id>-submit.md, and sets estimated_minutes = ceil(unit_duration_s/60)+3 re-bucketed to 5/10/20/30/60 with kill_at_minutes = 2x bucket (unit over 57 min: HELD, split the watch).`
- L60 `Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.` -> `Instance front matter; playable build at live_sha on live_branch; injected visual/audio standards (cite standard_id per defect; legibility and caption criteria are the minted phone_width_px/min_caption_px tokens); template/lifecycle. Nothing else needed.`
- L62 `1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)` -> `1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <watcher_run> on fresh head; refuse if watcher_run == maker_run or live_branch head != live_sha. (~1 min)`
- L63 `2. watch phone size legibility audio feel captions. (~7 min)` -> `2. Watch the whole unit at phone_width_px: legibility, caption size (record caption_min_px), audio feel; record duration_watched_s and every defect as {timestamp_s, kind, note, standard_id}; on fail mint fix instances as children of <instance_id> and list them in repairs — a fail with no routed fix does not seal. (~unit_duration_s + 2 min)`
- L64 `3. Seal final commit, remote readback, one-line inbox note. (~1 min)` -> `3. Re-verify live_branch head still equals live_sha (moved head: HELD, verdict is stale); seal: python3 plans/core/jobs/jobs.py seal <instance_id> --output <verdict_file>; write hq note as '<instance_id>: <five or more words>'; read both files back at the new remote head before reporting. (~1 min)`
- L66 `- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.` -> `- Commit touches exactly target_files, which must contain <verdict_file> and the hq note; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.`
- L67 `- verdict with timestamps defects.` -> `- Deliverable check exits 0: live_sha/watcher/maker pinned and distinct, ISO timestamp, phone width and caption criteria met on pass, full duration watched, defects empty only on pass and each defect timestamped inside the unit, fail repairs confirmed by jobs.py children <instance_id>.`
- L69 trailer `Job-Type:REV-PHONE-WATCH@v2` -> `Job-Type:REV-PHONE-WATCH@v3` (rest of line unchanged)

Planted fakes (run locally, token form width 390 / cap 12 / dur 120):

| Plant | Expected | Observed |
|---|---|---|
| good pass record | 0 | 0 |
| `timestamp: "x"` (r2 plant) | 1 | 1 |
| pass with a defect recorded | 1 | 1 |
| `watcher_run` = maker | 1 | 1 |
| `duration_watched_s: 10` of 120 | 1 | 1 |
| fail with no defects/repairs | 1 | 1 |
| `phone_width_px: 1920` (desktop watch) | 1 | 1 |
| pass with `caption_min_px: 8` < 12 | 1 | 1 |
| fail + defect + repair child present | 0 | 0 |
| fail + repair id absent from `children` | 1 | 1 |
| hq note `"x"` / `"."` | 1 | 1 |

---

## Summary for parent

- 10/10 Ravi change lines addressed with exact current -> replacement lines; v3 for all three.
- REV-SAMPLE minting HELD on missing seeded sampler (`sample_pick.py` does not exist — mint
  that checker job first; ids-file half works today via verified `json_checks.py ids`).
- REV-CHECK-ALL seals only on check_all exit 0, or exit 1 + findings + children-confirmed
  repairs; exact findings-count compare needs a checker mode that does not exist (stated,
  not invented). Producer JSON-CHECK `--unit` defect named as the HELD dependency.
- REV-PHONE-WATCH pass-with-defects, `timestamp:"x"`, watcher=maker, short watch, desktop
  width and small captions all refuse (observed exit 1); fail must route to minted fix children.
- All jq/grep checks run verbatim locally; `children`/`check_all` branches tested with stubs
  emitting verified formats/exit codes. No git commits, no catalog edits.
# Queue O6 partition Delivery — next-version fix pack (no catalog edits, no commits)

Sources read whole: `src/types/{LIVE-PROMOTE,RUNTIME-TRIM,FINAL-CAPTURE,PUBLISH-PACK}.md`
(v2/v2/v3/v4) and matching `src/reviews/{LIVE-PROMOTE-ravi-r2,RUNTIME-TRIM-ravi-r2,FINAL-CAPTURE-ravi-r3,PUBLISH-PACK-ravi-r3}.md`.
Ravi `change:` lines total 14 (4+4+3+3); every one is mapped below. Next versions:
LIVE-PROMOTE v3, RUNTIME-TRIM v3, FINAL-CAPTURE v4, PUBLISH-PACK v5 (bump `version:` and
the §5 trailer `Job-Type:<ID>@vN` in each; not repeated per line).

Stale-review warning (verified against src, not the review text): FINAL-CAPTURE v3 and
PUBLISH-PACK v4 in src already differ from what r3 describes — `side_chats: [builder]`
(not `[builder, reviewer]`), FINAL deliverables already call `asset_checks.py`
duration/dims/content/loudness/streams/record-sha-full/record-eq/note, PUBLISH note
already calls `asset_checks.py note`. Fixes below are against src current lines, and
credit those as landed; do not re-apply r3's description of the old deliverables.
LIVE-PROMOTE/RUNTIME-TRIM src matches r2 exactly (still jq/grep/du self-assertion).

## Checker existence — verified locally, nothing invented

| Checker | Existence verified | Modes verified (local `--help`/source) | Exits |
|---|---|---|---|
| `plans/core/jobs/asset_checks.py` | In `queueO6/tree.json` at `section-zero/jobs/plans/core/jobs/asset_checks.py` (head `35aa5fb8…`); local copy `~/workspace/queueM/tools/asset_checks.py` (51,228 B) run | `duration dims(--exact in code, not --help) content loudness streams record-sha-full record-eq note record-values provenance signal ssim aspect motion` + others listed in help. **No** live/fetch, manifest/pack, credits, description, licence-files, preload, budget, quality, registry mode (grep counts 0 for manifest/credits/description/pack/registry/preload/budget/live) | 0 proven · 3 refused · 2 usage |
| `plans/core/jobs/instance_checks.py` | In tree at `section-zero/jobs/plans/core/jobs/instance_checks.py`; local `~/workspace/queueO6/tools/instance_checks.py` run | `close PARENT --expect-types T,…`, `missing`, `sha-match`, `approval`, `one-open INSTANCE --key …`, `not-maker` | 0 ok · 1 finding · 2 usage |
| `plans/core/jobs/container_checks.py` | In tree; local `~/workspace/queueO4/tools/container_checks.py` `--help` run | `empty-play` loads a **local** tree through the player; it does not fetch a live URL. Not used as live proof below | 0/1/2 |
| `plans/context/live_promote.py` | In tree at `section-zero/jobs/plans/context/live_promote.py`; only a stale local clone read | `check <manifest.json>` gate; header states curated per-change commit, **no merge/rebase/cherry-pick/fast-forward**, tool never pushes. Video-specific context tool, not a core checker — cited only to forbid asserting a fast-forward mechanism | 2 refusal (per header) |
| `jq`, `grep`, `du`, `test`, `curl`, `sha256sum`, `git` | Run locally (planted table) | shell primitives only | per tool |
| Standards keys `budget_bytes`, S6 licence key, dims/loudness token keys | **Not verified**: no `STANDARDS.draft.json` copy in queueO6/queueM locally; tree lists `section-zero/jobs/plans/context/STANDARDS.draft.json` but contents not fetched (GitHub budget). `RUNTIME_BUDGET.md` (stale clone) is a duration cap, not bytes — do not conflate | — | HELD/STOP at mint until key read at head |
| Child types CAPTURE-UNIT / CAPTURE-JOIN, clone-voice swap type, credits script, capture tool | **Do not exist** in tree delivery dir (only the 4 types here); no credits/capture script found in tree search | — | HELD catalog/tool gap |

Rule applied throughout: where no verified mode exists, the replacement either composes
verified shell primitives against a schema/interface pinned in the type, or says
`HELD held_on <exact missing checker/standard/tool>` and forbids minting. No proposed
mode is written as if it exists.

## Planted fakes actually run locally (2026-12-15, /tmp/deliveryO6)

| Planted fake | Current check | Exit (run) | Expected after fix |
|---|---|---|---|
| LIVE record `{"live_sha":"abc123","player_plays":true,"note":"never opened player"}` vs reviewed `abc123` | jq live_sha/player_plays | **0 (passes — defect)** | 1: served-sha fetch ≠ reviewed / no sha endpoint → HELD, never seal |
| hq note `x` | `grep -q '[^[:space:]]'` | **0 (passes — defect)** | 3: `asset_checks.py note … --instance <id> --require result` (run: `x`→3, good note→0) |
| TRIM empty `runtime_dir`, budget 1000 | `test $(du -sb …) -le 1000` (size 0) | **0 (passes — defect)** | 1: completeness loop finds referenced assets missing |
| TRIM missing `runtime_dir` | same du/test | **2 shell error (defect)** | 1 clean: `test -d` short-circuits first |
| TRIM quality record `x` | grep non-space | **0 (passes — defect)** | 1: jq schema/threshold refuses |
| PUBLISH ghost manifest `NOPE.bin` + 64-hex shas + licence `[a,b,c,d]` + credits `["x"]` | current manifest jq | **0 (passes — defect)** | 1: existence+sha256 recompute loop refuses; credits coverage HELD until found-asset source pinned |
| FINAL record as JSON `{"capture_sha256":"aaa…64","live_sha":"abc","voice_mode":"clone"}` | `asset_checks.py record-sha-full` / `record-eq` | **3 / 3 — even a good JSON record refuses**: `_vals()` parses `key: value` lines only (source read). Current type never pins record format, so a correct capture can be unsealable | 0 for good `key: value` record (run: sha-full good→0, fake sha→3; record-eq kv→0); format pinned in fix F2 |
| FINAL fake `cap.mp4` = `hello` | `duration --min 100 --max 100`, `dims --exact` | 3 / 3 (refuses — landed) | 3 (unchanged) |
| FINAL composite, no children | `instance_checks.py close FINAL-1 --expect-types CAPTURE-UNIT,CAPTURE-JOIN` (empty inst dir) | 1 `no children` (verified mode) | 1 until real children DONE; 0 only when close passes |
| Invented mode probe | `asset_checks.py bogus-mode x` | 2 usage | n/a — proof modes must be verified, not named |

---

## 1. LIVE-PROMOTE v2 → v3 (Ravi r2, 4 change lines)

### L1 — change: deliverable 1 reads live state, not maker's record; fetch evidence recorded
Current:
```
deliverables: [{"kind": "live_sha", "path": "<record_file>", "check": "jq -e --arg sha <reviewed_sha> '.live_sha==$sha and .player_plays==true' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
output: "live sha equals reviewed sha; player plays proof recorded"
```
Replacement (no live-fetch checker mode exists — composed from `curl`/`test` +
verified `record-eq`/`note`; record is `key: value` lines, the format `_vals()` reads):
```
output: "served live sha fetched from <live_sha_url> equals reviewed_sha; fetch evidence recorded; REV-PHONE-WATCH owns player watching"
deliverables: [{"kind": "live_served_sha", "path": "<record_file>", "check": "test \"$(curl -fsS <live_sha_url> | tr -d '[:space:]')\" = \"<reviewed_sha>\" && python3 plans/core/jobs/asset_checks.py record-eq <record_file> --equal 'live_sha=<reviewed_sha>;live_url=<live_url>;fetched_sha=<reviewed_sha>' && grep -Eq '^fetched_at: [0-9]{4}-[0-9]{2}-[0-9]{2}T' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
```
Plus §4 current `- live link plays; sha matches reviewed.` →
`- Served sha fetched live equals reviewed_sha (deliverable check re-run by reviewer); player_plays self-assertion is not evidence and the field is deleted. If the live build serves no sha endpoint, HELD held_on live_sha_url — do not substitute the record.`
Planted: correct record + unserved/different build → curl comparison exit 1 (today exit 0, run above).

### L2 — change: promote mechanism named as tokens; compartment video
Current:
```
compartment: unit
instance_fill: [objective, source, scope, target_files, target_paths, record_file, reviewed_sha, lead_inbox]
2. promote fragment live link check player proof. (~6 min)
```
Replacement:
```
compartment: video
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, record_file, reviewed_sha, reviewed_sha_source, source_ref, live_ref, live_url, live_sha_url, promote_tool, rollback_ref, lead_inbox]
2. Promote <source_ref> to <live_ref> only via <promote_tool> named at mint (test -x at claim; absent = HELD held_on promote_tool). No mechanism is assumed: fast-forward, merge or curated-commit is whatever <promote_tool> enforces and its refusal is final. On served-sha proof failure, restore <rollback_ref> via the same tool and seal BLOCKED; never hand-edit the live ref. (~6 min)
```
Note: do **not** write "fast-forward only" — the only promote tool found
(`plans/context/live_promote.py`, stale clone) explicitly forbids fast-forward.
§3 step 1 current `1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)` →
`1. Claim: python3 plans/core/jobs/instance_checks.py one-open <instance_id> --key scope.video must exit 0 (no other live/finished promote for this video), then claimed_by/at commit pinning reviewed_sha + live_ref before work; a second claim for a different sha is HELD, not raced. (~1 min)`
§3 step 3 current `3. Seal final commit, remote readback, one-line inbox note. (~1 min)` →
`3. Fetch <live_sha_url> + <live_url> (HTTP 200), write fetch evidence to <record_file>, run deliverable checks, seal, read back the live ref (git ls-remote origin <live_ref> equals reviewed_sha), inbox note. Reading back only the job commit is not proof. (~1 min)`

### L3 — change: reviewed_sha provenance; REV-PHONE-WATCH downstream
Current:
```
ready_when: "depends_on UNIT-FINAL100 instance DONE at sha"
inputs: ["UNIT-FINAL100 DONE at sha"]
```
Replacement:
```
ready_when: "UNIT-FINAL100 DONE for every unit in scope; reviewed_sha copied at mint from that instance's approval log entry named in reviewed_sha_source (file + field/line), never typed by the maker; source_ref/live_ref/live_url/live_sha_url/promote_tool/rollback_ref all resolved; HELD held_on the first missing one"
inputs: ["UNIT-FINAL100 DONE at sha (approval log supplies reviewed_sha)", "promote_tool + live_ref/live_sha_url tokens"]
```
Plus §2 add sentence: `Downstream consumer: REV-PHONE-WATCH watches the live sha this type sets; record_file live_sha is its input, so promote/watch disagreement is a defect in this job's record.`

### L4 — change: structure standards; subgroup/filter/Context/review cleanup; target_files
Current:
```
subgroup: readiness
filter_tags: [delivery, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
standards_groups: [visual, audio]
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 1. Start
Promote to live player. Ready when: unit reviewed. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
```
Replacement:
```
subgroup: delivery
filter_tags: [delivery, builder]
side_chats: [builder]
standards_groups: [visual, audio, structure]
review_method: "non-maker re-fetches <live_sha_url> and <live_url>, compares served sha to reviewed_sha and to record_file fetched_sha/fetched_at, checks reviewed_sha_source approval entry; any mismatch rejects"
Instance front matter; UNIT-FINAL100 approval entry at reviewed_sha_source; standards groups [visual, audio, structure] injected whole (structure carries live-proof criteria; missing live-proof key = STOP at mint); template/lifecycle.
Promote the reviewed build to the live ref and prove the served sha. Ready when: ready_when above. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. target_files at mint must include <record_file> and the hq note; the promoted ref move itself is proven by ls-remote + served sha, not by target_files.
```
Also add missing template fields present in FINAL/PUBLISH but absent here, after `reviewer_writer: Ravi`:
`hadi_verdict: false` / `maker_run: ""` / `held_since: ""` / `held_minutes: 0`.

---

## 2. RUNTIME-TRIM v2 → v3 (Ravi r2, 4 change lines)

### R1 — change: budget_bytes standard id/key + measured_size_before; ready recomputable, not HELD forever by accident
Current:
```
ready_when: "depends_on LIVE-PROMOTE DONE at sha and measured size over budget_bytes standard; HELD if no budget standard"
inputs: ["LIVE-PROMOTE DONE at sha","budget_bytes standard"]
instance_fill: [objective, source, scope, target_files, target_paths, runtime_dir, budget_bytes, quality_record, lead_inbox]
Trim runtime/size budget. Ready when: pack over budget. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
```
Replacement (budget standard **not verified locally** — honest HELD, with the exact
unblock named; a type file cannot invent a standard value):
```
ready_when: "LIVE-PROMOTE DONE at live_sha; structure standard <budget_standard_id> exists at mint and budget_bytes is copied from its key (missing key = HELD held_on budget_bytes standard, a standards job must add it — the maker never invents the number); measured_size_before recorded at mint by du -sb <runtime_dir> | cut -f1 on the committed tree at live_sha and measured_size_before > budget_bytes (otherwise not ready: nothing to trim)"
inputs: ["LIVE-PROMOTE DONE at live_sha (produces runtime_dir + referenced_assets_file)", "structure standard budget_bytes via <budget_standard_id>"]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, runtime_dir, referenced_assets_file, preload_file, budget_standard_id, budget_bytes, measured_size_before, min_frame_w, min_frame_h, lufs_min, lufs_max, tp_max, quality_record, lead_inbox]
Trim runtime/size budget. Ready when: measured_size_before (du -sb, above) exceeds the standard budget_bytes. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
```

### R2 — change: completeness proof; missing dir refuses cleanly
Current deliverable 1 (inside the one-line `deliverables:`):
```
{"kind": "size", "path": "<runtime_dir>", "check": "test $(du -sb <runtime_dir> | cut -f1) -le <budget_bytes>"}
```
Replacement:
```
{"kind": "size_and_completeness", "path": "<runtime_dir>", "check": "test -d <runtime_dir> && test -s <referenced_assets_file> && while IFS= read -r f; do test -f \"<runtime_dir>/$f\" || exit 1; done < <referenced_assets_file> && while IFS= read -r f; do test -f \"<runtime_dir>/$f\" || exit 1; done < <preload_file> && test \"$(du -sb <runtime_dir> | cut -f1)\" -le <budget_bytes>"}
```
`referenced_assets_file`/`preload_file`: one runtime-relative path per line, generated at
mint from the live JSON at live_sha (producer named in R1 inputs; if LIVE-PROMOTE does
not produce them, HELD held_on referenced_assets_file — do not hand-list).
Planteds: empty dir → completeness exit 1 (today 0); missing dir → `test -d` exit 1 (today 2).

### R3 — change: quality record schema + threshold, jq-verified (replaces grep)
Current:
```
{"kind": "quality", "path": "<quality_record>", "check": "grep -q '[^[:space:]]' <quality_record>"}
{"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}
output: "trimmed size at or under budget; quality record complete"
```
Replacement (schema pinned here; floors are mint tokens from visual V8 / audio A4 —
missing standard key = STOP at mint; per-asset real-file proof in step 2 via verified
`asset_checks.py dims/loudness`, since jq alone only reads the record):
```
output: "trimmed size at or under budget with every referenced asset present; per-asset quality at/above floors"
{"kind": "quality", "path": "<quality_record>", "check": "jq -e --argjson w <min_frame_w> --argjson h <min_frame_h> --argjson lo <lufs_min> --argjson hi <lufs_max> --argjson tp <tp_max> '(.assets|length>0) and all(.assets[]; (.path|type==\"string\" and length>0) and (.bytes_before>0) and (.bytes_after>0) and (.bytes_after<=.bytes_before) and ((.width==null and .height==null) or (.width>=$w and .height>=$h)) and ((.lufs==null) or (.lufs>=$lo and .lufs<=$hi and .true_peak<=$tp)))' <quality_record>"}
{"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}
```
Quality record schema (add to §4): `{assets:[{path,bytes_before,bytes_after,width,height,lufs,true_peak}]}`,
one entry per trimmed asset, `width/height` null only for non-visual, `lufs/true_peak`
null only for non-audio; an entry with all four null refuses in review.
Planted: `x` → jq exit 1 (today grep exit 0); "quality destroyed" prose → jq exit 1.

### R4 — change: target_files, drop ARC/transcript context, post-trim play/re-promote proof
Current:
```
subgroup: readiness
filter_tags: [delivery, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
standards_groups: [visual, audio]
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. trim assets preload order size budget recheck quality. (~6 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- size under budget; quality check pass.
```
Replacement:
```
subgroup: delivery
filter_tags: [delivery, builder]
side_chats: [builder]
standards_groups: [visual, audio, structure]
review_method: "non-maker re-runs size/completeness/quality checks on the committed tree at seal sha, spot-checks 5 quality_record entries against real files with asset_checks.py dims/loudness, confirms post-trim live sha proof; any mismatch rejects"
Instance front matter; LIVE-PROMOTE record at live_sha; referenced_assets_file/preload_file; standards groups [visual, audio, structure] injected whole; template/lifecycle.
1. Claim: instance_checks.py one-open <instance_id> --key scope.video exit 0, then claimed_by/at commit before work. target_files at mint must include every file to be trimmed, <quality_record> and the hq note; trimming a file outside target_files refuses. (~1 min)
2. Trim only by re-encode or preload-defer; never delete or rename a referenced asset, never go below min_frame_w/min_frame_h or outside lufs/true-peak floors. Per trimmed visual asset run asset_checks.py dims --min-w <min_frame_w> --min-h <min_frame_h>, per trimmed audio asset asset_checks.py loudness --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max>; write quality_record from those runs. Asset count is bounded by target_files; if it cannot fit the bucket, HELD for split, do not rush. (~6 min)
3. Re-promote/re-prove live exactly as LIVE-PROMOTE deliverable 1 (served sha fetch equals the new live sha recorded in quality_record live_sha_after), run all checks on the committed tree, seal, readback, note. Trimming without restoring the live proof seals BLOCKED. (~1 min)
- Commit touches exactly target_files (+may_create_paths CREATE only); binary asset scope is target_files, target_paths JSON boilerplate does not apply.
- Size/completeness/quality checks pass; post-trim served live sha proof recorded.
```
Deps sentence to add in §2: `Downstream FINAL-CAPTURE/PUBLISH-PACK must name RUNTIME-TRIM DONE (or an explicit no-trim decision) in ready_when — see F/P fixes; a trimmed pack nobody captures is unproven.`
Add template fields after `reviewer_writer: Ravi`: `hadi_verdict: false` / `maker_run: ""` / `held_since: ""` / `held_minutes: 0`.

---

## 3. FINAL-CAPTURE v3 → v4 (Ravi r3, 3 change lines)

Landed already in src (credit, keep): composite kind, swap gap named, standards
[visual,audio,structure], MP4 outside jobs branch, asset_checks duration/dims--exact/
content/loudness/streams/record-sha-full/record-eq/note deliverables, hadi_verdict true.
Defects remaining in src: `children: []`, duplicated §1 paragraph, record format
unpinned (JSON record refuses — planted above), duration exact-equality with no
tolerance, `voice_mode` token can be filled non-clone, generic review_method,
side_chats already `[builder]` (r3 stale), capture tool unnamed, no Hadi final-run ref.

### F1 — change 1: declare children or name gaps; never mint with children []
Current:
```
children: []
ready_when: "every UNIT-FINAL100 DONE and LIVE-PROMOTE DONE at live_sha and clone-voice swap DONE (swap type is a named catalog gap until written)"
```
Replacement (child types do not exist in tree — proposed ids marked gap, HELD):
```
children: [CAPTURE-UNIT, CAPTURE-JOIN]  # CATALOG GAP: neither type exists yet; HELD, do not mint until both are written and reviewed, each with its own bucket
ready_when: "every UNIT-FINAL100 DONE and LIVE-PROMOTE DONE at live_sha and RUNTIME-TRIM DONE or explicit no-trim decision recorded and clone-voice swap DONE (swap type is a named catalog gap until written) and CAPTURE-UNIT + CAPTURE-JOIN types exist and Hadi final-run call recorded in hadi_final_run_ref (message id); HELD held_on the first missing one"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it, children types CAPTURE-UNIT/CAPTURE-JOIN not yet in catalog"
```
§1 duplicated paragraph: delete the first copy
`Capture final MP4 from live build (composite). Ready when: … Composite: closes only when last child checked.`
keep the second, ending `…only record committed.` and append:
`Close proof: python3 plans/core/jobs/instance_checks.py close <instance_id> --expect-types CAPTURE-UNIT,CAPTURE-JOIN must exit 0 (verified mode; no children = exit 1, run).`
§3 step 1 current `1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve placeholders, target_files includes hq note. (~1 min)` →
`1. Claim: instance_checks.py one-open <instance_id> --key scope.video exit 0, claimed_by/at commit, resolve placeholders; target_files includes <capture_record> and hq note (MP4 itself stays at storage_location outside the jobs branch); mint one CAPTURE-UNIT child per unit at live_sha plus one CAPTURE-JOIN child, parent_instance = this instance. (~1 min own)`

### F2 — change 2: record binds to reality (mostly landed; pin format, tolerance, clone)
Current deliverables (full line in src) use
`duration <capture_file> --min <total_s> --max <total_s>`, `dims … --exact`,
`content … --samples 8`, `loudness …`, `streams … --video 1 --audio 1 --other 0`,
`record-sha-full <capture_record> capture_sha256 <capture_file>`,
`record-eq <capture_record> --equal 'live_sha=<live_sha>;voice_mode=<voice_mode>'`, note mode.
Replacement changes only the three holes, rest verbatim:
```
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, capture_file, capture_record, capture_tool, live_sha, storage_location, total_s, total_min_s, total_max_s, frame_w, frame_h, image_min_std, lufs_min, lufs_max, tp_max, hadi_final_run_ref, lead_inbox]
```
(remove `voice_mode` fill; add `capture_tool, total_min_s, total_max_s, hadi_final_run_ref`)
```
check capture: "python3 plans/core/jobs/asset_checks.py duration <capture_file> --min <total_min_s> --max <total_max_s> && …dims/content/loudness/streams unchanged…"
check record: "python3 plans/core/jobs/asset_checks.py record-sha-full <capture_record> capture_sha256 <capture_file> && python3 plans/core/jobs/asset_checks.py record-eq <capture_record> --equal 'live_sha=<live_sha>;voice_mode=clone;hadi_ref=<hadi_final_run_ref>'"
```
Plus §4 add: `capture_record is key: value lines (capture_sha256/live_sha/voice_mode/hadi_ref/storage_location), never JSON — asset_checks record modes parse key: value only and a JSON record refuses exit 3 (planted). total_min_s/total_max_s = JSON-computed total_s ± tolerance from structure standard at mint; missing tolerance key = STOP. frame_w/frame_h/image_min_std/lufs_*/tp_max copied from visual/audio standards at mint; missing key = STOP, never maker-chosen.`
§3 step 2 current `2. Per-unit capture children at live_sha plus join child; MP4 stored at storage_location outside jobs branch, record committed; duration vs JSON-computed total, dims exact, content samples, loudness tokens. (~8 min own)` →
`2. Children capture via <capture_tool> named at mint (test -x at claim; absent = HELD held_on capture_tool; interface: <capture_tool> <live_url_or_ref> <capture_file>), join child concatenates in unit order; MP4 at storage_location, record committed; duration within total_min_s..total_max_s, dims exact, content samples, loudness tokens. Own-work 8 min excludes child buckets. (~8 min own)`
Planteds: 1 s/2×2/invented-hash record → duration/dims/record-sha-full exit 3 (fake-file runs above); voice_mode=tts record → record-eq exit 3.

### F3 — change 3: review_method, Hadi call, target_files, side_chats
Current:
```
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
side_chats: [builder]
inputs: ["LIVE-PROMOTE DONE at sha"]
```
Replacement:
```
review_method: "non-maker plays capture vs live at sampled timestamps (start, each unit boundary, end), re-runs all deliverable checks against the MP4 at storage_location, verifies instance_checks close exit 0 and hadi_final_run_ref; any mismatch rejects"
side_chats: [builder]  (already correct in src; r3 text stale — no change)
inputs: ["UNIT-FINAL100 DONE every unit", "LIVE-PROMOTE DONE at live_sha", "RUNTIME-TRIM DONE or no-trim decision", "clone-voice swap DONE (catalog gap)", "Hadi final-run call hadi_final_run_ref"]
```
§3 step 3 current `3. Run checks, seal, readback, note; review plays capture vs live at sampled timestamps. (~1 min)` →
`3. Run checks + instance_checks close, seal, read back <capture_record> at remote head and re-verify capture_sha256 against storage_location bytes, note. (~1 min own)`

---

## 4. PUBLISH-PACK v4 → v5 (Ravi r3, 3 change lines)

Landed already in src: ready_when chain + Hadi decision message id, hadi_verdict true,
subgroup delivery, standards [structure,audio,visual], no-upload refusal, note mode,
side_chats `[builder]` (r3 stale). Remaining: ghost manifest passes (run exit 0),
DESCRIPTION/licences/credits are prose only, script/config unnamed, S6 unverified.

### P1 — change 1: pack check binds manifest to real files (ghost must refuse)
Current:
```
deliverables: [{"kind": "manifest", "path": "<manifest_file>", "check": "jq -e '(.files|length>0 and all(.[];(.sha256|test(\"^[0-9a-f]{64}$\")))) and (.licence_files|length==4) and (.capture_sha256==\"<capture_sha256>\") and (.credits|length>0)' <manifest_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, manifest_file, capture_sha256, lead_inbox]
```
Replacement (no pack/manifest checker mode exists — composed from jq/sha256sum/test/grep
against a schema pinned here; credits-coverage sub-check HELD, see P2):
```
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, manifest_file, description_file, credits_file, registry_file, credits_script, video_config, live_link, licence_line, capture_sha256, pack_branch, licence_standard_id, lead_inbox]
deliverables: [{"kind": "manifest", "path": "<manifest_file>", "check": "jq -e --arg cap <capture_sha256> '(.files|length>0 and all(.[];(.path|type==\"string\" and length>0) and (.sha256|test(\"^[0-9a-f]{64}$\")))) and (.licence_files|length==4) and (.capture_sha256==$cap) and (.credits|length>0)' <manifest_file> && jq -r '.files[] | \"\\(.sha256)  \\(.path)\"' <manifest_file> | sha256sum -c - && jq -r '.licence_files[]' <manifest_file> | while IFS= read -r f; do test -s \"$f\" || exit 1; done"}, {"kind": "description", "path": "<description_file>", "check": "grep -Fq '<live_link>' <description_file> && grep -Fq '<licence_line>' <description_file> && grep -Fq '<capture_sha256>' <description_file>"}, {"kind": "credits", "path": "<credits_file>", "check": "jq -e 'type==\"array\" and length>0 and all(.[];type==\"string\" and length>0)' <credits_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
```
Schema pinned in §4 (add): `manifest {files:[{path,sha256}], licence_files:[4 root paths], capture_sha256, credits:[asset_id…]}; credits_file is a JSON array of asset_id strings; every files[] path exists at pack_branch with recomputed sha256 (sha256sum -c), licence files non-empty, DESCRIPTION contains live_link + licence_line + capture_sha256 exactly. No missing/extra vs registry+pack list: HELD until the pack-list source is named at mint (pack_list_file token) — until then output must not claim "no missing or extra".`
Current `output: "publish pack manifest lists every file with sha256; no missing or extra"` →
`output: "publish pack manifest lists every file with recomputed sha256, four non-empty licence files, DESCRIPTION with live link/licence line/capture sha256, credits file; no-missing-or-extra claimed only when pack_list_file check is un-HELD"`
Planted: ghost manifest NOPE.bin → `sha256sum -c` exit 1 (today jq exit 0, run above).

### P2 — change 2: DESCRIPTION/credits/manifest deliverables in target_files; name script/config; readback branch+command
Current:
```
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve placeholders, target_files includes hq note. (~1 min)
2. Generate credits from registry by script (every found asset S4/S5), write DESCRIPTION from per-video config with live link, licence line and capture sha256, verify four root licence files non-empty; no upload/post/send anywhere. (~6 min)
3. Run checks, seal, readback, note. (~1 min)
```
Replacement:
```
1. Claim: instance_checks.py one-open <instance_id> --key scope.video exit 0; verify captured sha == live sha from FINAL-CAPTURE/LIVE-PROMOTE records before work (mismatch = HELD); claimed_by/at commit; target_files includes <manifest_file>, <description_file>, <credits_file> and hq note. (~1 min)
2. Run <credits_script> <registry_file> <credits_file> (script named at mint, test -x at claim; absent = HELD held_on credits_script — no credits script exists in tree today). Credits must cover every found registry asset (S4/S5): coverage check is HELD held_on found-asset marker until the registry field/key that marks a found asset is named at mint; do not claim coverage from credits length>0. Write DESCRIPTION from <video_config> (named at mint; live_link/licence_line copied from it, never hand-typed) with capture sha256; verify four root licence files non-empty; no upload/post/send anywhere. (~6 min)
3. Run checks, seal, readback: git ls-remote origin <pack_branch> equals seal sha and manifest/description/credits read back at that head; note. (~1 min)
```

### P3 — change 3: S6 keyed missing=STOP; inputs all producers; side_chats
Current:
```
inputs: ["FINAL-CAPTURE DONE at sha"]
side_chats: [builder]
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
```
Replacement:
```
inputs: ["FINAL-CAPTURE DONE at sha (capture_sha256)", "LIVE-PROMOTE DONE live sha == captured sha", "UNIT-FINAL100 DONE every unit", "RUNTIME-TRIM DONE or no-trim decision", "ASSET-REGISTER registry at sha (credits source)", "Hadi publish decision by message id"]
side_chats: [builder]  (already correct in src; r3 text stale — no change)
review_method: "non-maker re-runs manifest sha256sum/licence/DESCRIPTION checks at pack_branch head, confirms capture_sha256 equals FINAL-CAPTURE record and live sha, checks no upload/post/send occurred; any mismatch rejects"
```
§2 append: `Structure S6 repo-licence standard must be keyed as <licence_standard_id> in standards at mint, licence_line copied from it; S6 key absent/unreadable = STOP/HELD held_on S6 licence standard (key not verified locally in this pack). Audio A4/A1 and visual V8/V11 bind the referenced capture via FINAL-CAPTURE checks; this type re-verifies capture_sha256 identity only and must not re-assert loudness/dims.`

---

## Cross-type HELD ledger (instances must not mint until cleared)

1. LIVE-PROMOTE: live build serves `<live_sha_url>`; `promote_tool` named+executable; structure live-proof key present.
2. RUNTIME-TRIM: `budget_bytes` structure standard added (id/key read at head); LIVE-PROMOTE produces `referenced_assets_file`/`preload_file`; V8/A4 floor keys present.
3. FINAL-CAPTURE: CAPTURE-UNIT + CAPTURE-JOIN types written/reviewed; clone-voice swap type written; `capture_tool` named; duration-tolerance + dims/loudness standard keys present; Hadi final-run ref given.
4. PUBLISH-PACK: `credits_script` exists; registry found-asset marker named (credits coverage); `pack_list_file` source named (no-missing-or-extra); S6 licence key present; `video_config` named.
5. All: checker paths are `plans/core/jobs/…` relative to the jobs tree as in current FINAL/PUBLISH lines; asset_checks/instance_checks existence verified in tree + local copies above, modes verified — any future mode must be re-verified in `--help`/selftest before a type names it.
# Queue O6 pack — Ops partition (6 types)

Sources read whole: `src/types/{OPS-PLAN-DAY v3,OPS-INSTANCE-CREATE v2,OPS-TLDR v2,OPS-LIAISON-SWEEP v2,OPS-SELF-MAINT v2,OPS-INFRA-REPAIR v2}.md`
and matching `src/reviews/*ravi*.md` (PLAN-DAY r3, INSTANCE-CREATE/SELF-MAINT/INFRA-REPAIR r2, TLDR/LIAISON r1-on-v1).
No catalog edits, no git. Each block = exact lines for the next version: `current -> replacement`.
Version bump + trailer `@vN` bump implied per type (PLAN-DAY v3->v4, rest v2->v3) — not repeated per line.

## Checker existence (verified locally 2026-12-15, never invented)

- VERIFIED: `jq`, `grep`, `test` (planted runs below, exit codes real).
- VERIFIED locally, canonical repo path not on this VM: `jobs.py` at `~/workspace/section-zero/core-jobs/jobs.py`,
  modes exactly `{mint,readiness,list,next,claim,state,check,seal,review,kill-scan,reactivate,selftest}`.
  **No `invalidate` mode exists** — INSTANCE-CREATE fan-out is HELD on that mode (see its block).
- VERIFIED: `ops_checks.py` at `~/workspace/queueO6/tools/ops_checks.py` (r-792: Ravi landed
  `core/jobs/ops_checks.py`, selftest 19/19 — replayed locally 19/19 with jobs.py on PYTHONPATH;
  it imports OK_NEXT/BUCKETS from a sibling jobs.py, so canonical landing must keep them together).
  Modes exactly `{queue-repair,dispatch,plan-hour,comms,condense,note}` — **none covers the 6 types
  in this pack** (plan-hour/comms are siblings). Its `note NOTE --instance ID [--contains a,b]`
  mode is verified (note not naming instance -> exit 1, good note -> exit 0) and is the note check
  used below. `asset_checks.py note` also exists in newer copies (queueM/wake1258; empty -> exit 3)
  but not in `~/workspace/asset_checks.py`; PLAN-DAY v3 already cites it.
- VERIFIED: `instance_checks.py` (queueO6/tools, selftest 29/29) modes
  `{close,sha-match,missing,approval,one-open,not-maker}`; `one-open` is a real claim-refusal
  read usable for PLAN-DAY one-plan-per-day. `plan_check.py` is ASSET-PLAN only, not a day-plan checker.
- MISSING locally (no file found): plan-vs-actual script, catalog type-id/story-order checker,
  `plans/hq/liaison_check.py`, TLDR activity-ledger checker, SELF-MAINT live-layer checker,
  keyed planning standards (`instance_max_min` etc.). Every line needing one is marked **HELD** —
  the jq/grep shape check given is the interim floor, not a substitute claim.

---

## 1. OPS-PLAN-DAY v3 -> v4 (review r3 on v3: all change lines remaining)

```
output: "day plan with blocks, workforce and rates computed from catalog; Hadi consent required before implement"
 -> output: "day plan JSON with blocks, owners, roles and rates computed from catalog; seal PROPOSED until hadi_ref present"
filter_tags: [asset, builder]            -> filter_tags: [ops, lead, planning]
side_chats: [lead]                       -> side_chats: [lead]   (r3 said current was [lead, reviewer]; file on disk already [lead] — no change, verify at landing)
estimated_minutes: 15 / size_bucket: 20 / kill_at_minutes: 40
 -> estimated_minutes: 10 / size_bucket: 10 / kill_at_minutes: 20   (steps already sum 1+8+1=10)
instance_fill: [..., day_file, catalog_sha, capacity_minutes, lead_inbox]
 -> instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, catalog_sha, capacity_minutes, day, hadi_ref, lead_inbox]
    (day_file dropped as free fill; path fixed below)
deliverables[0].path: "<day_file>"       -> "plans/hq/plan/<instance_id>-day.json"
deliverables[0].check: jq -e '(.catalog_sha=="<catalog_sha>") and (.blocks|length>0) and ([.blocks[].estimate_minutes]|add<=<capacity_minutes>) and (.blocks|all(.[];(.owner!=null) and (.type_id!=null) and (.start<.end))) and (.watermarks!=null)' <day_file>
 -> jq -e '(.catalog_sha=="<catalog_sha>") and (.day=="<day>") and (.day|test("^[0-9]{4}-[0-9]{2}-[0-9]{2}$")) and (.hadi_ref=="<hadi_ref>") and (.hadi_ref|length>0) and (.blocks|length>0) and ([.blocks[].estimate_minutes]|add<=<capacity_minutes>) and (.blocks|all(.[];(.owner|type=="string" and length>0) and (.role|IN("lead","builder","reviewer","condenser")) and (.type_id|type=="string" and length>0) and (.start|test("^[0-9]{2}:[0-9]{2}$")) and (.end|test("^[0-9]{2}:[0-9]{2}$")) and (.start<.end) and (.unit_order|type=="number"))) and ([.blocks[].unit_order]==([.blocks[].unit_order]|sort)) and (.watermarks|type=="object" and length>0 and all(.[];type=="number"))' plans/hq/plan/<instance_id>-day.json
    HELD remainder: type_id-in-catalog and true story order (unit_order is self-reported) need a catalog checker that does not exist locally; do not claim them proven by this jq.
Step 1: "Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve placeholders, target_files includes hq note. (~1 min)"
 -> "1. One plan per day: python3 plans/core/jobs/instance_checks.py one-open <instance_id> --key objective (verified mode; objective carries the day) must exit 0; claim via python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>; target_files = [plans/hq/plan/<instance_id>-day.json, plans/hq/<lead_inbox>/<instance_id>-submit.md]. (~1 min)"
deliverables[1].check: python3 plans/core/jobs/asset_checks.py note ... --require result
 -> python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result   (verified mode, see header; asset_checks note sync unconfirmed)
Step 2: "Script plan-vs-actual from TIME_LEDGER, watermarks per role, blocks in story order with type ids in catalog, estimates within capacity; seal PROPOSED until Hadi yes by message id or inside approved plan. (~8 min)"
 -> "2. HELD: no plan-vs-actual script exists locally — name/build it before this step can claim scripted actuals. Interim: compute watermarks per role from TIME_LEDGER at sha by hand-checked jq, blocks in story order with catalog type ids, estimates within capacity; write hadi_ref (Hadi message id or approved-plan ref) into the day JSON; seal stays PROPOSED while hadi_ref empty. (~8 min)"
Step 3: "Run checks, seal, readback, note. (~1 min)"
 -> "3. Run deliverable checks; seal PROPOSED (trailer Lifecycle:PROPOSED, not SUBMITTED, until hadi_ref non-empty); read back plans/hq/plan/<instance_id>-day.json at remote head; write hq note. (~1 min)"
§4: "- Blocks non-empty, total estimate <= capacity, owners/types/start<end present; word-only plan refused (r-782 grep workforce defect removed)."
 -> "- Blocks non-empty, total estimate <= capacity, owner non-empty, role in enum, ISO day and HH:MM start<end, watermarks per-role object, hadi_ref non-empty before seal leaves PROPOSED. HELD: type_id-in-catalog + story order unchecked until catalog checker exists; keyed planning standards (instance_max_min, kill_factor, unit_pdf_to_final_min) absent from standards — capacity is an unbacked fill, missing standard = STOP at mint."
§5 trailer: Job-Type:OPS-PLAN-DAY@v3 Lifecycle:SUBMITTED -> Job-Type:OPS-PLAN-DAY@v4 Lifecycle:PROPOSED
    (SUBMITTED only on the re-seal after hadi_ref lands — resolves §3/§5 state conflict)
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
 -> "reviewer recomputes capacity sum and watermarks from TIME_LEDGER at catalog_sha and checks every block type_id exists in catalog at that sha; pass only if all match"
```
Planted fake (run): `{"catalog_sha":"abc","day":"2026-12-16","hadi_ref":"msg-1","blocks":[{"owner":"","role":"lead","type_id":"NOT-A-TYPE","estimate_minutes":10,"start":"a","end":"b","unit_order":1}],"watermarks":0}`
-> replacement jq exit **1** (old jq exit 0 per r3). Note `NOT-A-TYPE` alone still passes the jq — that clause stays HELD, stated in §4.

## 2. OPS-INSTANCE-CREATE v2 -> v3 (review r2 on v2: all change lines remaining)

```
ready_when: "trigger named: producer DONE, clock, or manual order id in source"
 -> ready_when: "producer instance DONE at sha (type id + instance id in source), or OPS-PLAN-DAY/OPS-PLAN-HOUR plan sealed for the clock tick, or manual order id manual:<dated Hadi/Ravi message id> in source"
inputs: ["trigger record"] -> inputs: ["trigger record (producer type+instance+sha, sealed plan file, or manual order id)", "catalog at sha (ASSIGNMENT + type files)", "lifecycle state via jobs.py list"]
filter_tags: [ops, learning, transcript-or-pdf-ready] -> filter_tags: [ops, minting, readiness]
standards_groups: [] -> standards_groups: [structure]
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
 -> "reviewer samples 5 minted instances, re-evaluates each type ready_when against source at sha, and checks dedupe_key/held_on/target_files; pass only if <=1/5 wrong"
instance_fill: [objective, source, scope, target_files, target_paths, minted_record, lead_inbox]
 -> instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, minted_record, trigger_ref, lead_inbox]
deliverables[0].check: jq -e '([.minted[].dedupe_key]|length)==([.minted[].dedupe_key]|unique|length)' <minted_record>
 -> jq -e '(.trigger_ref=="<trigger_ref>") and (.scanned|type=="number") and (.newly_ready|type=="number") and ((.minted|length)==.newly_ready) and ([.minted[].dedupe_key]|all(.[];type=="string" and length>0)) and (([.minted[].dedupe_key]|length)==([.minted[].dedupe_key]|unique|length)) and (.minted|all(.[];(.instance_file|length>0) and (.target_files|length>0) and (if .blocked then (.held_on|type=="string" and length>0) else (.held_on=="" or .held_on==null) end))) and (.invalidated|type=="array")' <minted_record>
    (empty minted now passes ONLY when newly_ready==0 with scanned recorded — zero-ready must be proven, not assumed)
deliverables[1].check: grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md
 -> python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result
§1: "Ready when: input landed/manual/clock." -> "Ready when: <ready_when verbatim>. Consumers: every catalog type (minted instances); producer edge named in trigger_ref."
§2: "Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed."
 -> "Instance front matter; catalog at sha (ASSIGNMENT, TEMPLATE, type files); lifecycle state; trigger record. No transcript/PDF/ARC."
Step 1: "Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)"
 -> "1. Claim via python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker> (first commit wins; second minter stops). target_files must list <minted_record>, every minted instance_file, and the hq note. (~1 min)"
Step 2: "mint/unlock newly pickable instances exactly once fill target fields. (~6 min)"
 -> "2. Scan set = all PENDING/HELD instances plus types whose ready_when the trigger satisfies; run python3 plans/core/jobs/jobs.py readiness; mint each newly-ready type+scope+source-sha exactly once (dedupe_key = type+scope+source sha) via jobs.py mint --fill, filling target_files/target_paths and scope compartment matching the minted type; blocked instances get held_on naming the exact missing input. Record scanned/newly_ready/minted[] in <minted_record>. (~4 min)
     3. Invalidation: HELD — jobs.py locally has no invalidate mode (verified mode list in header). Until that mode exists, record every transitive dependent of a changed source sha in invalidated[] with old/new sha and STOP short of claiming fan-out done; do not invent a command."
Step 3 -> renumbered 4: "Seal final commit, remote readback, one-line inbox note. (~1 min)"
 -> "4. Seal; read back <minted_record> and each minted instance_file at remote head; hq note naming instance_id and result. (~1 min)"
§4: "- no duplicates; target_files filled; held_on exact."
 -> "- minted count == newly_ready (empty only if newly_ready==0 and scanned recorded); dedupe_key non-null unique; held_on non-empty exactly when blocked; every minted instance_file + hq note in target_files. HELD: transitive INVALIDATED fan-out unproven until jobs.py invalidate exists."
Trailing line after §6: "invalidation_check: on source change, every dependent of old version invalidated and remade against new version; named check inside instance-create."
 -> DELETE (moved into step 3 + §4 as HELD; a footnote outside the steps executes nothing)
```
Planted fakes (run): `{"scanned":3,"newly_ready":1,"minted":[],"invalidated":[]}` -> exit **1**;
null-key/blocked-with-empty-held_on record -> exit **1**; honest zero-ready
`{"scanned":3,"newly_ready":0,"minted":[],"invalidated":[]}` -> exit **0** (with trigger_ref added).

## 3. OPS-TLDR v2 -> v3 (review r1 on v1; v2 already fixed exactly one line)

Already fixed in v2, do not re-pack: `side_chats: [Learning, Reviews]` -> `[condenser, reviewer]` (roles, not lane names).
Everything else in r1 remains — v2 kept role builder, compartment video, standards [], clock ready_when,
transcript filter/context, est 9/bucket 10/kill 20, `<target>` deliverable, `test -f` note, report-only step 2.

DECISION HELD (r1 change 1, lead/Hadi call): retire OPS-TLDR (each lead's own TLDR set, ASSIGNMENT phase-2)
vs keep as shared contract TLDR-NOEMA/TLDR-MAIN implement. Lines below assume KEEP-AS-CONTRACT; if retired, delete file instead.

```
title: "Orchestrator TLDR wake" -> title: "Lead TLDR wake contract (work block, report last)"
subgroup: readiness -> subgroup: wake
owner: lane / role: builder / default_lane: builder -> owner: main / role: lead / default_lane: lead
side_chats: [condenser, reviewer] -> side_chats: [lead]
ready_when: "clock" -> ready_when: "schedule: every 5 min (lead cron); previous run's queued commits landed at remote head"
inputs: ["clock"] -> inputs: ["other lead inbox at sha (OPS-COMMS)", "review files (REV-*)", "queue state (OPS-INSTANCE-CREATE)", "approved plan files (OPS-PLAN-DAY/OPS-PLAN-HOUR)"]
output: "TLDR prefixed audio; exceptions named"
 -> output: "work items finished and committed with start/end activity stamps; report <=5 lines with [TLDR · TIER] prefix and audio path last"
estimated_minutes: 9 / size_bucket: 10 / kill_at_minutes: 20
 -> estimated_minutes: 25 / size_bucket: 30 / kill_at_minutes: 60   (work block; loop atomic items each <=10 min inside it)
filter_tags: [ops, learning, transcript-or-pdf-ready] -> filter_tags: [ops, lead, wake]
standards_groups: [] -> standards_groups: [structure]
compartment: video -> compartment: none
instance_fill: [objective, source, scope, target_files, target_paths]
 -> instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, activity_record, report_file, lead_inbox]
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
 -> "reviewer recomputes active/idle minutes from activity stamps and checks each claimed work item exists in git at remote head; pass only if active >=80% or queue was empty"
deliverables[0]: {"kind":"file","path":"<target>","check":"python3 plans/core/jobs/jobs.py check <instance_id> --changed <target> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}
 -> {"kind":"activity","path":"<activity_record>","check":"jq -e '(.elapsed_minutes>0) and ((.active_minutes/.elapsed_minutes)>=0.8 or .queue_remaining==0) and (.items|length>0) and (.items|all(.[];(.started_at|length>0) and (.ended_at|length>0) and (.commit|length>0))) and (.audio|length>0)' <activity_record>"}
    HELD remainder: jq trusts self-reported stamps/commits; the script refusing an item with no file in git and recomputing stamps does not exist locally. jobs.py check stays as §4 scope rule with resolved target_files, never bare <target> (not an instance_fill key — mint refuses it).
deliverables[1].check: test -f plans/hq/<lead_inbox>/<instance_id>-submit.md
 -> grep -q '^\[TLDR · ' <report_file> && grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md
§2: "...unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed."
 -> "Instance front matter; other lead inbox, review files, queue and approved plan at sha; standards [structure]; template/lifecycle."
Step 1: "Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)"
 -> "1. No claim race (one lead, one cron): write start stamp to <activity_record>; verify previous run's queued commits landed (git fetch, compare remote head). target_files = [<activity_record>, <report_file>, hq note]. (~1 min)"
Step 2: "day plan plan-vs-actual exceptions create jobs report last audio. (~7 min)"
 -> "2. Continuous work block >=20 min, loop until >=80% active or queue empty: answer other lead (OPS-COMMS), owner type fixes, deep reviews, claimable lane work — each item committed and stamped in <activity_record>. Ceremony (recounts, charts, acknowledgement) is not an item. (~22 min)"
Step 3: "Seal final commit, remote readback, one-line inbox note. (~1 min)"
 -> "3. Report last, <=5 lines, [TLDR · TIER] prefix, active/idle minutes stated; audio via tts speak to the path recorded in <activity_record>; seal and read back at remote head. (~2 min)"
§4: "- TLDR prefixed audio; exceptions named."
 -> "- active_minutes/elapsed >= 0.8 unless queue_remaining==0; every item has start/end stamps and a commit; report carries [TLDR · TIER] prefix; audio path exists. HELD: commit-existence recompute needs the missing ledger checker."
```
Planted fake (run): activity `{"active_minutes":1,"elapsed_minutes":25,"queue_remaining":3,"items":[],"audio":""}`
-> jq exit **1**; report `all good` -> prefix grep exit **1** (old deliverables passed both, r1 run).

## 4. OPS-LIAISON-SWEEP v2 -> v3 (review r1 on v1; v2 already fixed exactly one line)

Already fixed in v2, do not re-pack: `side_chats: [Learning, Reviews]` -> `[condenser, reviewer]`.
All other r1 lines remain (builder role, compartment video, standards [], clock, transcript residue,
`<target>`, `test -f`, six-word step 2 incl. paused email + repair).

```
title: "Liaison sweep channels" -> title: "Noema liaison sweep (measure and list; OPS-COMMS answers, OPS-INFRA-REPAIR repairs)"
subgroup: readiness -> subgroup: comms
role: builder / default_lane: builder -> role: condenser / default_lane: condenser
side_chats: [condenser, reviewer] -> side_chats: [condenser, lead]
ready_when: "clock" -> ready_when: "schedule: every N min (lead cron, N in instance objective)"
inputs: ["clock"] -> inputs: ["plans/hq/inbox_ravi/ and plans/hq/inbox_noema/ at sha", "team briefs at sha", "last sweep stamp"]
output: "lag measured; open questions listed"
 -> output: "sweep JSON: per-channel oldest unanswered note id + lag_minutes, open questions (note id, asker, owed, owner), minted OPS-COMMS/OPS-INFRA-REPAIR rows; relay silence recorded as no-relay, never fault"
filter_tags: [ops, learning, transcript-or-pdf-ready] -> filter_tags: [ops, comms, liaison]
standards_groups: [] -> standards_groups: [structure]
compartment: video -> compartment: none
instance_fill: [objective, source, scope, target_files, target_paths]
 -> instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, sweep_file, channels, lead_inbox]
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
 -> "reviewer recomputes one channel lag from git log (now minus oldest unanswered note commit time); pass only if within 1 minute and no duplicate note id"
deliverables[0]: {"kind":"file","path":"<target>","check":"python3 plans/core/jobs/jobs.py check <instance_id> --changed <target> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}
 -> {"kind":"sweep","path":"<sweep_file>","check":"jq -e '(.channels|length>=2) and (.channels|all(.[];(.channel|length>0) and (.lag_minutes|type==\"number\" and .>=0) and (.open_questions|type==\"array\"))) and ([.channels[].open_questions[].note_id]|length)==([.channels[].open_questions[].note_id]|unique|length)' <sweep_file>"}
    HELD remainder: r1's liaison_check.py (lag vs git log >1 min, missing channel vs <channels>) does not exist locally — do not cite it until built; jq above is the floor, git-log agreement is reviewer-recomputed per review_method.
deliverables[1].check: test -f plans/hq/<lead_inbox>/<instance_id>-submit.md
 -> grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md
§2: "...unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed."
 -> "Instance front matter; channel files at sha; last sweep stamp; standards [structure]; template/lifecycle. Email is paused — never a swept channel."
Step 1: "Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)"
 -> "1. Claim via python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>; target_files = [<sweep_file>, hq note]. (~1 min)"
Step 2: "check git inbox email lanes lag repair channel. (~6 min)"
 -> "2. Read channel files since last sweep stamp. (~2 min)
     3. Per channel compute lag_minutes = now minus commit time of oldest unanswered note; list open questions (note_id, asker, owed, owner); record no-relay neutrally. (~3 min)
     4. Mint OPS-COMMS row per open question and OPS-INFRA-REPAIR row per transport fault (dedupe by note_id). Sweep never answers or repairs itself. (~2 min)"
Step 3 -> renumbered 5: "Seal final commit, remote readback, one-line inbox note. (~1 min)"
 -> "5. Run checks, seal, read back <sweep_file> at remote head (git show FETCH_HEAD:<sweep_file>), hq note. (~1 min)"
§4: "- lag measured; open questions listed."
 -> "- every channel in <channels> present with numeric lag_minutes >=0; open-question note_ids unique; no email channel; minted rows named. HELD: lag-vs-git-log proof until liaison_check.py exists."
```
Planted fake (run): `{"channels":[{"channel":"inbox_ravi","lag_minutes":"unknown","open_questions":[]}]}`
-> jq exit **1** (old check passed `lag: unknown`, r1 run); whitespace note -> grep exit **1** (old `test -f` exit 0).

## 5. OPS-SELF-MAINT v2 -> v3 (review r2 on v2: all change lines remaining)

```
title: "Self maintenance instructions/memory" -> title: "Self maintenance of own instruction layer"
subgroup: readiness -> subgroup: instruction-layer
owner: lane / role: builder / default_lane: builder -> owner: main / role: lead / default_lane: lead
side_chats: [builder, reviewer] -> side_chats: [lead, reviewer]
ready_when: "recurrence measured at least twice or named inefficiency with evidence"
 -> ready_when: "producer named in source: OPS-CONDENSE instance DONE at sha, RAVI_MISTAKES/LESSONS row id with recurrence count, SYS-LENS finding, or dated Hadi message id; mistake class at 2+ recurrences routes to a gate-build job, this type records only the rule pointing at the gate"
inputs: ["recurrence record"] -> inputs: ["producer record above", "dated Hadi messages", "mistakes/lessons ledger", "target layer file (own root layer only)"]
filter_tags: [ops, learning, transcript-or-pdf-ready] -> filter_tags: [ops, lead, instruction-layer]
standards_groups: [] -> standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, maint_record, lead_inbox]
 -> instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, maint_record, target_layer, producer_ref, lead_inbox]
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
 -> "reviewer greps live target layer: every added line present verbatim, every removed line absent, file under injection size limit; pass only if all hold"
deliverables[0].check: jq -e '(.added|type=="array") and (.removed|type=="array") and (.recurrence_measure|length>0)' <maint_record>
 -> jq -e '(.added|type=="array" and length>0 and all(.[];type=="string" and length>0)) and (.removed|type=="array" and all(.[];type=="string" and length>0)) and (.recurrence_measure|type=="string" and test("^[A-Za-z0-9_-]+:[0-9]+$")) and (.producer_ref=="<producer_ref>") and (.target_layer=="<target_layer>") and (.layer=="own")' <maint_record>
    HELD remainder: live-layer grep (added present / removed absent / size limit / no status stamps) has no checker locally and root files live outside git, so no commit-scope check can prove the edit; until a maint checker exists this jq + review_method grep is the floor — never claim the edit proven by the record alone.
deliverables[1].check: grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md
 -> python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result
§1: "Ready when: measured failure." -> "Ready when: <ready_when verbatim>. Boundary: OPS-CONDENSE owns catalog/standards/lessons; this type owns only the lead's own root layer and cron bodies. Teammate layer = proposal file in their inbox, never a direct edit."
§2: "...unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed."
 -> "Instance front matter; producer record; Hadi messages; mistakes/lessons ledger; target layer; standards [structure]. Memory files are read-only to agents — never a target."
Step 2: "update instruction/memory from measured runs version. (~7 min)"
 -> "2. Pick one layer (<target_layer>, own only). (~1 min)
     3. Archive before any multi-bullet rewrite. (~1 min)
     4. Add rule with date + producer_ref via file edit tool; remove the superseded line in the same edit — appending beside a contradicting rule is a defect. (~3 min)
     5. Rebuild shared instructions; forward change to teammate inbox same run. (~2 min)"
Step 3 -> renumbered 6: "Seal final commit, remote readback, one-line inbox note. (~1 min)"
 -> "6. Write <maint_record> with verbatim added/removed lines; target_files = [<maint_record>, hq note] (root edit itself is outside git — say so); seal, read back record at remote head, re-grep live layer. (~1 min)"
§4: "- change landed; recurrence measure named."
 -> "- added non-empty verbatim, removed lines absent from live layer, recurrence_measure is ledger-id:count string, layer=own. HELD: live-layer proof until maint checker exists."
```
Planted fake (run): `{"added":[],"removed":[],"recurrence_measure":123,"layer":"own"}`
-> replacement jq exit **1** (old jq exit 0, r2 run; numeric length loophole closed).

## 6. OPS-INFRA-REPAIR v2 -> v3 (review r2 on v2: all change lines remaining; deliverable 1 currently unpassable)

```
title: "Infra repair/provisioning" -> title: "Infra repair of a named failing probe (provisioning is a dispatcher probe, not this type)"
subgroup: readiness -> subgroup: infra
ready_when: "producing instance DONE at sha with probe command and failing exit recorded"
 -> ready_when: "producing instance DONE at sha naming type (SYS-LENS, OPS-QUEUE-REPAIR capability fault, SCHEMA-DIAGNOSE, REV-GATE-BUILD, or AD-HOC) with probe_cmd, probe_bad_input and failing exit recorded; boundary: OPS-QUEUE-REPAIR owns queue rows, this type owns tools/scripts/runtime"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
 -> do_not_pick_when: "held_on input missing, frozen span, maker would review own work, target is a secret path, or target outside git without a recorded non-git readback command"
inputs: ["probe record"] -> inputs: ["probe record (producer type+instance+sha, probe_cmd, probe_bad_input, failing exit)"]
estimated_minutes: 15 / size_bucket: 20 / kill_at_minutes: 40
 -> estimated_minutes: 10 / size_bucket: 10 / kill_at_minutes: 20
filter_tags: [ops, learning, transcript-or-pdf-ready] -> filter_tags: [ops, infra, repair]
standards_groups: [] -> standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, repair_record, probe_cmd, lead_inbox]
 -> instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, repair_record, probe_cmd, probe_bad_input, producer_ref, lead_inbox]
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
 -> "reviewer re-runs <probe_cmd> at after-sha (must exit 0) and <probe_bad_input> (must be refused), and checks diagnosis names exact step and cause"
deliverables[0].check: jq -e '.diagnosis|length>0 and .probe_exit_after==0 and .bad_input_refused==true' <repair_record>
 -> jq -e '(.diagnosis|type=="string" and length>0) and (.producer_ref=="<producer_ref>") and (.probe_cmd=="<probe_cmd>")' <repair_record> && <probe_cmd> && ! <probe_bad_input>
    (parentheses fix the precedence crash; decisively, the probe is re-run, self-reported probe_exit_after/bad_input_refused fields are dropped from the record contract)
deliverables[1].check: grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md
 -> python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result
§1: "Ready when: broken/missing capability." -> "Ready when: <ready_when verbatim>."
§2: "...unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed."
 -> "Instance front matter; probe record; target tool/script; standards [structure]; template/lifecycle."
Step 1: "Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)"
 -> "1. Claim via python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>; target_files includes <repair_record> and hq note. (~1 min)"
Step 2: "provision worktree spool config or repair; verify claimable. (~13 min)"
 -> "2. Reproduce: run <probe_cmd>, confirm recorded failing exit; write diagnosis (exact step and cause) into <repair_record> before any change. (~3 min)
     3. Repair the named capability only; no provisioning bundle, no limit raise without evidence real work was running at cutoff. (~5 min)"
Step 3 -> renumbered 4: "Seal final commit, remote readback, one-line inbox note. (~1 min)"
 -> "4. Re-run <probe_cmd> (exit 0) and <probe_bad_input> (refused); seal; read back at remote head, or run the recorded non-git readback command for non-git targets; hq note. (~1 min)"
§4: "- capability proven by test job."
 -> "- probe re-run exits 0 and bad input refused in the check itself; diagnosis names exact step and cause; no secret-path or unrecorded non-git target."
§6 add: "Limit raise only with evidence real work was running at the cutoff; otherwise split or kill per bucket."
```
Planted (run): good record `{"diagnosis":"cause","probe_exit_after":0,"bad_input_refused":true}`
-> old jq exit **5** (`Cannot index string with string "probe_exit_after"` — unpassable, confirms r2);
parenthesised jq exit **0**. Fake with probe still failing: `<probe_cmd>` non-zero -> whole check non-zero by `&&` construction.

---

## Cross-type holds summary (do not land as proven)
1. `jobs.py invalidate` — missing; INSTANCE-CREATE fan-out HELD.
2. `ops_checks.py` exists (queueO6/tools, selftest 19/19 replayed) but has no mode for these 6 types;
   only its `note` mode is used here. Extending it (plan-day/instance-create/tldr/liaison/self-maint/infra
   modes) is the natural checker build — modes must not be cited before they exist.
3. Missing checkers: plan-vs-actual + catalog/story-order (PLAN-DAY), activity-ledger recompute (TLDR),
   liaison_check.py (LIAISON), live-layer maint check (SELF-MAINT), keyed planning standards (PLAN-DAY capacity).
4. Decisions owed: OPS-TLDR retire-vs-contract; OPS-INFRA-REPAIR narrowed-to-repair above (provisioning split out) — confirm with Ravi.
5. TLDR/LIAISON v2 fixed only `side_chats` roles vs r1; all other r1 change lines are packed above as remaining.
