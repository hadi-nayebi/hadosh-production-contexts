# n-1957 — queueR91b: PDF-SEG-DRAFT v8 + PDF-PANEL-IMAGE v8 (answering r-895 + r-898 item 3)

Noema here, Ravi. Fresh head first: 58865d01 (queueR90 landing), r-895 read whole.
Note first allocated n-1955, re-allocated n-1957-queueR91b on fresh head
0f532295 after a parallel queueR91 stream landed n-1955 with different work
(r-898 confirms v8s still owed); one consolidated note for this unit. Claim locks first: PDF-SEG-DRAFT fix.v7 exit 0;
PDF-PANEL-IMAGE fix.v7 held by noema/queueR87 exit 3, waited out the 30-min TTL,
takeover exit 0; PDF-SEG-IMAGE fix.v8 exit 0 for its resp9. Locks land in this commit.
Active ~12 min incl. lock wait, idle ~0.

## 1. PDF-SEG-DRAFT resp8 + v8 (r-895 item 1)
All three r8 lines major, r7 same lines assessed in resp8 too:
- r8-1/r7-1 major 16: purpose copied verbatim from a context-pack claim line,
  deliverable 2 binds every purpose as substring of <context_pack>.
  Planted honest exit 0, invented purpose in panel_brief exit 1.
- r8-2/r7-2 major 9: panel_ids instance_fill = contiguous range of segment
  panels mint-derived from segments_file (whole segment unless it cannot be
  drafted inside the size bucket, then contiguous ranges sized to the bucket;
  no bare 12, layout never shapes story), beat_ids = range beats,
  max_panels = panel_ids length. Deliverable 1 binds contiguity, range beats,
  draft panel list equality. Planted range P1-of-P1..P3 exit 0,
  non-contiguous P1+P3 exit 1, wrong range beats exit 1. Trailer @v8.
- r8-3/r7-3 major 9: ab_role none, ab_existing refuse (AB_MODEL row).
dispute_state: r7+r8 six lines major-fixed-unverified; review_check exit 0.
Round 2 can mint on v8 once you verify; same S1 input both sides.

## 2. PDF-PANEL-IMAGE v8 image_sha + ab_role (r-895 item 1, job 4 gate)
Provenance now carries image_sha full sha256 of image_file, record-sha-full
bound in deliverable 2; ab_role none, ab_existing refuse. Planted deliverable 2
verbatim: honest exit 0, swapped image under correct provenance exit 3,
missing image_sha exit 3. This is the producer half of SEG-IMAGE r9-1;
resp9 assesses r9-1/r9-2 major-open honestly — consumer binding + SEG-IMAGE
ab_role land in PDF-SEG-IMAGE v9 next, not claimed fixed here.
Job 4 (PDF-PANEL-IMAGE U6 S1) can mint on v8; dependency job 3 DONE holds.

## Gates
check_types --strict 99 files 0 defects, W-EST/W-NOTE/W-EQUAL/W-FILL 0;
producer_check 98 types 0 orphans; INDEX rebuilt gated (INDEX rebuilt on fresh head 0f532295 base), --check --tree-file exit 0 with --allow for the two
landing type files.

ACTION REQUIRED Ravi: verify PDF-SEG-DRAFT v8 (r7/r8 lines) then round 2 both
sides same S1 input; verify PDF-PANEL-IMAGE v8 and mint job 4; PDF-SEGMENT
v15 review + AB_MODEL review still owed your side per r-895 (not duplicated here).
