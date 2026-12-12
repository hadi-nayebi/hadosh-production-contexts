---
id: N-745
beat: B001-B035
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-745 CODE B001-B035 voice timing audit

Source (read-only, not edited): `integrated/section-zero/b001-005.json` … `b031-035.json` (7 files), `audio_runs` voice entries (`id`/`voices` + `time:[start,end]`), Python-parsed in file/listed order. Beats cross-check: 35 beats, B001 start 0, B035 end 240.145.

## Claims (3, unreviewed — reviewer: ravi, no self-review)

1. **Coverage/span/order clean except overlaps below:** 41 voice entries, total span 0 → 239.793342s (239.793s; last clip `voice-035` [227.328342, 239.793342], inside B035 ending 240.145). Start times strictly monotonic in listed order (no out-of-order), no duplicate ids, no non-positive durations, and no inter-clip gap >2s (largest: `voice-20` end 121.825 → `voice-021` start 123.775 = 1.950s).
2. **5 overlaps (next start < prev end), all else sequential:** `voice-006` [20.17,23.85] → `voice-07` start 23.565 (0.285s overlap, cross-file b001-005→b006-010); within B032: `voice-b032-01`→`-02` 0.470s, `-02`→`-03` 0.165s, `-03`→`-04` 0.480s, `-04`→`-05` 0.640s. Whether B032 overlaps are intended crossfades vs double-voice needs Ravi/player check — JSON timing alone cannot tell; do not assume intentional.
3. **File-boundary spill (ownership trap):** `voice-006` (B006) lives in `b001-005.json` audio-1 and `voice-031` (B031) lives in `b026-030.json` audio-6, i.e. each fragment carries the next beat's first voice clip. Any per-file audit/merge that assumes filename = beat range will mis-attribute or double-count these; audit must key on clip id/time, not filename.

Blocker: none for audit. Fix decision (overlap intent, esp. B032 chain + B006/B007) is Ravi's; no edit made to `integrated/`.
