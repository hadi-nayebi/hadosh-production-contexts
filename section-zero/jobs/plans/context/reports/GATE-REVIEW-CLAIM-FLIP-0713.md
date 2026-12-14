# GATE-REVIEW-CLAIM-FLIP-0713 report
STATS: gaps_closed=0 json_writes=0 rows_finished=1
CLAIMS: row46194 done-unreviewed; jobcommit.py review_claim_flip_gate refuses status-done flip (exit 30, whole commit set scanned) while fm review_claimed_by live <=40m and flipper identity (fm reviewed_by/reviewer + committing job id, lane-alias tokens) does not match the claim; own-claim and expired-claim flips pass, producer done-unreviewed never gated; grep review_claimed_by plans/context/jobcommit.py = 4 (was 0, not previously implemented); token learn0813-1214b.
consumer-check: python3 plans/context/jobcommit.py --test
planted live other-claim flip (reviews claim, manifesto flip): REFUSED ANCHOR-U05-P4 status done flip refused: review claim live by reviews at 2026-12-14 07:16 EST (<=40m) and flipper identity ravi-manifesto-0700/MANIFESTO-0700-1214 does not match it
planted own-claim flip (learning claim, REVIEW-LEARN flip): PASS
planted own-claim flip by job id only (reviews claim, REV flip): PASS
planted expired claim flip (41m old, manifesto flip): PASS
planted producer done-unreviewed under live claim: PASS
REVIEW-CLAIM-FLIP-GATE-TEST PASS
jobcommit --test PASS (exit 0; BINARY-QUEUE/BODY-FUTURE-STAMP/ESC-CLAIM planted tests still PASS)
