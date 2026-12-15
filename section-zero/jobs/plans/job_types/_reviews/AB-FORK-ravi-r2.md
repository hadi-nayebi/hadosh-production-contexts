# AB-FORK deep review r2 — Ravi, 2026-12-15 (v2)
type: AB-FORK v2 (Noema), read from fresh git muse/sz-jobs FETCH_HEAD 69192b78 (local polish copy is still v1) · method: whole file read, every check run verbatim on a real compartments/3 unit (unit-06, beat B057) plus r1 and new planted inputs · evidence: ~/workspace/section-zero/review_evidence/r2/AB-FORK/run.sh, ~/workspace/section-zero/review_evidence/r2/AB-FORK/results.txt, ~/workspace/section-zero/review_evidence/r2/check_types_v2.txt

## r1 findings, status in v2
- r1 base-unchanged not proven → fixed: deliverable 1 is `sha256sum -c` against the minted base sha; an edited base exits 1.
- r1 fork limited to the named compartment → half fixed: `json_checks.py diff-scope` refuses a sibling-beat or unit-name edit (exit 1), but a fork identical to the base, fork_file == base_file, or a pointer of `/unit` or `/` all exit 0.
- r1 deliverable 1 `$BEFORE_DIR/$AFTER_DIR` + `<target>` unrunnable → fixed: every token is an instance_fill key and resolves at mint.
- r1 ready_when "AB-SPEC" with no instance at sha → fixed: "depends_on AB-SPEC instance DONE at sha".
- r1 no standards group → not fixed: standards_groups is still [].
- r1 hq note empty passes / not in target_files → half fixed: empty now exits 1, a note of "." exits 0, and nothing puts the note path into target_files.
- r1 claim winner rule and remote readback with no command → not fixed: steps 1 and 3 are unchanged text.

## Body steps
step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; unchanged from v1, the winner rule is named but no command (jobs.py claim) is cited, so two workers can both believe they won.
step 2: fork alternate compartment in 3 minutes; "fork" is still undefined — the type never says the fork is a copy of the base file with only the AB-SPEC variant value written at the spec pointer, nor that the fork value must equal the spec's variant, so a worker can write anything inside the pointer.
step 3: seal final commit, remote readback, one-line inbox note; readback is named with no command proving the remote blob sha equals the local one, and the inbox note is not listed in target_files so the commit checker refuses it as an extra file.

## Deliverables (run verbatim, exit codes in results.txt)
deliverable 1: base_unchanged `echo '<base_sha256>  <base_file>' | sha256sum -c -` — good input exit 0, base edited exit 1, unfilled tokens exit 1; check_types reports DEFECT "check is prose, not a command" because `echo` is not an allowed prefix, so the type is not lint-clean — planted-fail: none passes wrongly at run time; the defect is the lint refusal (wrap as `bash -c "…"` or `sha256sum -c <base_file>.sha256`).
deliverable 2: diff_scope `json_checks.py diff-scope <base_file> <fork_file> <pointer>` — good fork (B057 /unit/beats/0/audio) exit 0, sibling beat edited exit 1, unit name tampered exit 1 — planted-fail: fork identical to base (forks nothing) exit 0, fork_file == base_file exit 0, pointer `/unit` with the whole unit rewritten exit 0, pointer `/` exit 0; needs a "differs at pointer" half (`! json_checks.py eq` or diff-scope plus a non-empty diff) and the pointer bound to AB-SPEC's pointer at a depth no shallower than a beat or scene element.
deliverable 3: hq_note `grep -q '[^[:space:]]' …submit.md` — real note exit 0, empty exit 1 — planted-fail: a note containing only "." exits 0, and the note path is absent from target_files so it is not in the declared commit.

## Readiness and inputs
deps: AB-SPEC produces the spec (DONE at sha, real producer, v2); AB-BUILD is the composite that expects AB-FORK children (`children --all-done --expect-types AB-FORK`), but AB-FORK names no parent_instance requirement, so a fork minted outside a build is never counted by AB-BUILD and AB-PICK's "every variant scored" has no producer — no type scores a fork.
standards: none injected (standards_groups []); a fork of a unit file should inject structure — S3 (flat scenes[]/beats[] linked by beat.scene_id) and S2 (audio the only stored time, visual times anchored in the same unit) are exactly what a fork must not break, and S1 (every decision in JSON) is why the variant lives in the fork file.

## Four lenses
- category: ab/readiness is right; it is an atomic child of AB-BUILD and should say so (parent AB-BUILD) instead of standing alone.
- video-agnostic: clean, no video names or numbers; check_types finds no video token.
- compartment: `unit` is right for the file, but the pointer has no minimum depth, so a "fork" of the whole unit (pointer /unit) passes — the compartment the variant lives in should be scene or beat, named in AB-SPEC.
- information flow: `A/B` is right; locked unit files are not written (only the fork file is new), which honours "locked units change only through A/B" — good. The flow breaks downstream: nothing scores the fork for AB-PICK.

verdict: change
change: diff_scope proves the fork differs at the pointer (add `! python3 plans/core/jobs/json_checks.py eq <fork_file> <pointer> <base value>` or a non-empty diff) and refuses fork_file == base_file and pointers shallower than /unit/beats/<i> or /unit/scenes/<i>
change: deliverable 1 written as a lint-clean command (`bash -c "echo '<base_sha256>  <base_file>' | sha256sum -c -"`), so check_types reaches 0 defects for AB-FORK
change: standards_groups [structure] (S1 S2 S3), parent_instance = AB-BUILD instance, the hq note path in target_files and its check refusing notes under ~20 characters, and step 2 defines the fork as base copy + spec variant value at the spec pointer, scored for AB-PICK
