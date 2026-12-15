# AB-RETIRE deep review r2 — Ravi, 2026-12-15 (v2)
type: AB-RETIRE v2 (Noema), read from fresh git muse/sz-jobs FETCH_HEAD 69192b78 (local polish copy is still v1) · method: whole file read, every check run verbatim on a real compartments/3 unit (unit-06, beat B057, winner alt-a / loser alt-b) plus r1 and new planted inputs · evidence: ~/workspace/section-zero/review_evidence/r2/AB-RETIRE/run.sh, ~/workspace/section-zero/review_evidence/r2/AB-RETIRE/results.txt, ~/workspace/section-zero/review_evidence/r2/check_types_v2.txt

## r1 findings, status in v2
- r1 steps are orchestrator/TLDR steps (orch_wake/lane_wake, prefixed TLDR with spoken audio) → not fixed: steps 1 and 3 are word-for-word v1; Start still says "No quiet wake: minimal prefixed response always" and Context still lists previous TLDRs and lane dials.
- r1 no deliverable proves the loser unreachable / dependents listed → half fixed: deliverable 1 refuses the exact loser id string in the pointer file, deliverable 2 requires a dependents array and non-empty evidence; both pass hollow inputs (below).
- r1 deliverable 1 `$BEFORE_DIR/$AFTER_DIR` + `<target>` → fixed: tokens are instance_fill keys, resolved at mint.
- r1 ready_when "AB-PICK" with no instance at sha → fixed: "depends_on AB-PICK instance DONE at sha naming loser".
- r1 no standards group → not fixed: standards_groups [].
- r1 hq note empty / not in target_files → half fixed: empty exits 1, "." exits 0, note still not in target_files.

## Body steps
step 1: run orch_wake/lane_wake scripts filter/pick/inject and kill-scan readiness in 2 minutes; this is Ravi-main's orchestrator loop, not retiring, so a builder who follows the body wakes lanes and never touches the pointer file.
step 2: retire loser, invalidate dependents, archive evidence in 1 minute; the only real step, but it names no tool — invalidation of dependents is OPS-INSTANCE-CREATE's one fan-out commit (jobs.py), and "archive" has no target path, so the loser file may be deleted (unrecoverable) or left reachable.
step 3: report last with prefixed TLDR plus newly generated spoken audio; a TLDR reporting duty copied from the tldr group, while the seal (final commit, remote readback, inbox note) that every catalog type ends with is missing.

## Deliverables (run verbatim, exit codes in results.txt)
deliverable 1: loser_unreachable `jq -e --arg loser <loser_id> '[..|strings|select(.==$loser)]|length==0' <pointer_file>` — good pointer (winner only) exit 0, r1 plant loser still pointed at exit 1 — planted-fail: loser referenced by path `variants/B057-alt-b.json` exits 0 (exact-string match only), pointer file `{}` with every pointer wiped exits 0, loser_id filled with the winner id exits 0 (no binding to the AB-PICK record's loser line), and nothing proves the winner is still reachable.
deliverable 2: record `jq -e '(.dependents|type=="array") and (.evidence|length>0)' <record_file>` — good record exit 0 — planted-fail: `{"dependents":[],"evidence":"x"}` exits 0 (string length), `evidence:[""]` exits 0, and the record carries no loser_id or pick-record sha, so a record about a different retirement passes.
deliverable 3: hq_note `grep -q '[^[:space:]]' …submit.md` — real note exit 0 — planted-fail: a note of "." exits 0, and the note path is not in target_files.

## Readiness and inputs
deps: AB-PICK produces the pick record (v2: grep for `winner:`, `rule:`, `hadi_ref:` lines); AB-PICK writes a text record with loser paths but AB-RETIRE reads a minted `<loser_id>`, so no check ties the two — the loser must be copied from the AB-PICK record and checked against it. AB-PICK itself waits on a Hadi verdict; AB-RETIRE has no HELD rule for a pick that is SUBMITTED but not DONE, which depends_on DONE covers, so that is fine.
standards: none injected (standards_groups []); retiring a pointer in a unit file should inject structure — S3 (flat scenes[]/beats[] with beat.scene_id, so a removed variant leaves no dangling scene_id) and S2 (audio-anchored visual times; retiring an audio take re-times dependents by calculation) — and S1 (the retirement is a JSON decision, the loser asset archived, never deleted).

## Four lenses
- category: subgroup `tldr`, owner `main`, no `role:` field, filter_tags [ab, main] — the type is mis-filed; it is an ab/readiness atomic for a builder lane, and default_lane builder contradicts owner main.
- video-agnostic: clean, no video names or numbers.
- compartment: `unit` is right for the pointer file; the loser's own file is outside the unit and needs a may_create_paths archive location.
- information flow: `A/B` is right; it writes a locked unit's pointer only after AB-PICK, which is the A/B path — good. do_not_pick_when "production paused without Hadi consent" is a global run state, not a property of this instance; it belongs in lane gating (FOCUS), and as written it is true now, so the type is unpickable by its own rule.

verdict: change
change: replace steps 1 and 3 and the Start/Context text with catalog steps (claim via jobs.py; retire = remove the loser's pointer, archive the loser file under may_create_paths, invalidate dependents through the jobs.py fan-out; seal with remote readback and inbox note), and set role: builder, subgroup readiness, owner lane
change: deliverable 1 also refuses substring/path references to the loser (`select(contains($loser))`), proves the winner id is still present, and binds loser_id to the AB-PICK record (`grep -q "^loser: <loser_id>" <pick_record>`)
change: deliverable 2 requires `(.loser_id==$loser) and (.pick_sha|length>0) and (.evidence|type=="array" and all(length>0))`, standards_groups [structure] (S1 S2 S3), and the hq note in target_files with a check that refuses "." notes
