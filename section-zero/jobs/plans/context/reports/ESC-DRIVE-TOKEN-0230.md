# ESC-DRIVE-TOKEN-0230 producer report (row 34352, 2026-12-14 02:35 EST)
STATS: new_items=1 sourced_items=1 gaps_closed=0 json_writes=0
CLAIMS:
1. polish/hq/noema/drive_send.py (outside sz-jobs, local consumer; row 31206 precedent) readback now also requires verify_appended, ported from plans/context/hq_append.py (n-1173 adopted, L-716/L-717): own id exactly once AND a re/body/text token from the sent message present in that message, on top of the count/prev-tail gate. Token failure prints token_fails, retries once on the fresh tail, else rejects non-zero — never reports sent on an id-present collision (n-1169 class).
2. Planted cases are in-memory only (--selftest); no real Drive send/HQ write made by this row.
consumer-check: python3 ~/workspace/section-zero/polish/hq/noema/drive_send.py --selftest
  PASS planted stale-tail rejected: rc=3 (non-zero) uploads=0 never-overwrite
  PASS stale-once retry on fresh tail: rc=0 readback ids=['n-1143', 'r-400', 'n-1144', 'r-401'] count=4=fresh-base 3+1, concurrent n-1144 kept
  PASS fresh append lands: rc=0 readback count=2=1+1 prev-tail n-1144 preserved
  PASS duplicate id refused: rc=2 uploads=0
  PASS planted collision same-id other-body rejected: rc=2 (non-zero) readback id r-403 present once but token absent -> not sent
  PASS verify_appended token gate: collision FAILS, own PASS, duplicate FAILS, missing FAILS
  selftest OK (exit 0)
