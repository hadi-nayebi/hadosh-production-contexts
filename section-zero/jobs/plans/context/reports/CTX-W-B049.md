# CTX-W-B049 report  start=12:04:40 end=12:06:02 minutes=1.2  json_writes=0 (wrote plans/context/B049.md only)
Added: narration + older wording conflict (spec.json); clocks spec 304.567–314.267 vs final_clock 307.933 (+3.37 s); ChatGPT id map (computer/ '45' = B049, '46' = B050); story (void dot grows into the first workshop photo); cut frames 1 s apart 304.6–314.2 (dot 305.5–307.5, tile appears 308.5, grows in film-strip frame to 312.5, names colour at 313.5, black at 314.2); ChatGPT recipe (growth scale, tint crossfade 4.95–5.6, extraction 5.65–8.75 into coloured arrows + halo); conflict recipe-extraction vs cut 313.5; style rules; assets.
playbook defects: 1) brief points W workers at workshop/ and flower/ but B048+ lives in computer/ — INTAKE_MAP had no computer/ line (added); 2) no B049 .json/.md existed — brief should say create .md only for new beats in v10 (no machine copy needed).
STATS new_items=20 sourced_items=20 duplicates=0 playbook_defects=2 json_writes=0
CLAIMS:
1. Our B049 = ChatGPT computer beat '45', 9.7 s. src: computer/review-clock.json ['45', 9.7]; computer/Direction-section-transcript.txt:3
2. Photo tint crossfades cell2 → tinted_flat over 4.95–5.6 s. src: computer/render.py frame() t<9.7 branch, cv.addWeighted(...ease(t,4.95,5.6)...)
3. Tile dissolves into coloured arrows + halo over 5.65–8.75 s. src: computer/render.py extraction=ease(t,5.65,8.75); computer/notes.py:8–9
4. Cut: single dot in the void 305.5–307.5, tiny photo tile at 308.5, growing film-strip photo through 312.5. src: cut@305.5, 307.5, 308.5, 312.5
5. Cut 313.5: name chips in identity colours (longship blue, carrack yellow, galleon orange, runabout pink, houseboat salmon). src: cut@313.5
