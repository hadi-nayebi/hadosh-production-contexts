# CTX-W-B045 report  commit adccdd0  start=11:59:43 end=12:01:35 minutes=~2.5
Added: flash-anchored clock (workshop→cut offset 264.20 from B040 flash; B045 cut 285.16 = final_clock 285.167; spec.json 3.37 s early), narration + take word times, story (three moves, purpose has no axis → B046), demonstrate() recipe (arrow only moves, amps .52/.52/.43, launch→arrive timing, dashed ghost), bracket highlight timing, hull fade-out, cut check 285.5–291.5, conflict: held BA-B045 moves houseboat IMAGE with trails vs cut moves ARROW only.
playbook defects: 1) brief doesn't say how to anchor workshop (ending-cues) relative times to cut — the B040 flash gives offset 264.20; put that in CTX.md as the workshop→cut rule; 2) brief says use plans/jobs/CTX-B036* cut-keys but none exist past B039: say grab frames with ffmpeg into /tmp.
STATS new_items=24 sourced_items=24 duplicates=0 playbook_defects=2
CLAIMS:
1. Workshop take 'moves' starts 20.96, ends 26.75; word 'size' at 1.34, 'history' 3.50, 'lift' 4.45, 'speed' 5.22 (take-relative). src: workshop/ending-cues.json takes.moves
2. Workshop flash 0.933; with cut flash 265.133 → offset 264.20 → B045 cut start 285.16, matching review/final_clock.json#45 start 285.167. src: workshop/ending-cues.json flash; review/final_clock.json "45"
3. Only the houseboat arrow moves: gestures size amp .52 (launch 'move'), history .52 (launch 'this' 2nd), speed .43 (launch 'lift'), arrive feature word +0.08. src: workshop/ending.py demonstrate() L78–86
4. Bracket '[size, history, speed]' at x=132,y=562; highlighted word rust (149,70,32). src: workshop/ending.py coords() L48–49, strip() L36–38
5. Cut: hull image visible at 284.5, gone at 285.5 with bracket shown; 'size' rust at 286.5, 'speed' rust at 290.5. src: polish/review-cut-2e35928.mp4 frames 284.5, 285.5, 286.5, 290.5
