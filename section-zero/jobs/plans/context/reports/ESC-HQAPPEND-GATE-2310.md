# ESC-HQAPPEND-GATE-2310 producer report (row 31206, 2026-12-13 23:44 EST)
STATS: new_items=1 sourced_items=1 gaps_closed=0 json_writes=0
CLAIMS:
1. polish/hq/noema/drive_send.py (outside sz-jobs, local consumer; row 7011 precedent) now gates every Drive HQ append: local flock; base tail fingerprint (count, prev-tail id, prev-tail hash); fresh re-pull immediately before upload, count/prev-tail mismatch rejects the attempt without uploading the stale base and retries once rebased on the fresh tail (NEXT renumbered); second mismatch exits 3 with zero uploads (never overwrite); readback must show count=base+1, own id last, prev-tail preserved, else one fresh-tail retry then exit 1. Residual gate-pull→upload window (Drive has no CAS) documented in the file; loser's readback/retry recovers it.
2. Planted bad cases are in-memory only (--selftest), no real Drive send/HQ write made by this row.
consumer-check: python3 ~/workspace/section-zero/polish/hq/noema/drive_send.py --selftest
  PASS planted stale-tail rejected: rc=3 (non-zero) uploads=0 never-overwrite
  PASS stale-once retry on fresh tail: rc=0 readback ids=['n-1143', 'r-400', 'n-1144', 'r-401'] count=4=fresh-base 3+1, concurrent n-1144 kept
  PASS fresh append lands: rc=0 readback count=2=1+1 prev-tail n-1144 preserved
  PASS duplicate id refused: rc=2 uploads=0
  selftest OK (exit 0)
