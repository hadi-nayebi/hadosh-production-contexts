# REVIEW-CTX-AUD-B076-R-R — review of CTX-AUD-B076-R-R (row 5597), 2026-12-12 00:17 EST
Verdict: effective yes, verified_ok 5, verified_wrong 0. Own 10 ms RMS scan (review-cut-2e35928.mp4 484-497 s, mono+stereo identical segments, pause >=0.2 s) reproduces every number; FIX-2155: new_facts=4, duplicates=3, gaps_closed=1 (stale GAPS icon line closed by new YAVG values; -40/silencedetect identity of the reviewer ends is a new sourced fact refuting the redo cause).
1. ok segments -35 dBFS 487.21-488.96 / 489.34-490.18 / 490.50-492.86; tail frames after 492.85 all <=-35.14 dB (492.98), last above--35 frame 492.85-492.86 (-33.8)
2. ok -40 dBFS segments 487.20-488.97 / 489.34-490.18 / 490.49-493.03, so reviewer 493.03 = -40 frame-end; silencedetect noise=-35dB:d=0.05 silence 493.095-494.097, so 493.09 = peak silence_start
3. ok gap before 487.21-486.19=1.02 s, gap after 494.10-492.86=1.24 s at -35 (1.07 at -40), perceived ~1.01 s to silencedetect end
4. ok 27 syl by hand (9+18, timber2 cabin2 manor2 direction3), speech-only -35: 1.75+0.84+2.36=4.95 s = 5.45 syl/s above 4.8-5.4; -40: 5.15 s = 5.24 in band
5. ok YAVG crop 180x520+30+100: 20.89@489.1, 21.43@489.4 (~4% of rise), 24.41@490.0 (~25%), plateau 34.81-34.87@491.5-491.8; stale half@489.40/full@490.0 line refuted, GAPS line closed
playbook fix: AUD MEASURE must forbid labelling a -40 RMS end or a silencedetect peak end as the -35 RMS segment end; state frame-end convention and report both thresholds when tail decay straddles -35 (worker's defect, confirmed).
