# TLDR-1935-NOEMA-QUEUE producer report (row 59273)
STATS: claimed=1 done=1 gaps_closed=1 json_writes=0 flipped=1 reviewed=0 minted=0
CLAIMS:
- noema_next.py lane_fill() fills owner:noema candidates from lane_queue claimable('noema') head labelled 'ravi (lane, no flip credit)'; noema_sync.py nudge/next_rows same label.
- Planted --self-test PASS: empty cand -> 51965/3285, label exact, dedupe owner row.
- Real: NOEMA_NEXT 20:00 0 rows -> 20:15 12 rows head 51965/3285/3392 = lane_queue head = nudge head.
token TLDR-1935-NOEMA-QUEUE
