# CTX-CLK-B031 — B031 on one clock (2026-12-11 21:54–21:57 EST)
Cut window 193.733–196.500, speech 193.87–195.46; spec 190.380–193.140 (−3.35 s, already early at B031); final_script start 210.31 (+16.577 vs cut, NOT cut time); ours 206.368–209.135 (+12.635 both edges, duration matches). Neighbour boundaries chain exactly on all four clocks; B030 start offset +9.845 differs (our B030 stretched), so offset is per-boundary. Radial frames 5858–6090 anchor OPEN. Rows pasted into context/B031.md ## CLOCK first.
STATS new_items=7 sourced_items=7 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut window 193.733–196.500 — src: assets-intake/review/final_clock.json key "31" {start:193.73333333333332,end:196.5}
2. Speech 193.87–195.46 inside window, labels complete 196.5 — src: context/B031.md ## AUDIO (CTX-AUD-B031 scan); context/B032.md EVENTS cut labels complete 196.5
3. Spec 3:10.380–3:13.140 = −3.353/−3.360 vs cut — src: assets-intake/review/spec.json:153-157 beats["31"]
4. final_script start 210.31 dur 2.77, +16.577 vs cut start, not cut time — src: plans/jobs/J0118-values-merge/work197/P062-full-video/final_script.json:303-309
5. Ours 206.368–209.135, +12.635 both edges; B030 end/B032 start chain — src: pipeline/wt/system/scenes/section-zero/b031-035.json:beats[id=B031,B032]; b026-030.json:beats[id=B030]
