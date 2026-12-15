# GATE-INBOX-ID-TAIL-1947 — producer report (row 60084)

## STATS
selftest_inbox_create_only PASS
selftest_noema_pull PASS 14/14

## CLAIMS
- Create-only gate at commit head: plans/context/pusher.py inbox_create_only_offender + plan_batch refusal (INBOX_REFUSED, cycle note names renumber) + merge_moved never union-merges inbox files. rem in plan_batch is the commit-head map, so a same-id file already at head with different bytes refuses; fresh id passes; identical re-push no-ops; non-inbox edits untouched (planted --selftest-inbox-create-only PASS).
- jobcommit.py enqueue cannot distinguish a newly created local inbox file from a locally overwritten synced one, so the gate sits in the pusher path the row named as alternative; pusher_supervise.sh restart_if_stale restarts the loop onto new code.
- Cause: n-1603 minted twice 19:35 (main + liaison), main overwrote liaison (plans/hq/inbox_noema/n-1604.md restoration).
