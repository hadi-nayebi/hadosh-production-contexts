# CTX-CLK-B029 — B029 on one clock (2026-12-11 21:53-21:57 EST)
Cut window 176.767-186.100 (final_clock 29, neighbours contiguous), cut speech 177.17-185.21 (AUD level scan), spec 176.22-185.58 (-0.95 vs speech, our wording), final_script start 190.78 (+13.61 vs speech, cumulative planned clock, NOT cut), ours beat 186.612-195.945 (+9.845 vs window; voice-029 clip 186.6925-195.5225, Ravi onset 187.0065).
Neighbours verified: ours=final_clock+9.845 at B028/B029/B030 starts; B030 duration diverges (extra sentence). CLOCK rows pasted into context/B029.md FIRST; 2 NEIGHBOURS amended; 1 PROPOSED idea-clk ARC-3.
STATS new_items=9 sourced_items=9 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut window 176.767-186.100 contiguous with 28/30 — src: assets-intake/review/final_clock.json keys "28"/"29"/"30"
2. Cut speech 177.17-185.21, gaps 1.34/1.38 — src: review-cut-2e35928.mp4 level scan via context/B029.md AUDIO (CTX-AUD-B029)
3. Spec 29 = 176.22-185.58, our wording — src: assets-intake/review/spec.json:143 beats["29"]
4. final_script B029 start 190.78 dur 9.33, +13.61 vs cut speech — src: hq/noema/brief/final_script.json:283-289
5. Ours beat 186.612-195.945, voice-029 186.6925-195.5225, +9.845 offset at all 3 neighbour starts — src: pipeline/wt/system/scenes/section-zero/b026-030.json:beats[id=B028/B029/B030]+audio_runs.audio-6[id=voice-029]
