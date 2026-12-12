# CTX-P-B028 — OUR frames vs cut (row 1533), 21:16-21:23 EST
Warm review server timed out twice (100 s); no our-frame sheet. Pasted node-time predictions from b026-030.json (local wt) + cut sheet plans/jobs/CTX-P-B028/cut_sheet.jpg into context/B028.md OUR FRAMES (P) first.
Findings: narration ours != cut; canoe/kayak entrances 170.2/170.9 inside B027 window vs B028 start 179.545; pulse-origin 182.57-184.07; arrow-canoe/kayak 184.95 inside B028 window (cut holds arrow to B029).
STATS new_items=11 sourced_items=11 events_added=4 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect = P family assumes warm server; no fallback when it queues >100 s.)
CLAIMS:
1. beats[id=B028] 179.545-186.612, narration "Think about a canoe and a kayak..." — src: b026-030.json:beats[id=B028].
2. canoe-set opacity 170.20-171.13, kayak-set 170.93-171.87 — src: b026-030.json:nodes canoe-set/kayak-set tracks.opacity.
3. pulse-origin 182.567-184.067 peak 183.025 — src: b026-030.json:nodes pulse-origin.
4. arrow-canoe/kayak start 184.95 < B028 end 186.612 — src: b026-030.json:nodes arrow-canoe/arrow-kayak time.
5. Cut pair fade 170.5-171.5, no NW arrow to 176.5 — src: context/B028.md EVENTS (CTX-C-B028) + plans/jobs/CTX-P-B028/cut_sheet.jpg.
