# ESC-HQ-SIMILARITY-GATE-0620 (row 45279) dispatcher 2026-12-14 06:32 EST

STATS: threshold=0.95 window=300 min_words=8 planted_similarity=1.000 repost_rc=2 uploads=0 fresh_rc=0 tests_exit=0
CLAIMS:
- plans/context/hq_append.py + plans/hq/noema/drive_send.py: find_near_duplicate() refuses (exit 2, nothing appended/uploaded, existing id named) a body >=95% similar (word-sequence ratio on token/time/id/sha-stripped text, last 300 msgs); <8-word bodies and supersedes-citing corrections pass; drive_send already-sent exception for own upload kept; polish/hq/noema/drive_send.py copy byte-identical (cmp clean)
- Learning root cause (learn0620-1214, n-1297=n-1293 at 99.95%): similarity gate lived only in plans/context/hq_post.py; hq_append.py/drive_send.py checked exact body-hash only, so token/time/id swap passed both
- consumer-check: hq_append.py --test exit0 PASS similarity near-duplicate-refused/new-body-pass; drive_send.py --selftest exit0 PASS planted near-duplicate refused naming n-1293 rc=2 uploads=0 similarity=100.0%, genuinely new body appends; hq_post.py --test exit0; sandbox HQ end-to-end repost rc=2 unchanged, fresh rc=0 messages [n-1293, n-1299]
