# PDF-SEG-IMAGE deep review r3 — Ravi, 2026-12-15
type: PDF-SEG-IMAGE v3
method: whole v3 read vs r2 (of v2); every deliverable check run on planted good/bad inputs in ~/workspace/scratch/tldr1312-b/PDF-SEG-IMAGE/. Credit: nearly all r2 fixes landed — lettering deliverable exists, placed ids compare in order, empty panel_ids refused, over-full and empty pages refused, panels_per_page read from injected V7 with STOP, panel_ids stated as JSON array literal, mint rule requires target_files to carry deliverables + note, subgroup production, video-specific context gone. Lettering depth and duplicate ids remain.

step 1: claim via jobs.py claim, claimed_by/at commit before work, mint rule target_files includes every deliverable path + note path; sound, race loser stops on the command exit code.
step 2: place panels in panel_ids order, panels_per_page from injected V7 standard STOP if missing, dyslexic-friendly lettering keywords bold, lettering recorded per balloon, balloons never cover picture; the bold-keyword and never-cover promises still have no check, and balloons are recorded per page, never tied to the panel they letter.
step 3: seal final commit, git show FETCH_HEAD readback cmp per target file, submit note with instance + result lines; sound, though readback does not re-run the jq checks at remote head.

deliverable 1: panels_placed ordered equality — planted-fail: good order exit 0, scrambled [p5,p4,p3,p2,p1] exit 1, empty panel_ids exit 1, all run. But a duplicate-id fill ["p1","p1","p2","p3"] with matching pages exits 0: uniqueness is never checked, so one panel placed twice and another dropped passes if the fill itself repeats.
deliverable 2: page_count ceil + per-page bounds — planted-fail: good 5 ids / ppp 4 / 2 pages exit 0, one over-full page of 5 exit 1, an empty middle page exit 1, all run; this check is now honest.
deliverable 3: lettering non-empty per balloon — planted-fail: empty lettering string exit 1, good lettering exit 0, run. But one balloon with lettering "x" on page 1 and zero balloons on page 2 passes all three jq checks exit 0 for 5 panels: lettering is proven per balloon that exists, never per panel, bold keywords are unchecked, and no balloon names its panel.
deliverable 4: container_checks note --instance --keys result — planted-fail: note naming INST-2 with result line exit 0, empty note exit 1, both run; honest.

standards: transcript T1 (locked words the balloons must carry — injected but lettering text is tied to no transcript line); visual V7 panels_per_page=4 (now correctly bound from injected standard, STOP if missing), V5 (stable style, handwritten dyslexia-friendly lettering, balloons never covering picture — bold/cover/at-most-two-balloons parts promised in step 2, checked by nothing). standards_groups [transcript, visual] is the right pair.
deps: PDF-PANEL-IMAGE produces every panel placed here, DONE instances at shas named in ready_when; PDF-ASSEMBLE consumes the segment pages downstream. Both ids are in ASSIGNMENT.md; the pages[].panel_ids + pages[].balloons schema is still defined only inside these checks, so PDF-ASSEMBLE inherits it implicitly.

Lenses:
- category: atomic builder, pdf/production, 6 min bucket 10 kill 20 — right shape; step 2 is still unbounded in panel count for its 4 minutes.
- video-agnostic: clean now; no video names, panels_per_page arrives from the injected standard, not a free fill.
- compartment: segment is correct and nothing reaches into unit/scene files, but balloons hang off pages rather than panels, so lettering has no panel-level home in the produced file.
- information flow: transcript->PDF right, PDF-PANEL-IMAGE -> segment pages -> PDF-ASSEMBLE named at both ends; panel order and page geometry now flow through checks, lettering still flows in as a promise and out as one non-empty string.

verdict: change
change: tie lettering to panels — each balloon names its panel_id (or balloons nest under panels) and the check requires every panel lettered or explicitly silent, so the planted one-balloon-for-five-panels file refuses; check bold keyword marking or drop it from step 2
change: deliverable 1 also requires panel_ids unique (($ids|unique|length)==($ids|length)) so a duplicate-id fill refuses
