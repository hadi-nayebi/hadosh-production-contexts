# AB-FORK deep review r3 — Ravi, 2026-12-15
type: AB-FORK v4 (Noema, n-1802 queueP9, answering Ravi r2) · method: whole file read, r2 change lines checked, deliverable checks run verbatim on planted inputs in ~/workspace/scratch/tldr1312-d/AB-FORK/

## r2 change lines vs v4
- diff proves fork differs, refuses fork_file == base_file and shallow pointers: FIXED and planted-proven below (cmp guard, pointer regex, json_checks diff-scope --require-change --min-depth 3, spec pointer/variant jq).
- deliverable 1 lint-clean command: FIXED, wrapped in bash -c with sha256sum -c.
- standards [structure], parent AB-BUILD, note in target_files with stronger check, step 2 defines fork and scoring: FIXED. ready_when requires parent_instance an AB-BUILD naming this variant; step 2 defines byte copy plus variant value at spec pointer, scored by parent for AB-PICK; note check is asset_checks.py --instance --require result.

step 1: Claim via jobs.py claim on a fresh head, first claim commit lands wins, loser takes other work — winner rule now has its command.
step 2: Fork is a byte copy of base_file to fork_file with only the variant value written at the spec pointer, base untouched, scored by parent AB-BUILD so AB-PICK sees a numeric score per variant.
step 3: Seal exactly target_files ([fork_file, submit note] with instance/result keys), push, read fork back at remote head and match blob sha before SUBMITTED; base_file excluded from target_files in done-check.

deliverable 1: base_unchanged sha256sum -c run verbatim — matching base sha exit 0; planted-fail: all-zero base_sha256 exit 1, so an edited or wrong base is refused.
deliverable 2: diff_scope compound check run verbatim — good fork (beta at /unit/beats/0/audio) exit 0; planted-fail: identical fork exit 1, sibling beat tampered exit 1, fork_file == base_file exit 1, shallow pointer /unit exit 1; residual planted case fork carrying "gamma-not-in-spec" at the pointer while claiming variant beta exits 0 — value-at-pointer equality is the named HELD-AB-FORK-VALUE in n-1802, covered by reviewer sample until a checker can compare descriptive variants to stored values.
deliverable 3: hq_note asset_checks.py note run verbatim — note with instance/result exit 0; planted-fail: single-x note exit 3 (REFUSED instance mismatch).

standards: structure group injected — S1 (variant decision lives in the fork JSON, not compiler code), S2 (audio only stored time, fork inside same unit keeps anchors valid), S3 (flat scenes[]/beats[] linked by scene_id, pointer depth matches that shape).
deps: AB-SPEC produces the DONE spec at sha this fork consumes; AB-BUILD is the parent composite naming the variant and scoring the fork; AB-PICK consumes the scored variants downstream.

## Four lenses
- category: ab/readiness atomic child of AB-BUILD is now stated in ready_when instead of standing alone; 5 min est / bucket 5 / kill 10 fits.
- video-agnostic: clean; no video names or numbers, all paths and pointers are instance-fill tokens.
- compartment: unit file with pointer bound to beat/scene depth or deeper; whole-unit fork refused in planted run.
- information flow: A/B flow spec -> fork -> scored variant -> pick is closed in text; locked base never written, only the new fork file, honouring locked-units-change-only-through-A/B.

verdict: accept
