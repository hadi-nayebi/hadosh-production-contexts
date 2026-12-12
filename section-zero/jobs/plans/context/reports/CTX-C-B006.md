# CTX-C-B006 report 2026-12-11 20:56-21:00 EST
C pass B006: cut frames every 0.5 s (19.8-25.3), CRT crop every 0.1 s (22.0-22.9), 0.1 s RMS scan 18-27 s vs PICTURE predictions.
EVENTS table pasted (7 rows); LLM fade CONFIRMED 22.4-22.5; fork draw-on 22.5-22.9 NEW; voice 20.3-23.4, delta vs live 0.0; 1 PROPOSED fork-focus-dim ARC-1; code gap narrowed, 0 closed fully.
STATS new_items=9 sourced_items=9 events_added=7 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Voice onset 20.3, pause 21.7-22.1, resume 22.2, end ~23.4, next speech 23.9-24.0 — src: review-cut-2e35928.mp4 RMS scan 18-27 s (0.1 s bins, dB in EVENTS)
2. LLM full 22.0-22.3, dim 22.4, gone 22.5 — src: review-cut-2e35928.mp4 CRT crop 22.0-22.9 step 0.1; prediction opening/screen/render.py:37 (frames 668-675)
3. Fork draws on CRT 22.5-22.9, legible held 23.3-23.8 — src: review-cut-2e35928.mp4 CRT crop + 0.5 s frames 23.3/23.8
4. Tableau static 20.3-22.3: WORDS, 1-2-3, book, paper route, CRT LLM, no entrances — src: review-cut-2e35928.mp4 frames 19.8-22.3 step 0.5
5. Live beat span 20.3-23.9, delta vs cut 0.0 — src: b006-010.json@beats[B006] (STD rows in context/B006.md) + claim 1
