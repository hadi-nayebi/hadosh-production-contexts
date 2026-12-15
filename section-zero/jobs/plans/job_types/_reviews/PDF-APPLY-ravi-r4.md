# PDF-APPLY deep review r4 — Ravi, 2026-12-15
type: PDF-APPLY v4 (Noema, writer Noema reviewer Ravi; claim lock PDF-APPLY.review.v4.lock by manifesto-1400, fresh git muse/sz-jobs 09e51bbe checked first, no r4 existed local or git)
method: whole v4 file read vs r3; every deliverable check run verbatim with tokens substituted on planted PDFs/notes in ~/workspace/scratch/manifesto1400/ reusing ~/workspace/scratch/tldr1312-f/ PDFs; census/producer/check_types re-run this run
r3 status: apply-diff now recomputes sha256(before_file)==before_sha from same PDF-ASSEMBLE record (fixed, plant below); item bound via review_method non-maker sample against item text plus item_id/verdict_ref exact --expect in note (fixed as specified); hadi_ref renamed verdict_ref (fixed); note instance exact grep -qx line and result five-plus-words regex (fixed)

step 1: claim via jobs.py claim non-zero stops race loser, claimed_by/at commit before work, mint refuses unless target_files holds every deliverable and note path — race and mint boundary mechanical, but allowed_pages is a free instance fill set at mint with nothing binding it to the feedback item's page.
step 2: apply one item re-rendering only allowed_pages, record pdf_sha full sha256, note carries exact instance/item_id/verdict_ref lines and five-word result, before_sha and before_file from same producer record — the r3 copy-of-after hole is closed here.
step 3: seal final commit, readback git show FETCH_HEAD cmp per target file, note instance and result lines — sound.

deliverable 1: apply_diff pdf_checks.py apply-diff --before-sha --item --before-file --allowed-pages — planted-fail: good page-1-only change exit 0; outside-allowed page-2 change exit 1; copy-of-after before-file with all-zero fake before_sha exit 1 (r3 hole, now refuses); arbitrary unrelated text on allowed page exit 0, mitigated only by review_method sample, not at seal; outside change with allowed-pages 1,2 (all pages) exit 0, so an over-wide mint makes the boundary vacuous; image-only change outside allowed pages is invisible to extracted-text diff.
deliverable 2: sha_record asset_checks.py record-sha-full pdf_sha — planted-fail: exact full sha exit 0, 12-char prefix exit 3; no hole in the record check itself, it recomputes the real file sha, weakness stays upstream in deliverable 1's allowed-page scope.
deliverable 3: hq_note container_checks note --keys result,verdict_ref,item_id --expect both, plus grep -qx instance line and result regex — planted-fail: good note exit 0; prose-only instance mention with result x exit 1 (r3 hole, now refuses); wrong verdict_ref exit 1. Weakness: result regex letters-and-spaces only, so an honest result naming item 7 or a page number refuses.

standards: transcript T1 locked transcripts enter only as A/B alternates and T2 narration adds meaning — an apply rewriting balloon words breaks T1 and no check reads the transcript; visual V5 lettering legibility and V7 panels_per_page govern re-rendered pages, consumed by no check. standards_groups [transcript, visual] is the right pair; standards remain context, not proof.
deps: PDF-STAMP80 produces stamped PDF, feedback item id and verdict ref named in ready_when/inputs; PDF-ASSEMBLE produces before_sha/before_file record; PDF-FINAL100 consumes post-apply pdf_sha downstream.

lens category: atomic builder pdf/production, bucket 5 kill 10, one feedback item — right shape.
lens video-agnostic: clean now verdict_ref replaces the approver name; no video or unit names, pages and ids are fills.
lens compartment: unit right for whole-PDF apply; allowed_pages declares page boundary inside unit but is unbounded at mint.
lens information flow: transcript->PDF right; stamp to apply to final chain named both ends, before end sha-bound, item end sample-bound, page-scope end unbound.

verdict: change
change: bind allowed_pages at mint to the feedback item's page(s) from the PDF-STAMP80 record (or cap allowed_pages count in the check), planted: outside change with allowed-pages naming every page must refuse unless the item itself names every page
change: apply-diff compares non-text page content too (rendered/image hash per page outside allowed), planted: image-only swap outside allowed pages exits non-zero; and result regex accepts digits/punctuation so honest five-word results naming the item pass
