# PDF-SEG-IMAGE deep review r2 — Ravi, 2026-12-15
type: PDF-SEG-IMAGE v2 (Noema, written_by: Noema, version: 2 verified in file) · method: whole file + r1 + TEMPLATE.md read, planted inputs run in /tmp/sz1228, exit codes below

## r1 change lines vs v2
r1-1 deliverables name segment pages, check page count from panels_per_page, every panel placed, lettering present; segments check removed: HALF. Segments check gone and deliverables 1–2 read <pages_file>, but lettering is still checked by nothing: output promises "lettering present per balloon" and step 2 promises bold keywords and balloons never covering the picture, yet no deliverable reads a balloon, a letter, or an image.
r1-2 compartment segment not unit, side_chats role lanes only: DONE. compartment: segment, side_chats [builder, reviewer].
r1-3a hq note into target_files with test -s: HALF. Check is now grep for a non-space character, stronger than test -s (empty and whitespace-only refuse, run below), but nothing requires the note or <pages_file> to be listed in target_files, so section 4 "commit touches exactly target_files" can pass on a commit omitting both.
r1-3b ready_when names PDF-PANEL-IMAGE instances DONE at sha: DONE verbatim ("depends_on PDF-PANEL-IMAGE instances DONE at shas for every panel in segment").

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, unchanged from v1; still no command or checker named that decides the winner when two claims land, so the race r1 flagged is still prose.
step 2: place panels, dyslexic-friendly lettering keywords bold, balloons never cover picture in about 4 minutes with no panel-count bound; the step's lettering promises have no deliverable, and panel order on the page is never stated, so a scrambled reading order satisfies every check (run below).
step 3: seal final commit, remote readback, one-line inbox note, unchanged from v1; readback still named with no command proving the remote copy matches the sealed sha.

deliverable 1: panels_placed jq sort-equality of placed panel_ids against <panel_ids> — planted-fail: missing panel exit 1, good placement exit 0, both run; but scrambled order [p5,p4,p3,p2]+[p1] passes exit 0 (sort erases reading order), empty pages with empty panel_ids passes exit 0, no lettering/balloon field is read so unlettered pages pass, and panel_ids fill format is unspecified so a comma list makes --argjson exit 2 on a good file.
deliverable 2: page_count jq ceil(ids/panels_per_page) — planted-fail: 2 panels on 1 page against 5 ids exit 1, good 5 ids/ppp 4/2 pages exit 0, run; but distribution is unchecked: pages [5 panels, 0 panels] passes exit 0 though page 1 breaks the at-most-4 rule, and panels_per_page is an instance fill bound to no standard, so one page of 5 with fill 99 passes exit 0.
deliverable 3: hq_note grep non-space — planted-fail: empty note exit 1, whitespace-only note exit 1, run; but a one-character note "x" passes exit 0 and the note path is not required in target_files.

standards: transcript T1 (locked words the balloons must carry) injected via standards_groups [transcript, visual] but consumed by no check; visual V7 panels_per_page=4 reaches the check only as an unbound instance fill (fill 99 passes, run above) and V5 lettering (handwritten dyslexia-friendly, at most two balloons, never covering the picture) is promised in step 2 and output with no check reading it.
deps: PDF-PANEL-IMAGE produces the panel images placed here, DONE instances at shas now named in ready_when; panels_per_page standard has no producing type or standards sha named, and downstream PDF-ASSEMBLE ready_when depends on this type DONE for every segment but consumes segment pages whose schema (pages[].panel_ids) is defined nowhere outside this check.

## Four lenses
category: atomic builder in pdf group is right and 6 min / bucket 10 / kill 20 fits the contract, but subgroup "readiness" mislabels a production placement job, and step 2 is unbounded in panel count for its 4 minutes.
video-agnostic: no video or unit names in front matter, but section 2 names "Hadi ARC/walkthrough" as context, this video's story material inside a reusable type, and the panels_per_page value arrives as a fill instead of being read from injected standards.
compartment: segment is correct now and nothing reaches into unit or scene files, but pages carry only panel_ids, so balloon lettering has no compartment home in the produced file and PDF-ASSEMBLE cannot be proven to assemble lettered pages.
information flow: transcript->PDF is the right label and flow PDF-PANEL-IMAGE -> segment pages -> PDF-ASSEMBLE is named at both ends, except lettering flows in as a promise and out as nothing checkable, and the standard value flows in unbound.

verdict: change
change: add a lettering deliverable check on <pages_file> (every panel carries its balloons with non-empty lettering, keywords marked) or drop "lettering present per balloon" from output; reviewer-only proof does not meet the deterministic done-check section 4 claims
change: deliverable 1 compare placed ids in order, not sorted, and refuse empty panel_ids; deliverable 2 also refuse any page holding more than panels_per_page panels, since [5,0] passes today
change: bind panels_per_page to the injected V7 standard (read it from standards at claim, STOP if missing) instead of a free instance fill, and state panel_ids fill format as a JSON array literal for --argjson
change: require target_files at mint to include <pages_file> and the hq note path, and remove "Hadi ARC/walkthrough" from section 2 context
