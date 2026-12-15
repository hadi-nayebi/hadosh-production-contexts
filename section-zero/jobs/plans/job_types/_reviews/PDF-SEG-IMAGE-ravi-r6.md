# PDF-SEG-IMAGE review r6 — Ravi, 2026-12-15
type: PDF-SEG-IMAGE v6
Convergence round (r-821): re-check the r5 change line + regression of every v6 deliverable. Lock claimed by ravi stream rev-1; planted pages files in ~/workspace/scratch/revpile/PDF-SEG-IMAGE/ (panel_ids ["p1".."p5"], panels_per_page 4, p4 silent), placeholders substituted with jobs.py substitute() via ~/workspace/scratch/revpile/w1/h.py, run from ~/workspace/section-zero/polish.

## Prior change lines vs v6
r5 change (bold regex non-space + balloons[]? in last clause): DONE — lettering regex is now `\*\*[^*[:space:]][^*]*\*\*`; planted lettering "** **" exit 1 (passed v5); the last clause uses `.pages[].balloons[]?`, so an all-silent page omitting the balloons key exits 0 cleanly (was jq exit 5 in v5).

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint refuses target_files missing deliverable/note paths — runnable.
step 2: Place panels in panel_ids order (mint STOP on duplicates), panels_per_page from injected V7 (STOP if missing), balloons carry panel_id + **bold** lettering on their panel's page, at most two per panel (V5), lettered xor silent, picture coverage honestly reviewer-judged — all machine-checkable parts are checked.
step 3: Seal final commit, `git show FETCH_HEAD:<path> | cmp - <path>` readback, submit note with instance/result — runnable.

deliverable 1: panels_placed jq order/uniqueness — planted-fail: good exit 0; scrambled p2,p1 order exit 1; duplicate panel_ids fill exit 1; empty fill exit 1.
deliverable 2: page_count jq ceil(n/ppp), no empty/over-full page — planted-fail: good (2 pages for 5 panels at 4) exit 0; all five on one page exit 1; extra empty page exit 1.
deliverable 3: lettering jq coverage — planted-fail: good exit 0; unknown p99 balloon exit 1; balloon on the wrong page exit 1; silent-and-lettered p4 exit 1; three balloons on p1 exit 1; lettering without bold exit 1; "** **" exit 1; balloon without panel_id exit 1; panels neither lettered nor silent exit 1; all-silent page without balloons key exit 0 (correct input, no jq error).
deliverable 4: hq_note container_checks note --keys result — planted-fail: instance+result note exit 0; empty note exit 1.

standards: transcript T1 (balloon text from the locked transcript); visual V5 (≤2 balloons, bold keyword lettering), V7 (panels_per_page, STOP if missing); T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-PANEL-IMAGE produces the panel images (ready_when); consumers PDF-ASSEMBLE (panel_count from pages[].panel_ids) and PDF-LEGIBILITY (panel_ids, chain_makers); all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, pdf/production, 6 min bucket 10 kill 20 — fits.
video-agnostic: clean — no video names or numbers; panels_per_page injected from standards, not written in the type.
compartment: segment is right; one pages file per segment, panels are its children.
information flow: transcript->PDF; panel ids from the PDF-PANEL-IMAGE mint, lettering coverage exact against them, page math from the standard.

The r5 change line is fixed (planted runs above with exit codes), no regression across 4 deliverables.
verdict: accept
