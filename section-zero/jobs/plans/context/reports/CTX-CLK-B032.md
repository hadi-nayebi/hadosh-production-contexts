# CTX-CLK-B032 — B032 on one clock (2026-12-14 02:15–02:17 EST)
Cut window 196.500–207.733 (11.233 s), speech 196.94–207.30; own 10 ms RMS scan −35 dB onset 196.94 / offset blip 207.45, −40 dB onset 196.94 / tail to 207.51 (onset threshold-stable); film 209.135–220.368 (11.233 s), film−cut +12.635 at both edges. Neighbour boundaries chain exactly B031→B032→B033 on cut and film clocks. Rows pasted into context/B032.md ## CLOCK first; stale clock gap closed.
STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes
CLAIMS:
1. Cut window 196.500–207.733 — src: assets-intake/review/final_clock.json key "32" {start:196.5,end:207.73333333333332}
2. Cut speech 196.94–207.30, RMS onset 196.94 offset 207.45 — src: plans/context/CLOCK.md:37; own scan review-cut-2e35928.mp4 193–211 s 10 ms RMS −35/−40 dB
3. Film 209.135–220.368, offset +12.635 both edges — src: pipeline/wt/system/scenes/section-zero/b031-035.json:beats[id=B032]
4. Neighbours chain B031 end = B032 start, B032 end = B033 start on both clocks — src: assets-intake/review/final_clock.json keys "31"/"32"/"33"; b031-035.json:beats[id=B031,B032,B033]; plans/context/CLOCK.md:36-38
