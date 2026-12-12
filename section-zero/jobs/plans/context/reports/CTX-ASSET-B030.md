# CTX-ASSET-B030 — B030 asset inventory (2026-12-11 21:33-21:36 EST)
Live frag pipeline/wt/system/scenes/section-zero/b026-030.json vs disk system/scenes/assets/ vs intake twodrev. Pasted ## ASSETS 9 rows + idea-asset into context/B030.md first.
Only B030-specific live asset: ravi-b030 B030_alike-v3.wav 1242292B 8.626s placeholder; no Hadi B030 take on disk (clone pending = gap). Cut cont-takes/30.wav 317190B present, provenance only. No new image: vector nodes over inherited tray; canoe-hull.webp 10668B sole muse-derived. Intake frame-30: 8/13 webps byte-identical live, 5 intake-only (canoe/galleon/grid/handoff/yacht). remap/30* + flat-30/* unreferenced in final root; final root stale (0 B030_alike refs). Material stage ARC-3 2D correct.
STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. ravi-b030 -> assets/voice/lines/placeholder-ravi/B030_alike-v3.wav 1242292B 8.626s, take-30 [196.4323,205.0585] — src: b026-030.json:assets[ravi-b030]+audio_runs[audio-6][id=take-30], disk stat/ffprobe
2. No assets/voice/lines/B030_*.wav on disk; Hadi clone pending — src: disk glob voice/lines/B030* empty + assets[ravi-b030].note
3. cont-takes/30.wav 317190B 6.320s, INTAKE B030 ncc 0.998 cut 186.370 — src: assets-intake/INTAKE.md:129 + disk stat
4. Intake two-numbers frame-30: 8 webps byte-identical live, 5 intake-only (canoe 4066, galleon 18546, grid 7194, handoff 100, yacht 8406) — src: twodrev/assets/two-numbers/*/030.webp vs ceramic-direction/assets stat
5. remap/{30.json,30.wav,score-30.wav,voice-30.wav} + flat-30/* 0 refs in final root; canoe-hull.webp 10668B sole file in muse-derived/b026-030/ — src: grep section-zero-b001-035.final.json + disk ls
