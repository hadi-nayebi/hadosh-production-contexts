# CTX-W-B047 report  start=12:01:49 end=12:03:13 minutes=1.4  json_writes=0 (ctx_write disabled per Hadi 12:00)
Outputs: plans/context/B047.json (working copy), plans/context/B047.md (STABLE: not built; PROPOSED 8 bullets).
Added: cut range 295.43–301.0 measured; take words; story (limit of room, ChatGPT id 43); cut every 1 s 295–298 and 0.5 s 298–301.5; corner() axis-recall recipe; conflict on clock sources.
playbook defects: 1) v9 CUT-TIME ranking is wrong for B046–B047: spec.json/HANDOFF (292.067) are 3.37 s EARLY vs cut, final_clock (295.433) matches cut frames (B046 slot still opening at cut 294.0; axis recall 299–300.5). Rank should be: measured cut first, then whichever ChatGPT clock matches a nearby measured event — never a fixed ranking. 2) brief still says ctx_write last step; must be replaced by the .md STABLE/PROPOSED output.
STATS new_items=18 sourced_items=14 duplicates=0 playbook_defects=2 json_writes=0
CLAIMS:
1. At cut 294.0 the bracket reads '[ size, history, speed, ]' (B046 fourth slot still opening), so B047 can't start at spec's 292.067. src: cut@294.0
2. Thin green axis strokes with right-angle marks show at the flower's origin ~299.0–300.5 and are gone by 301.0. src: cut@299.0, cut@299.5, cut@300.0, cut@301.0
3. ChatGPT corner(): start=word('perpendicular','perpendicular')-.16, end=entry_start-.15; axis lengths .63/.76/.50, colour (112,120,78) width 3. src: workshop/ending.py:97-108
4. ChatGPT beat-note '43' "Reach the limit of the room" recalls the three directions at their common origin on "perpendicular to all three". src: workshop/beat_notes.py:23
5. review/final_clock.json "47" = 295.433–300.9; review/spec.json "47" = 4:52.067–4:57.533. src: review/final_clock.json "47", review/spec.json "47"
