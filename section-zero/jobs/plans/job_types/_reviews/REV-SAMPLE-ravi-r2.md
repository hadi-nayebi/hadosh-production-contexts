# REV-SAMPLE deep review r2 — Ravi, 2026-12-15 (v2)
type: REV-SAMPLE v2 (Noema), read from fresh git muse/sz-jobs FETCH_HEAD 69192b78 (local polish copy is still v1) · method: whole file read, every check run verbatim on a real-shape sample record over REV-ROW verdicts for B057/B058, plus r1 and new planted inputs, and the jobs.py placeholder substitution reproduced · evidence: ~/workspace/section-zero/review_evidence/r2/REV-SAMPLE/run.sh, ~/workspace/section-zero/review_evidence/r2/REV-SAMPLE/results.txt, ~/workspace/section-zero/review_evidence/r2/check_types_v2.txt

## r1 findings, status in v2
- r1 no deliverable holds sample, rate or decisions → half fixed: deliverable 1 binds the sampled ids to the minted list and requires `agree` to be a number; the rate is unchecked against the sample size and dispute decisions are not checked at all.
- r1 deliverable 1 `$BEFORE_DIR/$AFTER_DIR` + `<target>` → fixed: tokens are instance_fill keys.
- r1 ready_when "done jobs sample" with no rule or window → half fixed: ready_when now names "REV-ROW window present with sample rule and seed in source", but it is prose — no `depends_on … DONE at sha`, and no command derives the sample from rule + seed, so the minter can still cherry-pick the ids.
- r1 standards injected but read by no check → not fixed: visual and audio are injected, no check or step reads them.
- r1 hq note empty / not in target_files → half fixed: empty exits 1, "." exits 0, note not in target_files.
- r1 claim and readback with no command → not fixed: steps 1 and 3 unchanged.

## Body steps
step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the winner rule is named with no jobs.py claim command, and the do_not_pick rule says "maker would review own work" without naming that the sampler must also differ from the original REV-ROW reviewer of every sampled verdict.
step 2: sample yes verdicts, re-verify, adjudicate disagreements with evidence in 7 minutes; the sampler re-checks and then adjudicates its own disagreement with the first reviewer — one party decides its own dispute; a disagreement should go to the lead or a third non-maker, and re-verify should mean re-running each deliverable check of the reviewed instance at its sha, as REV-ROW does.
step 3: seal final commit, remote readback, one-line inbox note; readback named with no command, the note path not in target_files.

## Deliverables (run verbatim, exit codes in results.txt)
deliverable 1: sample `jq -e --argjson ids <sample_ids> '([.samples[].id]|sort)==($ids|sort) and (.agree|type=="number")' <sample_record>` — good record with ids shell-quoted exit 0, r1 plant fewer ids exit 1; the same good record with `<sample_ids>` substituted the way jobs.py does it (plain str(), no quoting) exits 2 "invalid JSON text passed to --argjson", so correct work fails unless the minter hand-quotes — planted-fail: agree 999 with 2 samples exits 0, agree -3 exits 0, a disagreement with no decision recorded and agree 2 exits 0, a duplicated id exits 0.
deliverable 2: hq_note `grep -q '[^[:space:]]' …submit.md` — real note exit 0 — planted-fail: a note of "." exits 0, and the note path is not in target_files.

## Readiness and inputs
deps: REV-ROW produces the verdicts (v1 still: Markdown verdict files with `verdict: effective|not-effective` and `check N: exit N` lines); REV-SAMPLE says "yes verdicts" while REV-ROW's vocabulary is `effective`, and REV-SAMPLE's ready_when names no REV-ROW instance DONE at sha, only a "window" no type produces — the window (which REV-ROW instances, which hour) has no producing type.
standards: visual (V2 real 3D only, V6 background belongs to the scene) and audio (A2 one take per beat, A3 sound-effect rule) are injected because sampled verdicts can be visual or audio rows, but no step or check reads them; a re-check that disagrees should cite the standard id it applies (e.g. "V2 violated"), which the record shape does not require.

## Four lenses
- category: review/readiness, role reviewer is right; default_lane builder contradicts role reviewer and filter_tags carries "transcript-or-pdf-ready", which is not a review tag.
- video-agnostic: clean, no video names or numbers.
- compartment: `none` is right — a sample spans instances, not a compartment.
- information flow: `review` is right; nothing is written into units. The output feeds reviewer trust (the 1/5 rule in review_method), but no field records which REV-ROW maker each sample judged, so the result cannot move that maker's score.

verdict: change
change: deliverable 1 takes ids from a file (`python3 plans/core/jobs/json_checks.py ids <sample_record> /samples --equal <sample_ids_file>`) or quotes the token (`--argjson ids '<sample_ids>'`), so a correct record minted by jobs.py exits 0
change: deliverable 1 also requires `.agree == ([.samples[]|select(.recheck==.original)]|length)`, unique ids, every sample with non-empty evidence, and every disagreement carrying `dispute.decided` by a party other than the sampler (lead or third non-maker)
change: ready_when "depends_on REV-ROW instances DONE at sha; sample ids derived by a seeded command from rule+seed (recomputed in the check)", default_lane reviewer, the hq note in target_files with a check that refuses "." notes
