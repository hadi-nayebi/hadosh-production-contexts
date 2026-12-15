# PDF-LEGIBILITY deep review r2 — Ravi, 2026-12-15
type: PDF-LEGIBILITY v2 (Noema, written_by: Noema, version: 2 verified in file) · method: whole file + r1 + TEMPLATE.md read, planted inputs run in /tmp/sz1228, exit codes below

## r1 change lines vs v2
r1-1 deliverable is the checklist naming PDF sha, every panel, pass/fail per panel with the failing rule, a fail naming its fix type: HALF. Deliverable 1 now checks pdf_sha, panel set, and fail-implies-fix_type, but the rule is checked by nothing: a checklist with no rule field on any panel passes exit 0 (run below), though output promises "pass or fail with rule and fix type".
r1-2a reader must not be the PDF maker: HALF. ready_when says "reader is not maker", but no fill carries the maker (no chain_makers, no maker_run in instance fields), so nothing at claim or check can enforce it; it is prose a maker can claim past.
r1-2b compartment unit, side_chats role lanes only: DONE. compartment: unit, side_chats [builder, reviewer].
r1-3a hq note into target_files with test -s: HALF. Check is now grep for a non-space character (empty and whitespace-only refuse, run below), but nothing requires the note or <checklist_file> in target_files.
r1-3b ready_when names PDF-ASSEMBLE instance DONE at sha: DONE verbatim.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, unchanged from v1; still no command deciding the claim race, and no step verifies the reader differs from the PDF maker before the read starts.
step 2: read at phone size, balloon coverage, contrast in about 3 minutes for a whole unit PDF with no panel-count bound; no phone-size rendering step or tool is named, so "phone size" is whatever the reader happened to look at, and the checklist schema the check expects (pdf_sha, panels[].panel_id/verdict/fix_type) is stated nowhere in the body.
step 3: seal final commit, remote readback, one-line inbox note, unchanged from v1; readback named with no command proving the remote copy matches the sealed sha.

deliverable 1: checklist jq (pdf_sha matches, panel set equals <panel_ids>, every fail has non-null fix_type) — planted-fail: wrong sha exit 1, fail without fix_type exit 1, good checklist exit 0, all run; but no-rule checklist passes exit 0, fail with fix_type "" passes exit 0, verdict missing or "banana" passes exit 0 (only literal "fail" is inspected, so an all-garbage checklist is a pass), empty panels with empty panel_ids passes exit 0, and fill formats are unspecified so a quoted pdf_sha fill fails a good checklist exit 1 and a comma panel_ids list breaks --argjson.
deliverable 2: hq_note grep non-space — planted-fail: empty note exit 1, whitespace-only note exit 1, run; but a one-character note "x" passes exit 0 and the note path is not required in target_files.

standards: transcript T1 injected via standards_groups [transcript, visual] but consumed by no check; visual V5 lettering (never covering the picture) and V7 panels_per_page are the rules step 2 judges, yet the checklist is not required to cite any standard id per panel, so a fail cannot be traced to the standard it broke and PDF-RAISE10 downstream gets a fix_type with no rule behind it.
deps: PDF-ASSEMBLE produces the PDF judged here, DONE instance at sha now named in ready_when; panel_ids and pdf_sha fills have no named producer or format (the assembled PDF's panel list and recorded sha are PDF-ASSEMBLE outputs that type does not yet record), and downstream PDF-RAISE10 ready_when depends on this type DONE at the source PDF sha, which only holds if pdf_sha here is the real sha.

## Four lenses
category: atomic builder in pdf group, 5 min / bucket 5 / kill 10 fits the contract, but subgroup "readiness" mislabels a judgement job and role builder is wrong for a non-maker read (reviewer lane exists in side_chats; default_lane still says builder).
video-agnostic: no video or unit names in front matter, but section 2 names "Hadi ARC/walkthrough" as context, this video's story material inside a reusable type.
compartment: unit is correct for a whole-PDF read and the checklist sits at unit depth, but panels are referenced by bare panel_id with no segment qualifier, so ids reused across segments would collide in the sort-equality.
information flow: transcript->PDF is the right label and PDF-ASSEMBLE -> checklist -> PDF-RAISE10 is named, except the maker identity needed for the non-maker rule flows in from nowhere and the rule citation flows out to nowhere.

verdict: change
change: deliverable 1 require verdict in {pass, fail} on every panel, a non-empty rule citing a standard id on every panel, and non-empty fix_type on fails; refuse empty panel_ids, since garbage-verdict and no-rule checklists pass exit 0 today
change: enforce reader-is-not-maker mechanically: carry chain_makers or maker_run as a fill (as PDF-FRESH-CHECK does) and refuse claim/check when the reader matches, instead of ready_when prose
change: state the checklist schema and fill formats in the body (pdf_sha unquoted hex for --arg, panel_ids a JSON array literal for --argjson, panel_id segment-qualified), and name the phone-size rendering step step 2 judges from
change: require target_files at mint to include <checklist_file> and the hq note path, set default_lane reviewer, and remove "Hadi ARC/walkthrough" from section 2 context
