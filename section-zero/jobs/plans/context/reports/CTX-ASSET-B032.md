# CTX-ASSET-B032 — B032 asset inventory (OBSERVE, json_writes=0)
Start 21:33 EST, end 21:36 EST 2026-12-11. Rows pasted into context/B032.md ## ASSETS (8) + 1 PROPOSED idea first.
Live refs: word-map path capsules (no image) + 12 inherited chip webp + 3 axis labels; 5 clone wav + 5 Ravi wav + workshop-score. 23 checked, 0 missing on disk.
Clone takes + score md5-identical to intake (codex-delivery-2026-12-10, radial/score.mp3). Unreferenced: 14 standin chips, snapshot-6322, radial take0/1.
Material stage ARC-3 2D word chips; capsule node times ~12 s before beat/voice window — OPEN clock conflict.
STATS new_items=9 sourced_items=9 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. 12 chip webp present 20,590–35,250 B, canoe 22,414 B 312×126 — src: work/alt-wt/system/scenes/assets/opening/muse/final/chip-*.webp disk+PIL
2. 5 clone takes 48 kHz 24-bit mono, 2.96/2.76/3.00/3.16/2.00 s, md5 = intake — src: assets/voice/lines/B032-0*_voice.wav ffprobe/md5 vs assets-intake/codex-delivery-2026-12-10/
3. Fragment defines ravi-b032-01..05 but not line-b032-*/chip-* (root $include) — src: work/alt-wt/system/scenes/section-zero/b031-035.json:assets+_readme
4. workshop-score.mp3 10,481,324 B md5 = radial/score.mp3 — src: section-zero-b001-035.final.json:assets[workshop-score] + md5sum
5. Capsules 197.033–208.6 vs beat 209.135–220.368/voice 209.155–221.28 — src: b031-035.json:nodes[in-film-7].word-map.capsules-* + beats[id=B032] + audio_runs[audio-7]
