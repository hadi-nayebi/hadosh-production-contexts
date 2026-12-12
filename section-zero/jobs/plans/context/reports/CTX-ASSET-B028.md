# CTX-ASSET-B028 — B028 asset inventory (row 1633)
Start 21:33 EST, end 21:36 EST, 2026-12-11. OBSERVE only.
Live refs 7 (4 image: cer-atlas-kayak 378x87 PNG 44,957B, canoe-hull 132x53 WEBP 10,668B, 2 shadows 129x34 PNG 2,368B identical sha; 2 voice: line-b028 6.580s 315,884B, ravi-b028 5.718s 823,552B unpinned; score workshop-score.mp3 262.032s). All on disk under system/scenes/assets/ (alt-wt), 6/6 sha pins match, none missing. Pulse/arrows are JSON geometry, no files. Unreferenced: atlas canoe.png 378x103 (no asset id), intake canoe-ceramic.png 561x221; flat-28 intake is the galleon line, not B028. Material ARC-3 ceramic-on-tray, canoe-hull low-res crop the weak spot vs kayak atlas. Rows pasted into context/B028.md ## ASSETS (13) + 2 PROPOSED ARC-3 + 1 gap.
STATS new_items=16 sourced_items=16 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. beats[id=B028] props canoe-set/kayak-set/pulse-origin, clips [voice-028], sfx [] — src: system/scenes/section-zero/b026-030.json:beats[id=B028] (plans/jobs/SPLIT-P051/wt)
2. cer-atlas-kayak = atlas/kayak.png PNG 378x87 44,957B sha pin 70243be5… verified on disk — src: section-zero-b001-035.final.json:assets[cer-atlas-kayak] + system/scenes/assets/opening/ceramic-direction/assets/atlas/kayak.png
3. canoe-hull WEBP 132x53 10,668B derived crop; both shadows same sha256 5daaf5f0… 129x34 2,368B — src: final.json:assets[canoe-hull,cer-atlas-canoe-shadow,cer-atlas-kayak-shadow]
4. line-b028 WAV 24kHz mono 6.580s 315,884B pin verified; ravi-b028 48kHz 5.718s 823,552B no sha pin — src: final.json:assets[line-b028], b026-030.json:assets[ravi-b028], ffprobe both files
5. intake flat-28 is not B028 (galleon-era text); atlas canoe.png 378x103 55,768B unreferenced, no cer-atlas-canoe id — src: assets-intake/twodrev/assets/flat-28/take.json + polish/src/ceramic-direction/assets/atlas/canoe.png + final.json:assets keys
