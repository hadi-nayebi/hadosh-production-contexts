# FIX-9414-HEADER row 9441
sourced=1 proposed_new=0 gaps_closed=1 json_writes=0 plan_ready=no

Source read in full: src/r9414.md (34 lines). Tail verdict (lines 31-32):
verdict: PASS
wrong=0/5 sourced=3 proposed_new=3 gaps_closed=0 duplicates=0 plan_ready=no json_writes=0

Artifact: work/r9414-fixed.md = exact copy of src/r9414.md with only the three stale review-header lines corrected to match the tail (t-042 fix1 / L-364 stale negation):
- line 17: status: PENDING -> status: done
- line 20: verdict: PENDING -> verdict: PASS
- line 21: wrong: pending/5 -> wrong: 0/5

Counts: lines_changed=3 diff_changed_lines=6 (3 removed + 3 added) wc src=34 fixed=34 sourced=1 (tail verdict in same file) proposed_new=0 gaps_closed=1 (header/tail contradiction) json_writes=0 plan_ready=no duplicates=0

Diff evidence (diff -u src/r9414.md work/r9414-fixed.md):
@@ -14,11 +14,11 @@
 ## REVIEW cycle2035 review (different worker)
 # REV row 9414 AUDIT-B086-2035 beat B086 (different-worker)
-status: PENDING
+status: done
 counts_from_report: sourced=3 proposed_new=3 gaps_closed=0 json_writes=0 plan_ready=no
 citegate_reported: exit 5 (2 legacy sibling-only stamps work/B086.md:166,182; 0 defects appended rows)
-verdict: PENDING
-wrong: pending/5
+verdict: PASS
+wrong: 0/5

No other lines differ. Local only: no GitHub/HQ writes.
