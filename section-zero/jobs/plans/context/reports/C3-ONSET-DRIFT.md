# C3-ONSET-DRIFT producer report (row 52727, 2026-12-14 14:48 EST)
STATS: queue_claimed 2 queue_finished 1 gaps_closed=0 json_writes=1
CLAIMS: visual_audio_block.py fit_words offset+scale (first onset->0, last onset->take_dur-median
word dur, last t1=take_dur, fit recorded in words.fit, 4dp floor clamp); --check-all 187 voiced
beats, 135 fitted, bounds/monotonic violations 0, suspect scale<0.90 23 beats -> row 54096;
--write-unit regenerated unit-05 sample words (8 beats changed), expect_checks reset {};
check_all --selftest PASSED sample findings {} (C02=0 C03=0), core 43/43 plants refused.
consumer-check: C3-MIGRATE-U01..U14 (every unit file gets inline words from this generator): check_all.py --config plans/context/compartments.config.json --selftest -> PASSED real sample unit-05.c3-from-v2skeleton.json findings by check {} (expected {}), C02=0 C03=0; visual_audio_block.py --check-all -> 187 voiced beats violations 0.
  PASSED  real sample plans/context/visual/samples/unit-05.c3-from-v2skeleton.json: findings by check {} (expected {})
  check-all: 187 voiced beats, fitted 135, suspect scale<0.90: 23; bounds/monotonic violations: 0 []
