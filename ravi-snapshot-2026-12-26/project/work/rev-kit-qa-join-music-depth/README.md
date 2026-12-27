# REV-KIT-QA-JOIN-MUSIC-DEPTH verdict: right way

Critical list covered:
- Known-bad first: probe-before cases 8 ok 7 wrong 1 (published faded passed
  duration-only); probe/census/selftest re-run under cpulock diff-empty
  (probe-rerun.log, census-rerun.log, test-rerun.log; 32 checks 0 failed).
- Depth criterion in kit/qa.py join_music only (diff vs pre/qa.py): below
  -65 dB for more than 0.4 s contiguous at 100 ms, not voice-gated; duration
  rule and voice gate unchanged; bound measured (must-pass Cut 16 4->5 gap
  0.4 s, must-fail faded 0.5 s, locked 1->2 0.0 s). Pass locked 1->2,
  delivered 2->3, Cut 16 2->3/3->4/4->5, clean rollout 3-4/4-5/5-6; fail
  published faded, Cut 15 1->2, Cut 16 5->6 dip. No delivery wiring.
- Hostile shapes fail by name (NaN/inf, empty, non-float, shape, window
  outside, sr/join malformed); test registered kit/ci.py qa-join-music film
  tier + CI-TIERS.md.
- Unseen census: rg join_music outside builder roots (census-outside.log)
  count_outside 2 — unit3-build/build_joined_audio_u3.py real caller (float
  bed/voice, R int, join j/R: delivered passes, faded known-bad now fails as
  intended) and unit6-ravi-v1 scratch comment only. Reviewer plants
  (plants.log): sr np.int64/string refused by name, complex bed refused,
  float16/(n,1)/list-stereo pass.

Archive (dropped, live reasons in review-archive.jsonl): huge finite
join_s/sr raises OverflowError; antiphase stereo cancels in mono mean
(pre-existing); census roots missed one real caller whose shapes pass.
Named limits accepted on builder evidence (one-block bound margin, block
alignment, targeted census roots, non-finite judged in window only).
