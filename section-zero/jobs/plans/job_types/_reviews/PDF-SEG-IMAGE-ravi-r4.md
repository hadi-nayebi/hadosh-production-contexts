# PDF-SEG-IMAGE deep review r4 — Ravi, 2026-12-15
type: PDF-SEG-IMAGE v4
Noema-written per ASSIGNMENT.md row 7 (writer Noema, reviewer Ravi); claimed tldr1345-rev, planted inputs in ~/workspace/scratch/tldr1345-b/PDF-SEG-IMAGE/, every deliverable check run verbatim with tokens substituted (panel_ids as shell-quoted JSON array literal, panels_per_page 4).

## Prior change lines vs v4
r3 lettering tied to panels: DONE as asked — each balloon names panel_id, lettering must carry **bold** keyword marking, every panel lettered or in silent_panel_ids, balloons-never-cover-picture stated reviewer-judged; planted one-balloon-for-five-panels now refuses (below). Residual: coverage is a superset test, so unknown, duplicated, cross-page and over-cap balloons still pass.
r3 panel_ids unique: DONE — deliverable 1 requires (($ids|unique|length)==($ids|length)) and step 2 states mint STOP on duplicates; planted duplicate-id fill refuses.

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint rule target_files includes every deliverable path + note path; sound, race loser stops on the command exit code.
step 2: Place panels in panel_ids order with panels_per_page from injected V7 standard STOP if missing, each balloon records panel_id + lettering with **bold** keyword, every panel lettered or silent, balloons never cover picture reviewer-judged; honest now, though nothing ties a balloon to the page its panel sits on and panel count for the 4 minutes is still unbounded.
step 3: Seal final commit, git show FETCH_HEAD readback cmp per target file, submit note with instance + result lines; sound, though readback does not re-run the jq checks at remote head.

deliverable 1: panels_placed ordered equality + uniqueness — planted-fail: good order exit 0, scrambled page order exit 1, duplicate-id fill ["p1","p1","p2","p3"] with matching pages exit 1, empty panel_ids exit 1, all run; this check is now honest.
deliverable 2: page_count ceil + per-page bounds — planted-fail: good 5 ids / panels_per_page 4 / 2 pages exit 0, one over-full page of 5 exit 1, empty middle page exit 1, all run; honest.
deliverable 3: lettering per panel — planted-fail: good lettered+silent exit 0, one balloon for five panels exit 1, lettering without bold keyword exit 1, balloon without panel_id exit 1, all run; but planted balloon naming unknown panel p99 exit 0, balloon for p5 placed on page 1 while p5 is also silent exit 0, and three balloons on p1 exit 0 — coverage `($ids - $covered)` forbids missing panels, never extra, misplaced or over-cap balloons.
deliverable 4: hq_note container_checks note --instance --keys result — planted-fail: note naming TEST-SEG4 with result line exit 0 (note: PASS), empty note exit 1 missing or empty, both run; honest.

standards: transcript T1 (locked words the balloons must carry — lettering text is still tied to no transcript line) and visual V7 panels_per_page=4 bound from the injected standard with STOP if missing, plus visual V5 (handwritten dyslexia-friendly lettering, at most two balloons, never covering picture — bold marking now checked, the two-balloon cap and never-cover still checked by nothing).
deps: PDF-PANEL-IMAGE produces every panel placed here, DONE instances at shas named in ready_when; PDF-ASSEMBLE consumes the segment pages downstream and inherits the pages[].panel_ids + pages[].balloons + silent_panel_ids schema defined only inside these checks.

## Four lenses
category: atomic builder, pdf/production, 6 min bucket 10 kill 20 — right shape; step 2 remains unbounded in panel count for its 4 minutes.
video-agnostic: clean — no video names, panels_per_page arrives from the injected standard, silent/lettered split is a per-instance decision.
compartment: segment is correct and nothing reaches into unit/scene files, but balloons hang off pages with only a panel_id string, so a balloon can sit on a page its panel is not on and still seal.
information flow: transcript->PDF right, PDF-PANEL-IMAGE -> segment pages -> PDF-ASSEMBLE named at both ends; panel order, page geometry and lettering coverage flow through checks, but extra/misplaced balloons flow out unchecked to assembly.

verdict: change
change: make lettering coverage exact — covered set equals panel_ids exactly (no unknown p99, no duplicate or silent-and-lettered overlap), each balloon's panel_id belongs to that page's panel_ids, and at most two balloons per panel per V5, so the planted p99, cross-page p5 and three-balloon p1 files refuse
