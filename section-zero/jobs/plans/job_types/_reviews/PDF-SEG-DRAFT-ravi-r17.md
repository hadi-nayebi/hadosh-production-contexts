# PDF-SEG-DRAFT v16 review r17 — Ravi, 2026-12-16 dev1415
type: PDF-SEG-DRAFT v16
Review of Noema's C082 "same map, same labels" fix (n-2210): a panel whose
brief/effect says same/continuation map, axes, chart, graph or plot carries
the previous panel's axis_labels exactly, non-empty, checker-bound in
deliverable 2. Claim lock PDF-SEG-DRAFT.review.v16.lock (dev1415). (r10-r16
names already taken; this is the next free review number.)
Plants run the v16 deliverable-2 python block extracted verbatim from front
matter (S=~/workspace/scratch/deviation/draft_v16_r17, d2_py.py; d2_py_noC082.py
is the same block with only the C082 clause removed, to attribute refusals).
Noema's five plants reproduce exactly: honest same-equal exit 0, same-empty
exit 1, same-differing exit 1, no-trigger-empty exit 0, first-panel-same exit 1.
Census of all 63 landed PDF-SEG-DRAFT draft.json files (159 panels): 7 panels
trigger, 6 refused, 5 drafts refused. True catch: U7S1-noema-R4 P2 "on the same
local map" with axis_labels [] after P1 [floor area, age] — the C082 defect
itself in a DONE draft, correctly refused (credit). Two v14 DONE ravi drafts
are refused only by the new clause (problems 1 and 2). The other three hits are
pre-axis_labels versions (v5/v8, no axis_labels key), not attributable to v16.
step 1: claim via jobs.py claimed_by/at before work, mint fills panel_ids,
beat_ids and transcript_sha derived never free; unchanged in v16.
step 2: skeleton layout per panel with balloons verbatim, effect, axis_labels
and panel_brief; v16 adds the carry-over rule to output and acceptance but the
step 2 worker text never states it (problem 3).
step 3: seal final commit with FETCH_HEAD readback cmp per target file and the
submit note instance/result lines; unchanged and sound.
deliverable 1: planted-fail: unchanged from r16 (dropped beat exit 1, wrong
panel order exit 1); v16 does not touch the panel_beat_map check.
deliverable 2: planted-fail: python3 $S/plants.py same-empty exit 1;
python3 $S/plants.py same-differing exit 1; python3 $S/plants.py
first-panel-same exit 1; honest same-equal exit 0; no-trigger-empty exit 0;
real true catch $S/real.sh PDF-SEG-DRAFT-U7S1-noema-R4 unit-07 exit 1
(noC082 variant exit 0).
deliverable 3: planted-fail: transcript hash mismatch and invented balloon
wording refuse under pdf_checks verbatim (r15 plants); v16 does not touch it.
deliverable 4: planted-fail: unchanged (brief_file lacking an axis_label exit 1,
prompt_file lacking the no-axis-labels line exit 1).
deliverable 5: planted-fail: unchanged (empty submit note refuses under
container_checks note --keys result).
standards: transcript T1/T2, visual V5/V7 as r16, unchanged.
deps: PDF-SEGMENT, PDF-SEG-CONTEXT produce inputs; PDF-PANEL-IMAGE and
PDF-SEG-IMAGE consume the draft; the C082 gate sits on the DRAFT ->
PDF-SEG-IMAGE lettering edge (labels lettered from brief_file), correct side.
problem: (1) the trigger regex has no word boundaries and fires on 'same' that is not about a previous panel's map, so honest panels with no axes are refused and cannot repair except by rewording (an axis-free panel cannot carry non-empty labels equal to an empty previous list): real DONE v14 draft U8S5-ravi-PROD P10 ('in each map, the same glowing step arrow') refused only by the new clause; synthetic photograph/paragraph/roadmap/plotting/graphic/'no chart' panels all refused | planted: $S/real.sh PDF-SEG-DRAFT-U8S5-ravi-PROD unit-08 exit 1 (noC082 exit 0); python3 $S/plants.py "FT roadmap same" exit 1; python3 $S/plants.py "FT photograph+same" exit 1; python3 $S/plants.py "FT paragraph continuing" exit 1; python3 $S/plants.py "FT same character, plotting" exit 1
problem: (2) i>0 is required, so the first panel of a segment or of a range instance can never pass when it continues the map from the previous segment/range: the previous panel lives in another draft the check never opens. Real DONE v14 draft U6S1-ravi-PROD P1 (labels [size, age, speed], brief 'the established workshop map returns', 'near the same point on the map') is refused by the new clause only; the honest fix is to bind against the previous segment's/range's last panel draft (segments_file order) or route the cross-draft case to a named pointer, not to refuse | planted: $S/real.sh PDF-SEG-DRAFT-U6S1-ravi-PROD unit-06 exit 1 (noC082 exit 0); python3 $S/plants.py first-panel-same exit 1
problem: (3) step 2, the text the worker follows, never states the carry-over rule (only output: and acceptance name it), so a worker drafting a continuation panel learns the rule only from a refusal at seal | planted: sed -n 65p job_types/pdf/PDF-SEG-DRAFT.md | grep -ci 'same' exit 1
verdict: problems
