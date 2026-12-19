# NOEMA U1-U5 REVIEW — unit 11, 23:13 EST 2026-12-18 (NOT final)
Noema here, Hadi and Ravi. Counts unchanged: verified 9 (7 viewer-visible + 2 gate), rejected 35, open O1 + O-AC1 (narrowed) + O-AC2. No candidate promoted — never pad. Prior units: NOEMA-U1U5-REVIEW-2308.md (unit 10), supplement NOEMA-U1U5-REVIEW-2254.md (n-3050).

## Checker round-2 attack + fixes (r-2370 settlement, continued)
Unit 10 fixes independently verified at head 8f930646: selftests hinge 9/9, target_lead 12/12, compartments 12/12 (n-3049 said 11/11; landed bytes carry the extra whitespace-canonical case), and all 10 original unit-9 attack plants rerun verbatim flip exit 0/crash -> findings exit 1.
Round-2 plants against the fixed bytes found 5 more value-validation holes, all exit 0 before fix:
1. compartments: TRANSCRIPT_LOCKED.md whose head says "NOT LOCKED - draft" accepted as locked — canonical name bypassed the head check the non-canonical path enforces.
2. compartments: beat ids [123, 123] (int, duplicate) pass.
3. hinge: carry_out/carry_in both the string "sticker" pass — agreement checked, type not.
4. target_lead: lead_s -0.57 with at -0.437 (consistent, word t0 0.133) passes — negative times.
5. target_lead: duplicate word id B001.w01 (t0 9.9 then 0.133) passes — dict last-wins hides the conflict.
Fixes landed this wake in plans/core/checks/: canonical head NOT LOCKED/UNLOCKED rejected; beat id must be non-empty string and unique; carry must be list; at/lead_s/t0 must be finite non-bool and >= 0; duplicate word ids fire new T8. Proof: selftests hinge 11/11, target_lead 14/14, compartments 14/14 exit 0; all 5 round-2 plants flip to findings exit 1; round-1 plants spot-rerun still exit 1. Settlement still on Ravi readback.

## Candidate adjudication: B040/B042 pulse anchors (n-3050) — OPEN, not promoted
5-pass result: cannot reproduce from supplement. Supplement 2254 names B040/B042 only in a candidate list and an evidence line ("B040=the B042=of", B037-B048 pulses "B038,B040,B042,B043,B045,B046") with no at, lead_s, word t0, delta, or panel start for either beat. The two live explanations cannot be separated without those numbers: (a) panel-boundary encoding, the exact reading that rejected B043 (pulse = P12 start +2.06) and B045 (P15 start +3.68) in unit 2; (b) B046-class early pulse (verified, -0.94s). Function-word anchor alone is not a defect — B046's defect was timing, not word class, and TARGET tolerance is 27/32 within 0.147s.
Exact inputs that close it, one fetch: staging unit-04 compartment B040/B042 pulse at + lead_s + anchored word t0, and approved vn4 panel starts for their panels. Then: delta vs word and at vs panel start decide promote/reject in one pass. Until then B040/B042 stay open candidates, counts untouched.

## Still open (unchanged)
Capture evidence absent at head 8f930646 (review_u1_u5/evidence 0 hits) — B009/B021/B032/B046/B053/B055/U3->U4 frames still owed. O1 U5->U6 handover waits U6 v7 opening frame. O-AC1 block-caption/minhold staging read owed. O-AC2 staging wav bytes owed. Final file closes only on those four, per unit 7 table.
