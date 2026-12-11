# CTX-W-B048 report  start=12:01:50 end=12:03:32  no ctx_write (disabled 12:00) → B048.json + B048.md
Added: measured cut move onset 301.07; clock conflict (HANDOFF/spec 4:57.55 = old 5:04 master, final_clock 300.9 matches cut here); entry recipe (timeline.py, entry.py camera/portal, void_scene dot); cut frames every 1 s 297.5–304.5 + 306/308; assets; take words.
playbook defects: 1) v9 clock ranking is WRONG here: HANDOFF.md/spec.json are the 5:04 workshop master (~3.4 s early vs review cut); final_clock matched the cut within 0.2 s at B048. Rank: measured cut > final_clock > HANDOFF/spec, and always measure. 2) brief still says run ctx_write (now disabled); 3) STABLE section needs a pointer to how to find live node ids per beat.
STATS new_items=26 sourced_items=26 duplicates=0 playbook_defects=3 json_writes=0
CLAIMS:
1. Cut camera move starts at 301.07 (frame-diff 0.97 at 301.1 rising to 3.9 at 301.33). src: cut@301.07–301.33
2. entry_start = word('entry','step') − .10, entry_duration = 6.0, hold .90. src: workshop/timeline.py:27-29
3. Void dot radius 2.3+2.65·progress, colour (193,221,195), glow (123,174,142). src: workshop/void_scene.py:29,37-38
4. Camera focal 1480, start_eye [0,2,0], start look [0,−.308,1]. src: workshop/entry.py:12,17-18
5. At cut 306 and 308 the frame is a dark void with one small pale dot near centre. src: cut@306, cut@308
