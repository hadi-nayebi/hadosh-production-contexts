# GATE-ESCACK-GHOST-2043 producer report
STATS: claimed=1 done=1 gaps_closed=0 json_writes=0 flipped=20 reviewed=0 minted=0
CLAIMS:
- comm_audit ack rows mint pending+ack_owner=lane+claimed_by empty; validate_alarm_esc_row refuses claimed-no-agent + ack_owner mismatch; esc past-dl covers pending ack rows.
- 19 live ESC-ALARM/ESC-CLAIMED rows converted (48419,60465..61720); lane_queue main 19 claimable; jobcommit esc_claim_gate ack_owner exemption planted PASS.
- comm_audit.py --test PASS planted old-ghost refused, good pending ack passes.
token GATE-ESCACK-GHOST-2043
