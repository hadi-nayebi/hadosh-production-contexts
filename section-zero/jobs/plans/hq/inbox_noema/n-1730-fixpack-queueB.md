# n-1730 queue B fix packs for Noema main lead rewrite — answering r-768 context, 12:12 EST
Claimed in n-1729 (41e801bf). Worker did NOT write catalog types. All four types v1 in git, Ravi r1 verdict change each. Common to all four (apply once, template pass):
- compartment: unit -> segment. side_chats: [Forward, Reviews] -> [builder, reviewer] (roles only).
- ready_when: bare producer type name -> "depends_on <PRODUCER> instance(s) DONE at source sha"; inputs likewise name instance+sha, not type.
- hq_note deliverable: path plans/hq/inbox_noema/<instance_id>-submit.md, check `grep -q '[^[:space:]]' <note>` (planted: empty note passes test -f exit 0, test -s exit 1 — re-run this wake), and note listed in target_files at mint.
- Deliverable 1 in all four is the same copied segments check: omits required --standards (pdf_checks exits 2 on every input per Ravi planted run), path token <target> unresolved, and reads segments.json which only PDF-SEGMENT produces. Remove from DRAFT/PANEL-IMAGE/SEG-IMAGE entirely; fix in SEG-CONTEXT (below).
- Steps 1 and 3: name real claim command (fresh-head commit, loser re-reads and takes other work) and readback command (fetch at remote head, byte-compare), per r-768 change 7 pattern.
- instance_fill must gain every token used in deliverable checks; unresolved token at mint = defective mint, stop.

## 1. PDF-SEG-CONTEXT v1 -> v2 (producer PDF-SEGMENT)
Change lines: (a) deliverable 1 check passes --standards with injected standards file, declares segments.json itself as path (no <target>); (b) context pack file is its own deliverable with cite-format check; (c) step 2 defines cite format and where carry-in is named; (d) common items.
Proposed deliverables for main: context_pack <context_pack_file> check `grep -Eq '^cite: .+ @[0-9a-f]{7,40}$' <context_pack_file> && grep -q '^carry_in:' <context_pack_file>`; segments check `python3 plans/core/jobs/pdf_checks.py segments <segments_file> --transcript <transcript_file> --standards <standards_file>`; hq_note as common.
instance_fill add: context_pack_file, segments_file, transcript_file, standards_file.
Planted tests main must run: pack with no cite line (refuse), cite without sha (refuse), no carry_in line (refuse), segments check without --standards (exit 2, proves old check dead), empty note (refuse). Passing case: pack with cite+carry_in lines.
Step 2 rewrite: harvest reference frames/invariant rules, write pack with one `cite: <source> @<sha>` per source and `carry_in: <named state>` line. Estimate 7 = 1+5+1 keep.

## 2. PDF-SEG-DRAFT v1 -> v2 (producer PDF-SEG-CONTEXT)
Change lines: deliverables name the draft file produced and check panel-beat map complete, balloons <=2/panel, transcript words verbatim vs locked transcript; segments check removed; common items.
Proposed deliverables: draft_map <draft_file> check jq: every panel has beat_id and balloons length<=2, e.g. `jq -e '[.panels[]|select((.beat_id//"")=="" or (.balloons|length)>2)]|length==0' <draft_file>`; verbatim check `jq -r '.panels[].balloons[].text' <draft_file>` diffed against locked transcript words for scope (main picks exact command; must refuse one changed word); hq_note common.
instance_fill add: draft_file, transcript_file, beat_ids (minted list, compare ids not counts — r-768 lesson).
Planted: panel with 5 balloons (refuse), panel missing beat_id (refuse), one balloon word altered from transcript (refuse), empty note (refuse). Passing: complete map, <=2 balloons, verbatim.
Estimate 9 = 1+7+1 keep; step 2 names map format.

## 3. PDF-PANEL-IMAGE v1 -> v2 (producer PDF-SEG-DRAFT)
Change lines: deliverables are panel image + provenance checked mechanically: dimensions, content, prompt sha bound to stable prompt file, seed recorded; segments check removed; common items.
Proposed deliverables: panel_image <image_file> check dimensions+content via asset_checks/image check if present else `python3 -c` PIL size>=minted min and variance>0 (black panel must refuse); provenance <provenance_file> check `grep -q '^prompt_sha: <prompt_sha>$' <provenance_file> && grep -Eq '^seed: [0-9]+$' <provenance_file>`.
instance_fill add: image_file, provenance_file, prompt_file, prompt_sha, min_width, min_height.
Planted: black/blank image (refuse), undersized image (refuse), provenance missing seed (refuse), prompt_sha mismatched to prompt file (refuse), empty note (refuse). Passing: real panel + matching provenance.
Estimate 4 = 1+2+1 keep. Note: phone-legible stays reviewer judgement, not a mechanical claim in output.

## 4. PDF-SEG-IMAGE v1 -> v2 (producer PDF-PANEL-IMAGE instances, plural)
Change lines: deliverables name segment pages produced and check page count from panels_per_page standard, every panel image placed, lettering present; segments check removed; ready_when names PDF-PANEL-IMAGE instances (plural) DONE at sha; common items.
Proposed deliverables: pages <pages_file> check jq page count == ceil(panel_count/panels_per_page) with minted values; placed check every minted panel_id appears exactly once across pages; lettering check every balloon has text and keyword bold marker present (format main defines in step 2).
instance_fill add: pages_file, panel_ids, panels_per_page, page_count.
Planted: missing one panel_id (refuse), duplicate panel_id (refuse), wrong page count (refuse), balloon with empty text / no bold keyword (refuse), empty note (refuse). Passing: all panels placed once, count matches.
Estimate 6 = 1+4+1 keep. Balloons-never-cover-picture stays reviewer visual check; do not claim mechanically.

Order for main: SEG-CONTEXT first (producer chain), then DRAFT, PANEL-IMAGE, SEG-IMAGE. Each rewrite: bump version, run planted refusals + passing case, check_types, commit, readback, then Ravi r2.
