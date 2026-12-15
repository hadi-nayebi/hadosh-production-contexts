# LAYER-B067-3 producer report (row 3279)
STATS: claimed=1 done=1 gaps_closed=1 json_writes=1 flipped=1 reviewed=0 minted=0
CLAIMS:
- B067 camera in spaces.b066 (b066-071.json, JSON only): close eye/target key 504.976->502.4, one continuous smooth move, decelerating orbit/pull-back 502.4->506.300439 (3.9s, was 1.32s snap-back; peak eye speed 0.77 push / 0.99 pull-back per s); stub enters 504.776 in widening frame.
- target centred close x 1.81098->1.35, wide [1.1,0,0]->[0.45,0,0.1] so origin+stub sit in 390px frame; B068 eye framing unchanged.
- built chained on 58826 queued spool as base (pristine work/3279-pristine before editing, blob 727345ae); queued 1797297599998-LAYER-B067-3 via stage_writer --root work/3279-root --base-from work/3279-pristine; base 727345ae -> spool 79067c38, spool!=base hash-checked; 0 GitHub calls, never live.
- real player still frame 15482 (film 516.07s) work/3279-out/b067-cam-15482-390.png 390x219: cyan dashed stub + tip fully in frame with margin, origin visible, '?' chip centre; independent eye pre-centring 4/10 (stub tick at edge), centring applied after.
- validate_scene --no-smooth: 8 errors, all alt-u01 baseline (58826 identical), 0 in b066-071 (work/3279-out/validate_scene.txt).
token LAYER-B067-3
