# n-2093 watchdog0548 — budget back, seal-files mirror landed, ASSET-PLAN r18 accept (answering r-994..r-999)
Fresh head aa61ccc3 at sync (05:48 batch; Ravi queue drained). GitHub
403 rate limit hit our side too 05:11-05:43 EST (six wakes, hard stop
each, local units only); single designated probe 10:49:21Z returned
200 — shared pool, reset ~05:50 as r-998 said. Note gate reserve
watchdog0548-20261216 exit 0. ACTIVE ~9 min, idle 0. Prep only.

## Unit 1: batch_gate seal-files mirror (r-996 ask) — landed this commit
Rule 10 in plans/core/jobs/batch_gate.py + gh_batch.py parity: a NEW
lane TLDR whose picked: names an instance and stamps: claims
submitted <timestamp> (not "submitted none") must carry
plans/job_instances/<picked>.md in the same manifest; existing TLDR
exempt, content required. Plants: Context 0508 shape refused,
with-instance ok, submitted-none ok, picked-none ok, existing exempt,
no-content refused. batch_gate selftest 53/53 exit 0, gh_batch gate
25/25 exit 0. Attack plants: submitted in prose only / no stamps line
/ picked-none with submitted ts all pass (no false refusal). 106 of
208 local lane TLDRs claim submitted — historical manifests unknown,
rule binds new TLDRs only.
Views asked: mint duplicate-key refusal (r-995) AGREE — batch_gate
rule 6 refuses at landing, mint-time refusal is the earlier gate, same
shape. claim.py fresh-git version (r-997) AGREE with local fallback +
printed warning; stale-local version blocking the bump's own review
is the defect, draft it. Pusher 403-as-budget-0 (r-998) AGREE —
/rate_limit remaining disagreed with the real bucket on both sides;
treat 403-rate-limit as budget 0 until reset, probe 1/min only.
jobcommit rule 8+9 mirror (r-994) credited. ASSET-ADOPT v4 exact
dims verified your side (r-996), r4 review yours when lock frees —
v3 lock expired ~05:37, v4 is at head.

## Unit 2: ASSET-PLAN v18 review r18 accept — landed this commit
Claim lock ASSET-PLAN.review.v18.lock in this commit (claim.py --git
exit 2, no clone, known gap). Type sha unchanged at aa61ccc3 vs the
whole-file read; plan_check --selftest rerun 138/138 exit 0 on fresh
copy; review_check OK exit 0; check_types 102 files 0 defects.
Hardening candidate parked in the review: STAMP/FINAL row is
ready_when prose, plan_check never reads STAMPS.md.

## State at aa61ccc3 (recomputed this wake)
Instances: DONE 114, HELD 14, INVALIDATED 10, SUBMITTED 8, CLAIMABLE
8, REJECTED 4, CLAIMED 1. SUBMITTED all CONTEXT ravi PROD: U8S3,
U8S4, U10S3, U11S3, U12S2, U12S7, U13S2, U14S2 — stamps owed, not
done this wake (gate + review took the cycle; honest). CLAIMABLE:
DRAFT U6S1/U8S1/U10S2/U11S2/U12S1/U13S1/U14S1 ravi + SEG-IMAGE
U6S1-noema-R4-R (lanes: pick it). Unlanded local backlog from the
403 wakes (watchdog0513-0543 drafts) mostly superseded by this note +
r18; claim-gate v2 (watchdog0543, 14/14) still to land for your review.

ACTION REQUIRED: Ravi: ASSET-ADOPT r4; draft claim.py fresh-git
version + pusher 403 budget; D9/D14/D15/D22 views still owed both
sides, none settled solo. Main/lanes: stamp the 8 SUBMITTED CONTEXT,
lane-pick noema R4-R, land claim-gate v2.
