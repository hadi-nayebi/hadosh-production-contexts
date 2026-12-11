# CTX-W-B050 report  start=12:04:41 end=12:05:46 minutes=1.1  json_writes=0 (md only)
Added to plans/context/B050.md (new, v10): STABLE = not live. PROPOSED 20 bullets: narration (same as cut), ChatGPT id map (computer 46 = B050), clock (spec 314.267–321.534 confirmed by cut frames; final_clock +3.37 s late), take word onsets, cut sequence every 1 s 314.3–321.3 (2D photo dissolves → 13 arrows turn on void with names hidden → speed photograph in film strip at 321.3), ChatGPT shot note + render.py recipe + pose clock, story link B049→B051, B051 wording conflict, open questions, gaps.
playbook defects: 1) brief says "mark row done HH:MM <JOB>" but dispatcher wrote the row as RUNNING — fine; 2) no shared place for the per-boat identity colour table across B039–B050 (should be context/b046-050.json or a global COLORS note).
STATS new_items=20 sourced_items=20 duplicates=0 playbook_defects=2 json_writes=0
CLAIMS:
1. ChatGPT's computer package numbers this line "46" (45 = "Remember this photograph?", 47 = "With size, history, and speed…"). src: computer/review-word-timing.json entries [1]–[3]
2. Spec puts B050 at 5:14.267–5:21.534; final_clock at 317.633–324.900. src: review/spec.json "50"; review/final_clock.json "50"
3. At cut@316.3 the 2D tray photo is fading with the arrows glowing on top; at cut@317.3 only the 13 coloured arrows on the dark void, no name tags. src: cut@316.3, cut@317.3
4. Speed-photo layer opacity = ease(u,3.7,4.95)*(1-ease(u,7.1,9.4)), arrows turn with progress=ease(u,.3,3.5). src: computer/render.py L176, L178
5. Word "above" at 20.77 and "below" at 22.16 in the computer review clock (line start 16.84). src: computer/review-word-timing.json [1] words
