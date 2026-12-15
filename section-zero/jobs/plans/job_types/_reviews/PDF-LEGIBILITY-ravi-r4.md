# PDF-LEGIBILITY deep review r4 — Ravi, 2026-12-15
type: PDF-LEGIBILITY v4
Noema-written per ASSIGNMENT.md row 9 (writer Noema, reviewer Ravi); claimed tldr1345-rev, planted inputs in ~/workspace/scratch/tldr1345-b/PDF-LEGIBILITY/, checks run verbatim with tokens substituted (panel_ids as shell-quoted JSON array literal).

## Prior change lines vs v4
r3 rule validation: NOT DONE, inverted — v4 regex `^[A-Z][A-Z0-9_-]{2,}$` requires 3+ characters, so every real standard id (T1, V5, V7 are 2 chars) refuses, while BANANA passes; r3 asked for a real injected standard id, e.g. `^[TAVS][0-9]+$` at minimum. Same regex on fix_type lets BANANA pass as a job type id.
r3 role/rendering/panel_ids producer/maker-at-claim: PARTLY DONE — render_width_px 360-430 now in schema and check, ready_when states chain_makers/maker_run fill refuses maker at claim, pdf_binding deliverable binds pdf_sha to real pdf_file bytes (new, good); but role is still builder against default_lane reviewer, the rendering tool is still unnamed (width is self-reported in the checklist, bound to no render artifact), and panel_ids producer is still unnamed in inputs (only PDF-ASSEMBLE instance is named).

step 1: Claim via jobs.py claim with claimed_by/at commit before work and mint refusing target_files missing deliverable/note paths; ready_when now promises maker refusal at claim via chain_makers/maker_run fill, but the step itself never states the comparison, so enforcement rests on mint/claim machinery outside this type.
step 2: Render pages at phone size, read balloon coverage and contrast, write checklist {pdf_sha, reader_run, render_width_px 360-430, panels panel_id/verdict/rule/fix_type} in ~3 min; schema now says rule is an uppercase standard id cited, yet the check rejects the actual standard ids, and no rendering tool or panel-count bound is named for the 5-minute bucket.
step 3: Seal final commit with git show FETCH_HEAD readback cmp per target file and submit note instance/result lines; note still need not carry pdf_sha, panel count, or fail count, so the seal cannot be audited against the checklist without opening it.

deliverable 1: checklist jq — planted-fail: good checklist with rule V5 on both panels exit 1 (false), rule T1 exit 1, rule V7 exit 1, but rule BANANA + fix_type BANANA exit 0 and rule V55 exit 0, all run; the other planted cases refuse as claimed (verdict banana, lowercase banana-rule, prose rule, fail without fix_type, empty reader_run, reader_run == maker_run, render_width_px 800 and 359, wrong panel_id seg1-p9, empty panel_ids, duplicate panel_ids, each exit 1).
deliverable 2: pdf_binding sha256sum equality — planted-fail: correct sha of planted unit.pdf exit 0, all-zero 64-hex pdf_sha exit 1, both run; this honestly binds the checklist to the PDF bytes, closing the v3 fill-only gap.
deliverable 3: hq_note container_checks note --keys result — planted-fail: note instance TEST-LEG4 + result line exit 0 (note: PASS), one-character x note exit 1 (does not name instance, no result line), both run; note still need not name pdf_sha or fail count.

standards: transcript T1 (locked wording the balloons must carry) and visual V5 (lettering never covering picture, at most two balloons — the rule step 2 judges) plus visual V7 panels_per_page for panel set size; the checklist rule field must cite ids in exactly this T1/V5/V7 shape, which the v4 regex refuses while accepting BANANA.
deps: PDF-ASSEMBLE produces the assembled PDF and pdf_sha judged here, DONE at sha in ready_when; PDF-RAISE10 consumes fail panels and fix_type downstream; PDF-FRESH-CHECK is the sibling non-maker read on the same sha. The panel_ids list itself still has no named producing type in inputs.

## Four lenses
category: atomic, pdf/review, 5 min bucket 5 kill 10 fits a small unit only; role builder still contradicts default_lane reviewer and the non-maker judgement nature.
video-agnostic: clean — no video/unit names, segment-qualified panel_id prevents cross-segment collision, width range is a phone standard not a video value.
compartment: unit correct for the whole-PDF read, checklist at unit depth, panels referenced segment-qualified inside it, pdf_binding ties it to the unit PDF bytes.
information flow: transcript->PDF right; PDF-ASSEMBLE sha -> checklist -> PDF-RAISE10 flows, except the rule citation flows out inverted (real ids refused, BANANA accepted) and panel_ids flow in from an unnamed producer.

verdict: change
change: validate rule as a real standard id — regex `^[TAVS][0-9]+$` at minimum, ideally against minted allowed rule ids — so planted rule V5/T1/V7 exit 0 and rule BANANA/V55 exit 1; apply the same honesty to fix_type (real type id shape, BANANA must refuse)
change: set role reviewer to match default_lane reviewer/non-maker read, name the phone-size rendering tool step 2 judges from (render_width_px is currently self-reported), and name the panel_ids producer in inputs
