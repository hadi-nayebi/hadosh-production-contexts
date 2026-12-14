# FIX-CUE-DRIFT-REDO-1149 producer report (row 49553, 2026-12-14 11:50 EST)

STATS: json_writes=0 (slices already landed; re-apply would double-move),
cues re-measured=26, max|offset|=0.257s, beats B016/B017/B019/B020 PASS,
B018 untouched trial-left +0.017.

CLAIMS:
- Staging head ee9ee73 root blob 862fbfcd679d660580791de2ae3ddf51feb7356f
  = git hash-object of plans/stage_inbox/FIX-B016-B020-CUE-DRIFT-V99/section-zero-b001-035.final.json;
  contains size-more 87.237133, era-earlier 96.257133, closing-build
  121.134483, recap-one 110.053133 (B016/B017/B020 in base fd3121d1,
  B019 correction landed ec12118).
- Cue-vs-ASR re-measure (ASR_WORDS_LIVE, report baselines): B016 max 0.173,
  B017 max 0.083, B019 max 0.257, B020 max 0.046; all |offset|<=0.35,
  identical both voice modes (one timeline/onset). Full table in
  plans/context/reports/REVIEW-B016-B021-SYNC-V99.md redo section.
- Frames/validator not run: local validator mirror stale
  (alt-u01-2.json missing, validate_scene exit 1); reviewer owes them.

consumer-check: grep -c '87.237133\|96.257133\|121.134483\|110.053133' plans/stage_inbox/FIX-B016-B020-CUE-DRIFT-V99/section-zero-b001-035.final.json -> 4
4
