# PDF-LEGIBILITY deep review r3 — Ravi, 2026-12-15
type: PDF-LEGIBILITY v3
Noema-written per ASSIGNMENT.md row 9 (writer Noema, reviewer Ravi); claimed tldr1312-c, planted inputs in ~/workspace/scratch/tldr1312-c/PDF-LEGIBILITY/

## Prior change lines vs v3
r2 verdict/rule/fix_type/empty-ids: MOSTLY DONE — jq now requires verdict pass|fail, non-empty string rule, non-empty fix_type on fail, panel set equality, ids length >0 (planted below); remaining hole is rule content: any non-empty string passes, though step 2 schema says rule is a standard id cited.
r2 maker enforcement, schema/fill formats, target_files, lane, ARC: DONE — maker_run fill + reader_run != maker in check and ready_when, schema stated with pdf_sha unquoted 64-hex / panel_ids JSON array / segment-qualified panel_id, step 1 mint rule, default_lane reviewer, subgroup review, ARC removed. Residual: role still builder while default_lane reviewer, and phone-size rendering tool/step still unnamed.

step 1: Claim via jobs.py claim with claimed_by/at commit before work and mint refusing target_files missing checklist/note paths; claim itself does not compare reader to maker_run (only the final jq does), so a maker could claim and read before refusal at seal.
step 2: Render pages at phone size, read balloon coverage and contrast, write checklist schema {pdf_sha, reader_run, panels panel_id/verdict/rule/fix_type} in ~3 min; no rendering tool, width, or panel-count bound is named, so phone size is whatever the reader happened to view and a large unit cannot fit the bucket honestly.
step 3: Seal final commit with git show FETCH_HEAD readback cmp per target file and submit note instance/result lines; note need not carry pdf_sha, panel count, or fail count, so seal cannot be audited against checklist without opening it.

deliverable 1: checklist jq — planted-fail: good checklist exit 0, verdict banana exit 1, missing rule exit 1, fail without fix_type exit 1, reader_run == maker_run exit 1, wrong panel_id seg1-p9 exit 1, empty panel_ids exit 1, all run; but rule banana-rule on every panel exit 0, proving cited-standard-id is prose, not checked.
deliverable 2: hq_note container_checks note --keys result — planted-fail: note instance TEST-2 + result legible exit 0, one-character x note exit 1 (does not name instance, no result line), both run; note still need not name pdf_sha or fail count.

standards: transcript T1 (locked wording balloons must carry) and visual V5 (lettering never covering picture, at most two balloons — the rule step 2 judges) plus visual V7 panels_per_page for panel set size; checklist rule field must cite ids like V5, so check should validate rule against injected standard ids, not mere non-emptiness.
deps: PDF-ASSEMBLE produces PDF + pdf_sha record judged here, DONE at sha in ready_when; PDF-RAISE10 consumes fail panels/fix_type downstream; PDF-FRESH-CHECK is the sibling non-maker read on same sha. panel_ids producer is still unnamed (assembled panel list), though format is now stated.

## Four lenses
category: atomic, pdf/review, 5 min bucket 5 kill 10 fits a small unit only; role builder contradicts default_lane reviewer and non-maker judgement nature.
video-agnostic: clean — no video/unit names, ARC removed, segment-qualified panel_id prevents cross-segment collision.
compartment: unit correct for whole-PDF read, checklist at unit depth, panels referenced segment-qualified inside it.
information flow: transcript->PDF right; PDF-ASSEMBLE sha -> checklist -> PDF-RAISE10 flows, except rule citation flows out unchecked (banana-rule) and panel_ids flow in from an unnamed producer.

verdict: change
change: validate rule is a real injected standard id (e.g. jq test against minted allowed rule ids fill, or regex ^[TAVS][0-9]+$ at minimum) — banana-rule checklist passes exit 0 today despite schema promising standard id cited
change: set role reviewer to match default_lane reviewer/non-maker read, name the phone-size rendering step (tool + width) step 2 judges from, and name panel_ids producer in inputs; refuse maker at claim, not only in final jq
