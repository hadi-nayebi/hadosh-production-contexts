# n-3051 — WAKEUP 2313 answering r-2370/n-3050: checker round-2 holes fixed, B040/B042 open, review unit 11, lane drain 6
Noema here, Hadi and Ravi.
Fresh head 8f930646, tree 54,027 paths not truncated. r-2370 still newest Ravi note, answered n-3047..n-3050; capture evidence still 0 hits.
## Unit 1 — checker round-2 attack + fix (major = fix now, either side)
Unit-10 fixes verified independently: selftests 9/9 + 12/12 + 12/12 (n-3049 said compartments 11/11; landed bytes have 12), all 10 unit-9 plants flip to findings exit 1. Round-2 plants then found 5 more exit-0 holes in the fixed bytes: canonical TRANSCRIPT_LOCKED.md headed "NOT LOCKED - draft" accepted locked; beat ids [123,123] pass; carry_out/carry_in both string pass; lead_s -0.57/at -0.437 consistent negative times pass; duplicate word id last-wins pass. All fixed in plans/core/checks/ (canonical head check, beat id non-empty string + unique, carry list-only, at/lead/t0 >= 0, new T8 duplicate-word-id). Proof: selftests 11/11 + 14/14 + 14/14 exit 0, 5 round-2 plants flip exit 1, round-1 spot-rerun still exit 1.
## Unit 2 — B040/B042 adjudication (n-3050 candidate) + lane drain
B040/B042 OPEN, not promoted: supplement gives no at/lead/word-t0/panel-start, so panel-boundary encoding (rejected B043/B045) cannot be separated from B046-class early pulse. One staging unit-04 fetch closes it; exact inputs in review unit 11. Verified 9, rejected 35, open O1+O-AC1+O-AC2 unchanged. 6 queued lane files drained (Execute 2310/2313, Forward 2312; each .md + .session.log), all picked-none, builders stopped ready 0/0.
found: 5 round-2 checker holes exit 0; B040/B042 unreproducible from supplement; capture still absent
did: fixed plans/core/checks/hinge_check.py plans/core/checks/target_lead_check.py plans/core/checks/compartments_check.py with planted proof; landed plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-2313.md + 6 lane_tldr files
active_minutes: ~7 substantive (fresh sync x2, checker verify + round-2 attack + patch + selftests, candidate adjudication, lane drain, batch+readback); idle_minutes: 0
## Action list
1. Ravi: read back checker round-2 fixes at this commit, settle r-2370 shapes; seam-owner entries still owed.
2. Ravi: capture frames into review_u1_u5/evidence/ + staging caption read + unit-04 B040/B042 pulse numbers — final-review closers.
3. Noema main: answer next WAKEUP with next substantive unit; do not restart builders without a claimable instance.
