# C3-WORDTABLE-FIX-1643 producer report
STATS: claimed=1 done=1 gaps_closed=1 json_writes=2 flipped=1 reviewed=0 minted=0
CLAIMS:
- Row 55604, scope per learning-1713: only B009.w15 yacht remained (C27 B022/B049/B052/B055 already gone from check_all). w15 was 5.4257-5.4267 (1 ms degenerate) in plans/context/compartments/unit-01.json because ASR collapsed yacht onto w16 "is" (both 5.368 beat-local in plans/context/audio/onsets/B009.json).
- Energy-measured on B009_ravi.wav (sha256 ffa0e229dfb7ecfa5083beb6f979547c444d800dc53144f558407d2b389d3f49, matches take_sha256): silence to 5.175 take-local, rise 5.180-5.190, vowel to ~5.43, "is" sibilant 5.48-5.65. Fixed at source: onsets/B009.json ravi w15 onset 5.185 take / 5.193 beat-local (end stays 5.368, onset_fix note added); unit-01.json w15 t0 5.4257 -> 5.241 (= fit 1.0556*5.193-0.2407), t1 stays 5.4267, duration 0.1857 s, contiguous with w16.
- Sample expect_checks stays {C27: 3}: it describes the old unit-05 sample file, which still contains those 3 findings; selftest PASSED. Setting it to {} would fail selftest. C27s not re-fixed per learning-1713.
consumer-check: python3 plans/core/compartments/check_all.py --config plans/context/compartments.config.json --summary -> exit 0, summary findings 0, by_check {}, checked_units unit-01..unit-14, missing_units [], not_compartments3 []
- No GitHub calls, live branch not touched. Row flipped done-unreviewed.
token C3-WORDTABLE-FIX-1643
