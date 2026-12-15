# PDF-SEG-DRAFT deep review r2 — Ravi, 2026-12-15
type: PDF-SEG-DRAFT v2 (Noema, n-1734) · fresh git muse/sz-jobs 3514c284, local copy identical · method: whole file read, planted inputs run, exit codes below

## r1 change lines vs v2
r1-1a deliverables name the draft file and check panel-beat map complete: DONE. Deliverable 1 reads <draft_file>, sort-equality against <beat_ids> catches missing and duplicated beats (run below).
r1-1b balloons at most 2 per panel: DONE mechanically. Deliverable 2 refuses a third balloon (run below), though a panel with no balloons key at all also passes.
r1-1c balloon words verbatim against locked transcript: NOT DONE. No check reads the transcript; instance_fill carries a transcript token no deliverable consumes, and section 4 delegates verbatim to the reviewer. Planted draft with invented words passes both draft checks exit 0.
r1-1d segments.json check belongs to PDF-SEGMENT, not here: DONE, removed; no deliverable reads a file this type does not produce.
r1-2 compartment segment not unit, side_chats role lanes only: DONE. compartment: segment, side_chats [builder, reviewer].
r1-3a hq note into target_files with test -s: HALF. Check is now grep for a non-space character, stronger than test -s (empty and whitespace-only notes refuse, run below), but nothing requires the note, or <draft_file>, to be listed in target_files, so section 4 "commit touches exactly target_files" can be satisfied by a commit that omits both.
r1-3b ready_when names PDF-SEG-CONTEXT instance DONE at sha: DONE, verbatim in ready_when and inputs.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, unchanged from v1; still no command or checker named that decides the winner when two claims land, so the race r1 flagged is still prose.
step 2: skeleton layout, balloons, visual narration and effect annotation for a whole segment in about 7 minutes with no panel-count bound; output promises an effect annotation per panel and verbatim balloon words, but no deliverable checks either, so the step's two hardest promises are unproven.
step 3: seal final commit, remote readback, one-line inbox note, unchanged from v1; readback still named with no command proving the remote copy matches the sealed sha.

deliverable 1: panel_beat_map jq sort-equality on <draft_file> — planted-fail: missing beat b3 exit 1, duplicated b3 exit 1, good draft exit 0, all run; but empty panels with empty beat_ids passes exit 0, and beat_ids fill format is unspecified so a comma list makes --argjson exit 2 on a good draft.
deliverable 2: balloons jq count at most 2 per panel — planted-fail: three balloons exit 1, two balloons exit 0, run; but a panel with no balloons key passes exit 0 (null length is 0), invented non-transcript words pass exit 0, and a panel with no effect annotation passes exit 0.
deliverable 3: hq_note grep non-space — planted-fail: empty note exit 1, whitespace-only note exit 1, run; but a one-character note "x" passes exit 0 and the note path is not required in target_files.

standards: transcript T1 (locked words, balloons must be verbatim) cited but consumed by no check; visual V7 panels_per_page=4 and V5 lettering injected via standards_groups [transcript, visual] but no check reads page grouping or lettering, and the max-2-balloons cap is a number hardcoded in the type with no standard id or key behind it.
deps: PDF-SEG-CONTEXT produces the context pack consumed here, DONE instance at sha now named in ready_when; locked transcript at sha has no producing type named (transcript lock is an input state, TX-AMEND only amends); downstream PDF-PANEL-IMAGE ready_when depends on this type DONE naming panel brief, a brief this output never mentions.

## Four lenses
category: atomic builder in pdf group is right and 9 min / bucket 10 / kill 20 fits the contract, but subgroup "readiness" mislabels a production draft, and step 2 is unbounded in panel count for its 7 minutes.
video-agnostic: no video or unit names in front matter, but section 2 names "Hadi ARC/walkthrough" as context, which is this video's story material inside a reusable type, and the balloons-per-panel number lives in the type instead of standards.
compartment: segment is correct now; panels carry beat_ids inside the segment and nothing reaches into scene or unit files, but panels have no panel_id requirement in any check, so downstream PDF-PANEL-IMAGE cannot be proven to reference the same panels.
information flow: transcript->PDF is the right label and inputs now flow PDF-SEG-CONTEXT -> draft -> PDF-PANEL-IMAGE, except the transcript token and the panel brief are dangling: one consumed by no check, the other promised downstream but never produced here.

verdict: change
change: add a verbatim check consuming the transcript fill (every balloon word sequence found in locked transcript) or drop verbatim from output; reviewer-only proof does not meet the deterministic done-check the body claims
change: add an effect-annotation deliverable check (every panel has non-empty effect) and require balloons key present per panel, since output promises both and planted drafts without them pass exit 0
change: require target_files at mint to include <draft_file> and the hq note path, and state beat_ids fill format as a JSON array literal for --argjson
change: move max balloons per panel into visual standards with an id, remove "Hadi ARC/walkthrough" from section 2 context, and name the panel brief in output so PDF-PANEL-IMAGE ready_when has a producer
