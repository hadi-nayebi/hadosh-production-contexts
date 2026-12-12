# CTX-P-B019 — P pass B019 (ARC-2), row 1524 — start 21:15 end 21:23
- Pasted into context/B019.md FIRST: SOURCES/CLOCK (2) + EVENTS 9 rows + OUR FRAMES blocked/neighbours (2) + GAPS 2 + PROPOSED ARC-2 pulse idea + PASSES line.
- Cut frames 108.34-115.84 every 0.5s (16, jobs/CTX-P-B019/cut/, sheet_cut.jpg): reader knob canoe->yacht->galleon 108.34-111.34, green keys light 109.34/110.84/111.34, tray+c.1600 static, leaf/key cards enter left 113.84-114.84, no "4" plaque in cut.
- Clock: cut voice onset 107.64 (10ms scan -35/-40dB agree), last speech 114.93, next 115.95; final_script start 108.34 est is +0.70 late. Ours beat 106.845-114.612, Ravi voice 106.964-113.851 (cut +0.68).
- GAP: ours render blocked — review.py warm server no output in 2x105-110s attempts; no ours.mp4/sheet; re-run pairing cut at ours+0.68.
STATS new_items=16 sourced_items=16 events_added=9 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
playbook defect: P family line should state warm-server queue timeout fallback (cut frames + clock + OPEN gap) so workers don't burn 2 retries.
CLAIMS:
1. Cut voice onset 107.64 at both -35 and -40 dB, next line 115.95 — src: review-cut-2e35928.mp4 10ms RMS scan 100-122s (this report)
2. Green order keys light at 109.34 (canoe), second by 110.84, all three by 111.34-111.84 — src: jobs/CTX-P-B019/cut/c03.jpg,c06.jpg,c07.jpg
3. Leaf card enters left 113.84-114.34, leaf+key visible 114.84, before cut B020 voice 115.95 — src: jobs/CTX-P-B019/cut/c11.jpg,c12.jpg,c13.jpg
4. No "4" counter visible in cut 108.34-115.84 though our JSON lists "4" on screen — src: jobs/CTX-P-B019/sheet_cut.jpg + jobs/SPLIT-P051/wt/system/scenes/section-zero/b016-020.json beats[id=B019].written
5. Ours B019 106.845-114.612, voice-19 106.812-114.312, Ravi 106.964-113.851 — src: jobs/SPLIT-P051/wt/system/scenes/section-zero/b016-020.json beats[id=B019],audio_runs
