CTX-ASSET-B013 B013 asset inventory 21:30-21:32 EST. Pasted ## ASSETS (9 rows) + SOURCES READ + 1 PROPOSED (ARC-2 rule tick marks) + manifest gap into plans/context/B013.md FIRST.
Brass folding rule (fold-* twice-four PNGs), comparison galleon/yacht/canoe sticker+stone sets, voice-13 60.078-66.308, score-2 workshop-score; all checked exist + sha256 vs JSON/manifest.
Gaps: sticker-* set absent from final assets manifest; twice-four/score-13.wav orphan (0 refs in final JSON); prior clock/live-fragment gaps unchanged.
STATS new_items=11 sourced_items=11 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. B013 live 59.512-66.812 clips voice-13+score-2 sfx [] — src: section-zero-b001-035.final.json:beats[id=B013]
2. fold-brass-leaf twice-four/brass-leaf.png 350x32 9238B sha matches manifest — src: final.json:assets[fold-brass-leaf] + .assets.manifest.json:files
3. fold-galleon cue 61.003, fold-yacht 62.223 — src: final.json:cues[fold-galleon/fold-yacht]
4. voice-13 placed 60.078-66.308 gain 0.8741, file 6.23s 299084B — src: final.json:audio[id=voice-13] + ffprobe
5. score-13.wav referenced nowhere in final JSON; sticker-* absent from manifest files — src: grep final.json / manifest comparison
