# CTX-W-B043 report  commit 77d3c8e  start=11:59:48 end=12:01:19 minutes=~3.5
Added: clock (final_clock 274.067–280.933, spec 4:30.700), narration + clone take word times, story (purpose difference setup), cut 7 frames 274.5–280.5, coordinate strip recipe from workshop/ending.py, conflict pair/checkpoint40 older wording, assets, gaps.
playbook defects: 1) brief cut-frame tip should say C-style frames at 0.5 s are not expected in W but sampled frames must be cited by exact second; 2) no field for take-relative word times vs cut times (I put them in narration.take_words).
STATS new_items=15 sourced_items=15 duplicates=0 playbook_defects=2
CLAIMS:
1. ChatGPT clock B043 = 274.0667–280.9333. src: review/final_clock.json "43"
2. Coordinate strip fades in over word('cutter','size')−0.46 → −0.05 s, out before 'home' line start −0.53 → −0.05. src: workshop/ending.py L131
3. Strip at x=132,y=562, plate fill (238,231,209,246), highlight colour (149,70,32). src: workshop/ending.py coords() L49, strip() L34–43
4. In the cut the '[ size, history, speed ]' strip is absent at 277.0 and present at 278.5 on the tray's left front. src: review-cut-2e35928.mp4 @277.0, @278.5
5. Clone take cutter.wav word 'size' at 4.27 s, 'speed' 5.95 s, seed 8651. src: workshop/voice/takes.json name=cutter
