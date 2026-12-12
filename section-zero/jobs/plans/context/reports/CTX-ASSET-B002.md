CTX-ASSET-B002 B002 ASSET observe 21:28-21:31 EST. Rows pasted FIRST into context/B002.md ## ASSETS (10) + SOURCES READ + PROPOSED + GAPS + PASSES line.
Verified on disk (ffprobe/stat): voice-02.wav 3.760s, sfx-english.wav 0.110s (closes open_q0), english0-6.webp two generations, original-flight.mp4 8.333s, opening.mp4 25s/spans, English+Tabletop blends, landings.py b2-english mark ~(675,545) (closes open_q2). Live fragment read-only for asset refs/timings; live asset files absent in local push copy (not claimed missing on branch).
STATS new_items=12 sourced_items=12 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. voice-02 3.760s 24kHz mono, B002@5.300 ncc0.998 — src: assets-intake/INTAKE.md:109 + ffprobe oned/assets/voice-02.wav
2. sfx-english.wav exists 5358B 0.110s, live [6.9974,7.1074] gain0.322 — src: stat/ffprobe assets-intake/oned/assets/sfx-english.wav + section-zero-b001-005.json:audio[id=sfx-english]
3. english-label seq english6@6.89 to english0@7.5554 held — src: section-zero-b001-005.json:root.children[id=english].children[id=english-label]
4. original-flight.mp4 600675B 1280x720@30 8.333s; spans [0,750]=pages/opening.mp4 — src: ffprobe + assets-intake/opening/spans.json
5. landings b2-english keys end (233,675,545), first frame 212 vs README touch 210 — src: assets-intake/oned/fabrication/tabletop-polish/landings.py:32-39 + opening/README.md:7
