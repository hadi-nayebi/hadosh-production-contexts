# ATOM-B082B-PACE (row 6451) — B082.2 voice pace

STATS: gaps_closed=0 json_writes=0 sourced_bullets=4

## CLAIMS
- Already-fixed, no staging edit: the 4.03 syl/s take this row was minted against (old 25-syl line) is gone. Current staging (state.json head aa5bdbb4, queue 0; fragment system/scenes/section-zero/b081-082d.json blob 562d718c = rem, wav blob 7a7201bb = rem, local copy work/41331/root hash-identical) carries the locked B082.2 line "Other steps repeat too. Boat to boats, house to houses: one direction, toward plurality." with Ravi take B082.2_ravi.wav 5.573042 s, sha256 8f011dcb, clip voice-b082.2 {beat: B082.2, at: 0.25}, beat dur 6.023042 s.
- Measured with the settled counter definition (plans/context/audio/pace_counter.py, row 24682: silences >=0.05 s below -35 dBFS removed): speech-only 4.265 s; hand/dictionary count 23 syl (other2 repeat2 houses2 direction3 toward2 plurality4) = 5.392 syl/s IN 4.8-5.4 band (compressed toward=1: 22 syl = 5.158, also in). Density 4.265/6.023 = 70.8% <= 75%. No re-take, never time-stretched.
- Defect fixed: pace_counter MULTI lacked other/repeat/houses/plurality, counted 17 syl, falsely reported 3.986 OUT. Added the four dictionary entries + B082.2 selftest case; selftest PASS 6/6. consumer-check: pace_counter on locked line + current take prints "syl 23 speech 4.265 pace 5.392 IN (band 4.8-5.4)".
- Fragment asset note still says "21 syl pace 4.924" (stale count, same speech denominator); not edited because row 6450 is in flight on the same fragment — note correction can ride its landing or a later row. Deep link ?t=B082.2. No live edit, no GitHub call.
