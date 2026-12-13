# ATOM-B030-DENSITY (row 6119) — producer report

STATS: json_files_changed 2, numbers_changed 2, spool 1797138963201-ATOM-B030-DENSITY, queue_at_enqueue 1, github_calls 0

CLAIMS:
- Pinned speech density before: 7.840 s / 10.423 s = 75.2% both modes, spill 0.00 (plans/knowledge/obs/density.py B030 on work/7182-pristine, both target files hash-match stage rem head d3f4424).
- Job's 83% clip metric (8.626/10.423) superseded by rows 6168/6192; minimum extension +0.031 s; ordered +1.08 s would push B030→B031 speech gap ~1.44 s → ~2.52 s (PACING rule-6 cap 1.2 s, ceiling 2.0 s; precedent row 6172/10163 withdrawn).
- Change: B030 end 205.903→205.983 in system/scenes/section-zero/b026-030.json; B031 start 205.903→205.983 in system/scenes/section-zero/b031-035.json. No audio/node/caption/music/runtime change.
- After: B030 10.503 s, 7.840/10.503 = 74.6% ≤75% both modes, spill 0.00; B031 2.687 s, 56.2%, spill 0.00 (density.py on work/6119/root). legibility_census.py B030: dur 10.50, 18.4 CPS.
- Spool≠base: b026-030 f5b18994740f→1d336c0fbb87; b031-035 993f80127849→ac0eb09541cc. Landing not claimed; stage writer next batch.
- Revertible: both numbers back to 205.903 in one enqueue.
