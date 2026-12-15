---
type_id: AD-HOC
title: "One atomic job that fits no catalog type yet"
group: system
subgroup: adhoc
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["system", "adhoc"]
ready_when: "a concrete atomic outcome is needed, no catalog type covers its shape (catalog search recorded in source), proof_cmd is resolved at mint as a single command with args (no shell operators, no single quote) that embeds neither the deliverable path nor its basename and references no file that is not pinned by content sha256 in source/target_files (proof_files), mint ran adhoc_checks.py proof on a good example deliverable and it exited 0 while refusing a same-size corrupted copy under the same basename (first byte flipped, byte count unchanged; a bare true/test -s/exit-0 proof, a self-compare cmp proof, an unpinned external-script proof and an interpreter module/inline-code proof anywhere in the command position (python3 -m <module>, python3 -c, sh -c, node -e, awk inline program, php -r, deno eval, also behind wrappers env FOO=bar/env -i/timeout 5/nice -n 5 and interpreter options with values python3 -W ignore -m / python3 -X dev -m) and a bare argv0 resolving outside the system dirs without its resolved path content-pinned in proof_files all refuse the mint), and standards_groups are resolved per outcome at mint; proof_cmd is pinned at mint by proof_cmd_sha256 = sha256 of the exact proof_cmd string (printf %s, no trailing newline), so a worker-swapped proof refuses and the whole command position is closed beyond the named wrapper list (unshare/setpriv/nsenter and any bare system command that takes a command are scanned or refused), interpreter preload/module-load options refuse (node --require/-r bare module, perl -I/-M, ruby -I/-r), code-search environment assignments refuse (env PYTHONPATH/NODE_PATH/PERL5LIB/RUBYLIB/LD_PRELOAD/PATH shadowing a pinned script), and attached or separate -f/--file= references are files that must be content-pinned in proof_files (awk -fpatterns, grep -q -fpatfile unpinned refuse the mint); the command position behind unknown command-taking wrappers is scanned whatever follows the interpreter token (dbus-run-session/xvfb-run/runuser awk inline program and dbus-run-session env PYTHONPATH= assignment refuse), and a clustered attached -f anywhere in a short-option cluster (grep -qfpatfile, sed -nfscript) is a file reference that must be content-pinned"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "a catalog type covers it (use that type); the outcome is a plan about other jobs; the same ad-hoc shape already ran twice (promote it to a type through condense first)"
inputs: ["the outcome and its evidence @sha", "catalog at sha (ASSIGNMENT + type files, no-fit search)", "standards{} groups resolved per outcome at mint (structure always; transcript/audio/visual added when the outcome touches that medium)"]
output: "deliverable_file proven by adhoc_checks.py proof on the mint-pinned proof_cmd (sha256-pinned, no deliverable path/basename embedded, every referenced file content-sha pinned in proof_files) exiting 0 on it and refusing a same-size corrupted copy under the same basename (first byte flipped), shape_record naming input/output/proof_cmd for condense promotion, submit note bound to instance and not FAILED, claimed_head declared instance field bound to the claim commit parent and read back by claimed-head check shape_record/submit note exact key set, claimed_head strict-YAML duplicate refusal; proof line carries both exit codes, claimed identity bound to the claim commit"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "non-maker reruns adhoc_checks.py proof (proof_cmd sha256 pin, no deliverable path/basename embedded, every referenced file pinned by content sha, no interpreter module/inline-code form anywhere in the command position (python3 -m/-c, sh -c, node -e, awk inline program, php -r, deno eval refuse, also behind env FOO=bar/env -i/timeout 5/nice -n 5 wrappers and python3 -W ignore -m / -X dev -m options; bare argv0 outside the system dirs refuses unless its resolved path is content-pinned), exits 0 on the deliverable and refuses a same-size corrupted copy under the same basename, first byte flipped), confirms no catalog type covered the shape, confirms claimed_head is the claim commit parent, and reads shape_record and submit note against the deliverable: their truth is reviewer-only, the note checks prove presence, instance binding, distinct word bounds and (submit note) not-FAILED only, and distinct gibberish passes them mechanically Whole command position closed beyond the wrapper list (unshare/setpriv scanned, unknown command-taking bare commands scanned for a hidden interpreter form), preload/module-load options and code-search env assignments refuse, attached -f/--file= references must be content-pinned. Shape_record and submit note enforce the exact key set (instance plus required keys; extra winner/status/verdict/lifecycle and heading/table/checkbox/single-asterisk/underscore/strikethrough/fullwidth-colon duplicate bound keys refuse, negated positive result refuses). claimed-head parses front matter with a strict YAML loader refusing duplicate keys in quoted, space-before-colon, flow or nested spellings. Unknown-wrapper command position scanned whatever follows the interpreter token (awk inline / env code-search behind dbus-run-session refuse), clustered attached -f must be content-pinned. Shape_record proof line carries both proof exit codes (exit 0 and a nonzero exit) and does not report FAILED; submit note --no-failed refuses negated/pending (nothing/yet to be/almost/hardly/not/unable) and unicode-disguised FAILED results and a FAILED next line. claimed-head refuses unparseable front matter, duplicate keys by resolved YAML scalar identity (true == 1), and claimed_by/claimed_at swapped after the claim commit."
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["objective=<the one outcome sentence; scope fields filled for the compartment the outcome touches, else empty>", "source=[evidence @sha, catalog @sha with no-fit search (types considered and why none fits)]", "standards_groups resolved per outcome at mint, replacing the template default: structure always, plus transcript/audio/visual when the outcome touches that medium; a missing standard in a resolved group = STOP", "target_files=[<deliverable_file>, <shape_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[] when no JSON is written, else the JSON pointers the outcome may change; may_create_paths=[] or the new paths it may create", "resolve={deliverable_file, shape_record, proof_cmd=<single command with args, no shell operators, no single quote, embedding neither deliverable_file nor its basename and referencing no file outside proof_files; mint ran adhoc_checks.py proof on a good example and it refused the same-size corrupted copy under the same basename before minting; trivial proof_cmd (bare true, test -s, unconditional exit 0, size-only test), self-compare cmp proof, unpinned external-script proof and interpreter module/inline-code proof anywhere in the command position (python3 -m <module>, python3 -c, sh -c, node -e, awk inline program, php -r, deno eval, also behind wrappers env FOO=bar/env -i/timeout 5/nice -n 5/unshare -r/setpriv --clear-groups and any bare command that takes a command, interpreter options with values python3 -W ignore -m / python3 -X dev -m, preload/module-load options node --require/-r, perl -I/-M, ruby -I/-r, code-search env assignments env PYTHONPATH=, and attached/separate -f/--file= references not content-pinned in proof_files and a bare argv0 resolving outside the system dirs without its resolved path content-pinned in proof_files refuse the mint>, proof_cmd_sha256=<64-hex sha256 of the exact proof_cmd string, printf %s no trailing newline, pinned at mint; deliverable 1 check recomputes it so a swapped proof_cmd refuses>, proof_files=<none, or comma-separated path:sha256 for every file proof_cmd references, each such file in source/target_files with its content sha256 pinned at mint>, lead_inbox, claimed_head=<full 40-hex fresh head sha checked at claim, resolved at CLAIM not mint: the claim step writes it into declared instance field claimed_head beside claimed_by/claimed_at in the claim commit itself, so claimed_head is that commit's parent, and the <claimed_head> check token is substituted from the job file at claim/seal, never mint-resolved; read back by claimed-head check>}"]
info_flow: "ops"
compartment: none
deliverables: [{"check": "python3 plans/core/jobs/adhoc_checks.py proof --deliverable <deliverable_file> --proof-cmd '<proof_cmd>' --proof-sha256 <proof_cmd_sha256> --pinned '<proof_files>'", "kind": "file", "path": "<deliverable_file>"}, {"check": "python3 plans/core/jobs/asset_checks.py note <shape_record> --instance <instance_id> --require input,output,proof --words input:3,output:3,proof:2 --exact-keys", "kind": "shape_record", "path": "<shape_record>"}, {"check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3,next:3 --no-failed --exact-keys", "kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md"}, {"check": "python3 plans/core/jobs/json_checks.py claimed-head plans/job_instances/<instance_id>.md <claimed_head>", "kind": "file", "path": "plans/job_instances/<instance_id>.md"}]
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
claimed_head: ""
---

# AD-HOC — One atomic job that fits no catalog type yet

## 1. Start
Atomic or it is not ad-hoc: one outcome, one proof. The shape note is how a repeat becomes a type. A proof that cannot refuse a same-size corrupted copy under the same basename proves nothing and refuses the mint; a proof that embeds the deliverable path or leans on an unpinned external file refuses too.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the outcome, its evidence, the catalog (confirm no type fits), the standards groups resolved for this outcome

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write claimed_head in the step 1 claim commit itself (full 40-hex fresh head checked at claim, beside claimed_by/claimed_at, so claimed_head is the claim commit's parent; the <claimed_head> token is resolved at claim, not mint); confirm no catalog type covers the shape by searching ASSIGNMENT and type files at sha and record the search in source; confirm proof_cmd_sha256 is sha256 of the exact proof_cmd string, proof_cmd embeds neither the deliverable path nor its basename, every file it references is pinned in proof_files, and adhoc_checks.py proof refused the same-size corrupted copy under the same basename at mint (2 min).
3. Produce the single named deliverable outcome inside target_files only (JSON diff inside target_paths/may_create_paths), applying every standards group resolved for this outcome and nothing beyond the one outcome (6 min).
4. Run adhoc_checks.py proof on the deliverable (it also runs the sha256-pinned proof_cmd on a same-size corrupted copy under the same basename, first byte flipped, which must refuse) and record both exit codes in shape_record proof line as exit 0 and the corrupted copy's nonzero exit (the proof line must carry both and not report FAILED); write shape_record input/output/proof lines for condense promotion (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- adhoc_checks.py proof exits 0: deliverable exists, proof_cmd_sha256 recomputes from the exact proof_cmd string, proof_cmd embeds neither the deliverable path nor its basename, every file proof_cmd references is pinned by content sha in proof_files, proof_cmd exits 0 on the deliverable and refuses the same-size corrupted copy under the same basename (first byte flipped, byte count unchanged; a size-only, swapped, self-compare, unpinned-external-script or interpreter module/inline-code proof anywhere in the command position (python3 -m/-c, sh -c, node -e, awk inline program, php -r, deno eval; behind env FOO=bar/env -i/timeout 5/nice -n 5 wrappers or python3 -W ignore -m / -X dev -m options) behind unshare/setpriv or any command-taking bare command, preload/module-load options node --require/-r or perl -I/-M, code-search env assignment env PYTHONPATH=, attached/separate -f/--file= reference not content-pinned, or bare argv0 outside the system dirs without resolved-path content pin fails); unknown command-taking wrappers are scanned whatever follows the interpreter token (dbus-run-session/xvfb-run/runuser awk inline program, dbus-run-session env PYTHONPATH= refuse) and clustered attached -f (grep -qfpatfile, sed -nfscript) references must be content-pinned
- claimed_head is a declared instance field resolved at claim (not mint), written in the claim commit beside claimed_by/claimed_at and read back by claimed-head check, which parses front matter with a strict YAML loader refusing duplicate keys at any level in quoted, space-before-colon, flow or nested spellings (a quoted duplicate claimed_head/claimed_by refuses, YAML last-wins never reads a bogus claim identity) and refuses unless claimed_head is the claim commit parent (or grandparent when it lands in the next commit): a stale ancestor and an uncommitted claim refuse; job instance file is in target_files; unparseable front matter refuses (a flow/complex-key duplicate beside a tab-broken line never seals), duplicate keys are judged by resolved YAML scalar identity (scope {true: first, 1: second} is one key), and claimed_by/claimed_at are bound to the claim commit that introduces claimed_head (a later swap refuses)
- shape_record names input, output and proof with both proof exit codes so a repeat can be promoted; shape_record and submit note pass asset_checks.py note --exact-keys (exact key set instance plus required keys, no extra winner/status/verdict/lifecycle lines, every non-empty line a key line) and submit note --no-failed (a result FAILED or negated not-done result refuses; a duplicate bound key instance/input/output/proof/result/next in capitalised, indented, heading, table, checkbox, single-asterisk, underscore, strikethrough or fullwidth-colon form refuses in shape_record and submit note alike); shape and submit-note truth is reviewer-only (checks prove presence, word bounds and not-FAILED only); the proof line itself must carry both proof exit codes (exit 0 and a nonzero exit) and not report FAILED, and --no-failed refuses negated/pending results (nothing written/built, yet to be/almost/hardly done, not a success, unable to complete), unicode-disguised FAILED (zero-width, fullwidth, combining accent, folded before scanning) and a FAILED next line
- catalog no-fit search recorded in source; standards groups resolved per outcome applied

## 5. Report + git stamp
Subject: `<instance_id> ad-hoc done`
Trailers: `Job-Type: AD-HOC@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- The work grows past one outcome: stop, split it, and name the catalog types or the new type it needs.
