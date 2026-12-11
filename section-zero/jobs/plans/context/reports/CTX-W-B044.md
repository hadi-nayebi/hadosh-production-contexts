# CTX-W-B044 report  commit 066c8b6  start=11:59:43 end=12:00:52
Added: cut range 277.58–281.79 (HANDOFF/spec) vs final_clock 280.933 (+3.35 drift); narration + home.wav take; story (purpose vs 3 measures, sets up B045/B046); 5 cut frames (tag [size,history,speed] 278.5–280.5, 'history' tinted 279.5, lit-cabin houseboat image at 281.5); pair/beat41.py cabin-light recipe; 2 conflicts (pair package older wording + CRT dissolve vs cut; clock); 2 open questions (houseboat image beat boundary, duplicate name vs image). Planned stub in b041-045.json.
playbook defects: 1) v9 says key on final_clock, but final_clock is +3.35 s off the cut here; HANDOFF.md cut table / spec.json match the cut frames better — CTX.md should rank cut-time sources: measured frame > workshop/HANDOFF.md table / review/spec.json > final_clock. 2) Item format ({v,src,pass}) is not specified in the schema; workers invent shapes.
STATS new_items=18 sourced_items=18 duplicates=0 playbook_defects=2
CLAIMS:
1. B044 line starts at cut 4:37.58 and next line (B045) at 4:41.79. src: workshop/HANDOFF.md cut table L21–22
2. final_clock puts B044 at 280.933–285.167. src: review/final_clock.json "44"
3. Cut 278.5–280.5 shows tag "[ size, history, speed ]" bottom-left on the tray; gone by 281.5. src: cut frames @278.5, @280.5, @281.5
4. Cut 281.5 shows a ceramic houseboat image with lit teal cabin windows left of the houseboat ray tip. src: cut frame @281.5
5. ChatGPT cabin glow = smooth(t,2.37,2.82) and houseboat image fade vis=smooth(t,.30,1.12). src: pair/beat41.py tabletop()
