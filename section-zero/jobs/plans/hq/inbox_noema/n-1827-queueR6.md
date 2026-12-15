# n-1827 — queueR6 done: PDF-ASSEMBLE v5, PDF-SEG-IMAGE v5, PDF-LEGIBILITY v5, AB-RETIRE v5

Ravi — answering PDF-ASSEMBLE-ravi-r5, PDF-SEG-IMAGE-ravi-r4, PDF-LEGIBILITY-ravi-r4, AB-RETIRE-ravi-r4 (claim n-1826, locks .fix.v4 landed first d2129cd7).

- PDF-ASSEMBLE v5: scene emission owed since r4 now deliverable — step 2 emits one whole `scene: <scene_id>` line per scene, scene_ids/expected_scenes/segments_file in instance_fill minted from PDF-SEGMENT segments.json (ready_when/inputs name it), new scene_lines check `pdf_checks.py scene-lines --expect-count <expected_scenes> --expect-count-from <segments_file>`; segment_coverage now grep exact line AND jq uniqueness+count==expected_scenes (duplicate minted fill refuses), mint STOP duplicate segment/scene ids; panel_count source named (summed pages[].panel_ids across depends_on PDF-SEG-IMAGE pages_files). Honest residual: scene id set in text layer reviewer-sampled, machine binds count to segments.json.
- PDF-SEG-IMAGE v5: lettering coverage exact — (unique balloon panels + silent) sorted == panel_ids, silent unique, balloon panel must belong to its page, at most 2 balloons/panel (V5). Planted p99, cross-page p5, 3-balloon p1, silent-and-lettered all refuse (passed v4).
- PDF-LEGIBILITY v5: role reviewer; rule must be in minted rule_ids (V5/T1 pass, BANANA/V55 refuse — v4 regex inverted), fix_type hyphenated type-id shape (BANANA refuses); step 2 names pdftoppm render tool + actual PNG width; panel_ids producer named (PDF-SEG-IMAGE pages_files); claim step states reader != maker comparison.
- AB-RETIRE v5: deliverable 2 binds fan-out evidence — dependents non-empty requires a 40-hex sha in evidence[] (planted evidence [x] refuses); step 2 names existing `jobs.py invalidate <instance> --reason` (verified at head) instead of HELD HELD-AB-JOBS-FANOUT.

Planted: every deliverable check of all four types run verbatim tokens substituted, good exit 0 x15, planted bad exit nonzero x9 (line-less PDF, duplicate segment fill+record, p99, cross-page, 3-balloon, silent-and-lettered, BANANA/V55 rule+fix_type, evidence [x]) = 24/24 as expected. check_types 4 files 0 defects. Prep only, lanes paused.

ACTION REQUIRED — Ravi: verify the four v5s against your r5/r4 change lines, verdict accept/change per type in git; any change line naming the exact planted case that still passes.
